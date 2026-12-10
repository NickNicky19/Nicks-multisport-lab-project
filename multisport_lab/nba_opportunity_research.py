"""Offline observed opportunity statistics and strict research stint contracts.

These records never extend R0/K0 probability support or confer prospective,
actual-line, participation, native-settlement or publication eligibility.
"""
from __future__ import annotations

import csv
import hashlib
import io
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import re

from .integrity import IntegrityError, canonical, stamp, utc
from . import sdv_production_inputs as source_inputs

SCHEMA = "nba-observed-opportunity-research-v1"
RESEARCH_STATS = ("FGA", "FGM", "3PA", "2PA", "2PM", "FTA", "FTM", "OREB", "DREB", "PF")
FIELDS = {"FGA":"field_goals_attempted", "FGM":"field_goals_made", "3PA":"three_point_field_goals_attempted",
    "FTA":"free_throws_attempted", "FTM":"free_throws_made", "OREB":"offensive_rebounds",
    "DREB":"defensive_rebounds", "PF":"fouls", "3PM":"three_point_field_goals_made",
    "REB":"rebounds", "PTS":"points"}
TWO_FIELDS = {"2PA":("two_point_field_goals_attempted", "field_goals_two_point_attempted", "FG2A"),
    "2PM":("two_point_field_goals_made", "field_goals_two_point_made", "FG2M")}
MAX_BYTES = 64 * 1024 * 1024
MAX_ROWS = 100000


def require(ok, message):
    if not ok: raise IntegrityError(message)


def _id(value):
    require(type(value) is str and re.fullmatch(r"[1-9][0-9]*", value), "Missing or invalid NBA source identity")
    return value


def _number(value):
    require(type(value) in (str, int, float) and type(value) is not bool, "Invalid source number")
    try: result = Decimal(str(value))
    except InvalidOperation as exc: raise IntegrityError("Invalid source number") from exc
    require(result.is_finite() and result >= 0, "Negative/nonfinite source number")
    return result


def _count(value):
    if value in (None, "", "NA"): return None
    require(type(value) is str and re.fullmatch(r"[0-9]+", value), "Malformed supplied count")
    return int(value)


def _bool(value):
    if value in (None, "", "NA"): return None
    require(value in ("true", "false", "TRUE", "FALSE", "True", "False"), "Malformed participation flag")
    return value.lower() == "true"


def _observation(row):
    event, player, team, opponent = (_id(row.get(k)) for k in ("game_id", "athlete_id", "team_id", "opponent_team_id"))
    require(team != opponent, "Player has the same team and opponent")
    season = _count(row.get("season")); require(season is not None, "Missing season")
    starts = stamp(utc(row.get("game_date_time")))
    supplied = {code:_count(row.get(field)) for code, field in FIELDS.items()}
    for code, aliases in TWO_FIELDS.items():
        values = [_count(row.get(field)) for field in aliases if row.get(field) not in (None, "", "NA")]
        require(len(set(values)) <= 1, "Conflicting supplied two-point fields")
        supplied[code] = values[0] if values else None
    did_not_play = _bool(row.get("did_not_play"))
    minute_cell = row.get("minutes")
    minutes = None if minute_cell in (None, "", "NA") else _number(minute_cell)
    if did_not_play is True:
        require(minutes in (None, 0) and all(v in (None, 0) for v in supplied.values()), "DNP contradicts supplied production")
        participation = "DNP"
    elif did_not_play is False and minutes is not None: participation = "APPEARED"
    else: participation = "UNKNOWN"
    values = dict(supplied); origins = {code:("OBSERVED" if values.get(code) is not None else "MISSING") for code in RESEARCH_STATS}
    for made, attempted in (("FGM", "FGA"), ("3PM", "3PA"), ("FTM", "FTA")):
        if values[made] is not None and values[attempted] is not None:
            require(values[made] <= values[attempted], "Makes exceed attempts")
    for code, total, threes in (("2PA", "FGA", "3PA"), ("2PM", "FGM", "3PM")):
        if values[total] is not None and values[threes] is not None:
            require(values[total] >= values[threes], "Three-point count exceeds all-field count")
            derived = values[total] - values[threes]
            require(values[code] is None or values[code] == derived, "Supplied two-point identity contradicts observed counts")
            if values[code] is None:
                values[code] = derived; origins[code] = "DERIVED_FROM_OBSERVED_"+total+"_AND_"+threes
    if values["2PM"] is not None and values["2PA"] is not None:
        require(values["2PM"] <= values["2PA"], "Two-point makes exceed attempts")
    if all(values[k] is not None for k in ("REB", "OREB", "DREB")):
        require(values["REB"] == values["OREB"] + values["DREB"], "Rebound components contradict total")
    if all(values[k] is not None for k in ("PTS", "2PM", "3PM", "FTM")):
        require(values["PTS"] == 2*values["2PM"] + 3*values["3PM"] + values["FTM"], "Points contradict observed made shots")
    statistics = {code:(None if participation == "DNP" else values[code]) for code in RESEARCH_STATS}
    return {"league":"NBA", "identity_namespace":"ESPN", "event_id":event, "player_id":player, "team_id":team, "opponent_id":opponent,
        "season_ending_year":season, "event_starts_at":starts, "player_name":row.get("athlete_display_name") or None,
        "participation":participation, "observed_minutes":None if participation == "DNP" or minutes is None else float(minutes),
        "minutes_precision":"SOURCE_PRECISION_UNVERIFIED", "statistics":statistics, "statistic_origin":origins,
        "supplied_statistics":supplied, "status":"DNP_NOT_SCORED" if participation == "DNP" else
            "OBSERVED_COMPLETE" if participation == "APPEARED" and all(v is not None for v in statistics.values()) else "OBSERVED_PARTIAL"}


def normalize_player_box(raw, metadata, metadata_raw, *, period, overtime_treatment, imported_at=None):
    """Bind a complete retained SDV CSV to observations, never a finality claim.

    Invalid rows remain accounted for by original row position/hash and reason.
    The caller must retain the complete raw source; no download occurs here.
    """
    require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, "Observed CSV exceeds byte bound")
    require(period == "FULL_GAME", "This source adapter supports full-game box rows only")
    require(overtime_treatment in {"INCLUDED", "UNKNOWN"}, "Unsupported overtime scope")
    require(type(metadata) is dict and type(metadata.get("asset_name")) is str, "Missing retained source metadata")
    match = re.fullmatch(r"player_box_([0-9]{4})\.csv", metadata["asset_name"])
    require(match is not None, "Wrong observed NBA asset family")
    source_inputs.validate_source(raw, metadata, metadata_raw, "boxscore", int(match[1]))
    imported = stamp(utc(imported_at or datetime.now(timezone.utc)))
    require(utc(imported) >= utc(metadata["retrieved_at"]), "Import precedes actual retrieval")
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        fields = reader.fieldnames
        require(fields and len(fields) == len(set(fields)), "Missing/duplicate observed CSV headers")
        original_rows = []
        for row in reader:
            require(len(original_rows) < MAX_ROWS and None not in row and all(v is not None for v in row.values()),
                "Malformed or oversized observed CSV; no truncation")
            original_rows.append(row)
    except (UnicodeError, csv.Error) as exc: raise IntegrityError("Invalid observed CSV encoding/structure") from exc
    identities = Counter((row.get("game_id"), row.get("athlete_id")) for row in original_rows)
    accepted, rejected = [], []
    for index, row in enumerate(original_rows, 1):
        original = {"source_row":index, "source_row_sha256":hashlib.sha256(canonical(row)).hexdigest()}
        try:
            require(identities[(row.get("game_id"), row.get("athlete_id"))] == 1, "Duplicate player-event rows; all copies quarantined")
            observation = _observation(row)
            require(observation["season_ending_year"] == int(match[1]), "Player row conflicts with asset season")
            require(utc(observation["event_starts_at"]) <= utc(metadata["retrieved_at"]), "Observed box row precedes its game start")
            accepted.append({**observation, **original})
        except (IntegrityError, ValueError, TypeError) as exc:
            rejected.append({**original, "reason":str(exc), "event_id":row.get("game_id"), "player_id":row.get("athlete_id")})
    return {"schema_version":SCHEMA, "lane":"OBSERVED_BOXSCORE_RESEARCH_ONLY", "source_publisher":"SportsDataverse",
        "upstream_lineage":"ESPN via hoopR; no direct provider access implied", "source_sha256":hashlib.sha256(raw).hexdigest(),
        "source_bytes":len(raw), "source_metadata_sha256":hashlib.sha256(metadata_raw).hexdigest(),
        "publisher_updated_at":metadata["publisher_updated_at"], "upstream_observed_at":metadata["upstream_observed_at"],
        "retrieval_started_at":metadata["retrieval_started_at"], "retrieved_at":metadata["retrieved_at"], "imported_at":imported,
        "release_tag":metadata["release_tag"], "asset_id":metadata["asset_id"], "asset_name":metadata["asset_name"],
        "period":period, "overtime_treatment":overtime_treatment, "finality":"NOT_ESTABLISHED_BY_ASSET_ROWS_ALONE",
        "forecast_probability_support":"NOT_IMPLEMENTED_FOR_ADDITIONAL_CATEGORIES", "qualification":"UNAVAILABLE",
        "columns":fields, "source_rows":len(original_rows), "observations":accepted, "quarantined":rejected,
        "coverage":{code:{"appeared_nonmissing":sum(row["participation"] == "APPEARED" and row["statistics"][code] is not None for row in accepted),
            "missing_or_unscored":sum(row["participation"] != "APPEARED" or row["statistics"][code] is None for row in accepted)} for code in RESEARCH_STATS}}


def validate_substitution_intervals(body, *, box_minutes=None, tolerance_seconds=None):
    """Validate an explicitly normalized research contract, not native PBP.

    No native feed parser or actual retained PBP is implied. Each period needs
    source-backed initial five-player lineups and complete substitution coverage.
    Missing or ambiguous evidence returns UNRESOLVED without invented minutes.
    """
    require(type(body) is dict and body.get("schema_version") == "nba-research-substitution-input-v1", "Unknown substitution contract")
    event = _id(body.get("event_id")); teams = body.get("team_ids")
    require(type(teams) is list and len(teams) == 2, "Substitution teams are ambiguous")
    for team in teams: _id(team)
    require(len(set(teams)) == 2, "Substitution teams are ambiguous")
    source_hash = body.get("source_sha256")
    require(type(source_hash) is str and re.fullmatch(r"[a-f0-9]{64}", source_hash), "Missing original PBP source hash")
    base = {"schema_version":"nba-research-substitution-validation-v1", "event_id":event, "source_sha256":source_hash,
        "native_source_adapter":"UNVERIFIED", "lane":"RESEARCH_CONTRACT_ONLY", "intervals":[], "player_seconds":None}
    def unresolved(reason): return {**base, "status":"UNRESOLVED", "reason":reason}
    retrieval, normalized = body.get("retrieved_at"), body.get("normalized_at")
    if retrieval is None or normalized is None: return unresolved("MISSING_SOURCE_CLOCKS")
    require(utc(normalized) >= utc(retrieval), "PBP normalization precedes actual retrieval")
    base.update(retrieved_at=retrieval, normalized_at=normalized, upstream_observed_at=body.get("upstream_observed_at"))
    if body.get("upstream_observed_at") is not None:
        require(utc(body["upstream_observed_at"]) <= utc(retrieval), "PBP upstream observation follows actual retrieval")
    if body.get("game_final") is not True: return unresolved("NONFINAL_OR_UNVERIFIED_GAME")
    periods = body.get("periods")
    require(type(periods) is list and 4 <= len(periods) <= 32, "Invalid bounded NBA period inventory")
    owners, intervals, totals = {}, [], defaultdict(Decimal)
    substitution_count = 0
    for number, period in enumerate(periods, 1):
        require(type(period) is dict and type(period.get("number")) is int and period["number"] == number, "Nonconsecutive or conflicting period identities")
        duration = Decimal(720 if number <= 4 else 300)
        if period.get("complete") is not True: return unresolved("INCOMPLETE_PERIOD_OR_SUBSTITUTION_COVERAGE")
        initial = period.get("initial_lineups")
        if type(initial) is not dict or set(initial) != set(teams): return unresolved("MISSING_INITIAL_LINEUPS")
        court = {}
        for team in teams:
            lineup = initial[team]
            if type(lineup) is not list or len(lineup) != 5: return unresolved("AMBIGUOUS_INITIAL_LINEUPS")
            for player in lineup: _id(player)
            if len(set(lineup)) != 5: return unresolved("AMBIGUOUS_INITIAL_LINEUPS")
            for player in lineup:
                require(owners.get(player, team) == team, "Player changes team within one game")
                owners[player] = team
            court[team] = set(lineup)
        require(not court[teams[0]].intersection(court[teams[1]]), "One player appears on both teams")
        subs = period.get("substitutions")
        require(type(subs) is list, "Invalid substitution inventory")
        substitution_count += len(subs)
        require(substitution_count <= 20000, "Complete substitution inventory exceeds explicit bound")
        previous, last_sequence, grouped = duration, -1, []
        for sub in subs:
            require(type(sub) is dict and type(sub.get("sequence")) is int and sub["sequence"] > last_sequence, "Ambiguous substitution ordering")
            remaining = _number(sub.get("seconds_remaining"))
            require(remaining <= duration and remaining <= previous, "Substitution clock is out of period or runs backwards")
            _id(sub.get("team_id")); _id(sub.get("player_out")); _id(sub.get("player_in"))
            require(sub["team_id"] in teams, "Substitution has the wrong team")
            if not grouped or grouped[-1][0] != remaining: grouped.append((remaining, []))
            grouped[-1][1].append(sub); previous = remaining; last_sequence = sub["sequence"]
        previous = duration
        for remaining, changes in grouped + [(Decimal(0), [])]:
            for team in teams:
                for player in sorted(court[team]):
                    elapsed = previous - remaining
                    if elapsed:
                        intervals.append({"period":number, "team_id":team, "player_id":player,
                            "start_seconds_remaining":float(previous), "end_seconds_remaining":float(remaining), "seconds":float(elapsed)})
                        totals[player] += elapsed
            for team in teams:
                changes_for_team = [row for row in changes if row["team_id"] == team]
                outs = [row["player_out"] for row in changes_for_team]; ins = [row["player_in"] for row in changes_for_team]
                if len(set(outs)) != len(outs) or len(set(ins)) != len(ins) or set(outs).intersection(ins): return unresolved("AMBIGUOUS_SIMULTANEOUS_SUBSTITUTIONS")
                if not set(outs) <= court[team] or set(ins).intersection(court[team] - set(outs)): return unresolved("SUBSTITUTION_LINEUP_CONFLICT")
                for player in ins:
                    require(owners.get(player, team) == team, "Substitution changes a player's team")
                    owners[player] = team
                court[team] = (court[team] - set(outs)) | set(ins)
                require(len(court[team]) == 5, "Substitution changed court capacity")
            previous = remaining
    mismatches, unresolved_box = [], []
    if box_minutes is not None:
        require(type(box_minutes) is dict and tolerance_seconds is not None, "Minutes reconciliation needs explicit source precision tolerance")
        tolerance = _number(tolerance_seconds); require(tolerance <= 60, "Unsupported minutes tolerance")
        for player in sorted(set(totals) - set(box_minutes)):
            unresolved_box.append({"player_id":player, "reason":"MISSING_BOXSCORE_PLAYER"})
        for player, minutes in box_minutes.items():
            _id(player)
            if minutes is None or player not in totals:
                unresolved_box.append({"player_id":player, "reason":"MISSING_OR_DNP_VALUE" if minutes is None else "NO_RECONSTRUCTED_PARTICIPATION"})
                continue
            difference = abs(totals[player] - 60*_number(minutes))
            if difference > tolerance: mismatches.append({"player_id":player, "difference_seconds":float(difference)})
    return {**base, "status":"UNRESOLVED_BOX_MINUTES" if unresolved_box else "MINUTES_MISMATCH" if mismatches else "RESEARCH_INTERVALS_VALIDATED",
        "period_count":len(periods), "overtime_periods":max(0, len(periods)-4), "intervals":intervals,
        "player_seconds":{key:float(value) for key, value in totals.items()}, "minutes_mismatches":mismatches,
        "unresolved_box_minutes":unresolved_box, "box_minutes_reconciled":box_minutes is not None and not mismatches and not unresolved_box}
