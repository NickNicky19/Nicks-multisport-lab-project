"""Offline, lossless-provenance historical line inspection.

This is neither a collector nor source-use admission. A mirrored threshold is
not a selectable contract. Original records keep unknown identities/terms; a
reviewed crosswalk and evaluation policy are separate inputs. No source model,
result, pick, future feature or vendor credential enters the normalized record.
"""
from __future__ import annotations

from collections import Counter
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
import math
from typing import Iterator
from zoneinfo import ZoneInfo

from .integrity import IntegrityError, canonical, digest, utc, stamp

SCHEMA_VERSION = "nba-historical-line-v1"
REPORT_VERSION = "nba-historical-import-v1"
MAX_BYTES = 8 * 1024 * 1024
MAX_ROWS = 100_000
CATEGORIES = ("PTS", "PRA", "REB", "3PM", "AST", "RA", "PR", "PA", "TOV", "TD", "DD", "BLK", "STL", "BLK+STL")
ADDITIONAL_CATEGORIES = ("FGA", "FGM", "3PA", "2PA", "2PM", "FTA", "FTM", "OREB", "DREB", "PF")
ALL_CATEGORIES = CATEGORIES + ADDITIONAL_CATEGORIES
LABELS = {
    "FG Attempted": "FGA", "FG Made": "FGM", "3-PT Attempted": "3PA",
    "Two Pointers Attempted": "2PA", "Two Pointers Made": "2PM",
    "Free Throws Attempted": "FTA", "Free Throws Made": "FTM",
    "Offensive Rebounds": "OREB", "Defensive Rebounds": "DREB", "Personal Fouls": "PF",
    "Points": "PTS", "Points + Rebounds + Assists": "PRA", "Rebounds": "REB",
    "3-PT Made": "3PM", "Threes": "3PM", "Assists": "AST",
    "Rebounds + Assists": "RA", "Points + Rebounds": "PR", "Points + Assists": "PA",
    "Turnovers": "TOV", "Triple-Double": "TD", "Double-Double": "DD",
    "Blocked Shots": "BLK", "Blocks": "BLK", "Steals": "STL", "Blocks + Steals": "BLK+STL",
    **{x: x for x in CATEGORIES}, "TRB": "REB", "pts": "PTS", "pra": "PRA", "reb": "REB",
    "ast": "AST", "pr": "PR", "pa": "PA", "ar": "RA",
}
SOURCE_FIELDS = {"publisher", "platform", "product", "repository", "revision", "path", "url", "body_sha256", "row_index", "row_key", "row_sha256"}
IDENTITY_FIELDS = {"league", "event_namespace", "event_id", "player_namespace", "player_id", "player_name", "team_namespace", "team_id", "team_label", "opponent_id", "opponent_label", "event_start"}
CLOCK_FIELDS = {"source_observed_at", "mirror_scraped_at", "repository_existence_bound_at", "retrieved_at", "imported_at"}
USE_FIELDS = {"private_inspection", "private_research", "public_redistribution", "scheduled_ingestion", "basis", "underlying_rights", "review_sha256"}
ELIGIBILITY_FIELDS = {"statistical_threshold_comparison", "strict_actual_line", "prospective", "native_settlement", "financial", "gaps"}
LINE_FIELDS = {"schema_version", "line_id", "source", "identity", "category", "period", "threshold", "available_directions", "directions_status", "variant", "prices", "supplied_price_fields", "source_claims", "price_status", "clocks", "timing_evidence", "source_use", "eligibility"}
CSV_PROFILES = {"FANDUEL_TRACKING_V1", "DK_FD_HISTORY_V1", "ESPN_SHEET_V1"}
DK_HEADER = ["fetched_utc", "game_date", "team", "opp", "player", "market", "book", "line", "over_price", "under_price", "our_p_over", "our_p_under", "our_mean", "our_median", "p_play"]


def _need(ok, message):
    if not ok:
        raise IntegrityError(message)


def _text(value, name):
    _need(type(value) is str and bool(value.strip()) and value == value.strip(), f"Invalid {name}")
    return value


def _hash(value, name):
    _need(type(value) is str and len(value) == 64 and all(x in "0123456789abcdef" for x in value), f"Invalid {name}")
    return value


def _decimal(value):
    _need(type(value) in (str, int, float), "Threshold must be a finite number")
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise IntegrityError("Threshold must be finite") from exc
    _need(number.is_finite() and number >= 0, "Threshold must be finite and nonnegative")
    return str(number)


def _raw(raw):
    _need(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, "Original exceeds 8-MiB input bound or is empty")
    return hashlib.sha256(raw).hexdigest()


def _json(raw):
    def exact_float(token):
        # JSON numeric tokens must survive the existing decoded-row fingerprint
        # and Decimal(str(value)) without any change in their mathematical value.
        # Reject precision loss rather than round an authentic threshold. Publishers
        # may supply exact decimal text (as the current mirror does).
        number = float(token)
        _need(math.isfinite(number), "Non-finite JSON numeric value")
        _need(Decimal(str(number)) == Decimal(token), "JSON numeric token loses decimal precision; exact text is required")
        return number
    def pairs(items):
        result = {}
        for key, value in items:
            _need(key not in result, "Duplicate JSON key")
            result[key] = value
        return result
    try:
        body = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_float=exact_float, parse_constant=lambda x: (_need(False, "Nonfinite JSON")))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise IntegrityError("Invalid original JSON") from exc
    canonical(body)
    return body


def _clock(value):
    return None if value is None or value == "" else stamp(utc(value))


def validate_line(line):
    _need(type(line) is dict and set(line) == LINE_FIELDS, "Unsupported historical-line fields")
    _need(line["schema_version"] == SCHEMA_VERSION, "Unsupported historical-line version")
    _need(line["line_id"] == digest({k: v for k, v in line.items() if k != "line_id"}), "Historical-line seal mismatch")
    source = line["source"]
    _need(type(source) is dict and set(source) == SOURCE_FIELDS, "Invalid source identity fields")
    for key in SOURCE_FIELDS - {"row_index", "row_key", "body_sha256", "row_sha256"}:
        _text(source[key], "source " + key)
    _need(len(source["revision"]) == 40 and all(x in "0123456789abcdef" for x in source["revision"]), "Source must identify an exact Git revision")
    _need(source["url"].startswith("https://"), "Source must identify HTTPS original")
    _hash(source["body_sha256"], "original body hash"); _hash(source["row_sha256"], "original row hash")
    _need(type(source["row_index"]) is int and source["row_index"] >= 0, "Invalid source row index")
    _text(source["row_key"], "source row key")
    identity = line["identity"]
    _need(type(identity) is dict and set(identity) == IDENTITY_FIELDS and identity["league"] == "NBA", "Invalid NBA identity")
    _text(identity["player_name"], "player label")
    for key in IDENTITY_FIELDS - {"league", "player_name", "event_start"}:
        _need(identity[key] is None or (type(identity[key]) is str and bool(identity[key].strip())), "Invalid nullable identity")
    for kind in ("event", "player", "team"):
        _need((identity[kind + "_namespace"] is None) == (identity[kind + "_id"] is None), "Identity namespace/id must be paired")
    _need(identity["opponent_id"] is None or identity["team_namespace"] is not None, "Opponent identity needs team namespace")
    if identity["event_start"] is not None: _clock(identity["event_start"])
    _need(line["category"] is None or line["category"] in ALL_CATEGORIES, "Unsupported category")
    _need(line["threshold"] == _decimal(line["threshold"]), "Noncanonical threshold")
    period = line["period"]
    _need(type(period) is dict and set(period) == {"code", "overtime", "basis"}, "Invalid period fields")
    _need(type(period["code"]) is str and period["code"] in {"UNKNOWN", "FULL_GAME", "FIRST_HALF", "FIRST_QUARTER"}, "Unsupported period")
    _need(type(period["overtime"]) is str and period["overtime"] in {"UNKNOWN", "INCLUDED", "EXCLUDED"}, "Unsupported overtime meaning")
    _need(type(period["basis"]) is str and period["basis"] in {"UNKNOWN", "SOURCE_EXPLICIT", "INFERRED_STANDARD_FULL_GAME"}, "Invalid period evidence")
    _need(period["basis"] != "UNKNOWN" or (period["code"] == "UNKNOWN" and period["overtime"] == "UNKNOWN"), "Unknown period evidence cannot supply terms")
    variant = line["variant"]
    _need(type(variant) is dict and set(variant) == {"code", "basis"} and type(variant["code"]) is str and variant["code"] in {"STANDARD", "ALTERNATE", "UNKNOWN"} and type(variant["basis"]) is str and variant["basis"] in {"SOURCE_EXPLICIT", "UNKNOWN"}, "Invalid variant")
    _need((variant["code"] == "UNKNOWN") == (variant["basis"] == "UNKNOWN"), "Variant/evidence mismatch")
    directions = line["available_directions"]
    _need(type(directions) is list and all(type(side) is str and side in {"OVER", "UNDER"} for side in directions) and len(directions) == len(set(directions)), "Invalid offered directions")
    _need(type(line["directions_status"]) is str and line["directions_status"] in {"UNKNOWN", "SOURCE_EXPLICIT"}, "Invalid direction evidence")
    _need(line["directions_status"] != "UNKNOWN" or not directions, "Unknown sides cannot become offered sides")
    _need(type(line["source_claims"]) is dict and all(type(k) is str and type(v) in (str, int, float, bool) for k, v in line["source_claims"].items()), "Invalid original source claims")
    _need(type(line["supplied_price_fields"]) is dict and all(type(k) is str and type(v) in (str, int, float) for k, v in line["supplied_price_fields"].items()), "Invalid supplied price fields")
    _need(type(line["prices"]) is list, "Prices must be a list")
    priced = set()
    for price in line["prices"]:
        _need(type(price) is dict and set(price) == {"direction", "format", "value", "source_key"}, "Invalid price fields")
        _need(type(price["direction"]) is str and price["direction"] in directions and price["direction"] not in priced, "Price not linked to one offered selection")
        _need(type(price["format"]) is str and price["format"] in {"AMERICAN", "DECIMAL"}, "Unsupported price format")
        _text(price["source_key"], "price source key")
        try: value = Decimal(price["value"])
        except (InvalidOperation, TypeError) as exc: raise IntegrityError("Invalid price") from exc
        _need(value.is_finite() and (abs(value) >= 100 if price["format"] == "AMERICAN" else value > 1), "Invalid supplied price")
        priced.add(price["direction"])
    _need(line["price_status"] == ("OBSERVED" if priced else "PRICE_UNAVAILABLE"), "Price status mismatch")
    clocks = line["clocks"]
    _need(type(clocks) is dict and set(clocks) == CLOCK_FIELDS, "Invalid clocks")
    for value in clocks.values():
        if value is not None: _clock(value)
    _need(clocks["retrieved_at"] is not None and clocks["imported_at"] is not None and utc(clocks["retrieved_at"]) <= utc(clocks["imported_at"]), "Import precedes actual retrieval")
    for key in ("mirror_scraped_at", "source_observed_at", "repository_existence_bound_at"):
        _need(clocks[key] is None or utc(clocks[key]) <= utc(clocks["retrieved_at"]), "Claimed source/existence clock is in the future")
    timing = line["timing_evidence"]
    _need(type(timing) is dict and set(timing) == {"kind", "witness_url", "witness_revision", "witness_body_sha256"}, "Invalid timing evidence")
    _need(type(timing["kind"]) is str and timing["kind"] in {"UNKNOWN", "ASSERTED_SOURCE_CLOCK", "EXTERNAL_EXISTENCE_WITNESS"}, "Unsupported timing evidence")
    if timing["kind"] == "UNKNOWN":
        _need(clocks["source_observed_at"] is None and clocks["repository_existence_bound_at"] is None and all(timing[k] is None for k in ("witness_url", "witness_revision", "witness_body_sha256")), "Unknown timing cannot supply availability")
    if timing["kind"] == "ASSERTED_SOURCE_CLOCK":
        _need(clocks["source_observed_at"] is not None and clocks["repository_existence_bound_at"] is None and all(timing[k] is None for k in ("witness_url", "witness_revision", "witness_body_sha256")), "Asserted clock has invalid witness relationship")
    if timing["kind"] == "EXTERNAL_EXISTENCE_WITNESS":
        _need(timing["witness_revision"] == source["revision"] and clocks["repository_existence_bound_at"] is not None, "Witness revision/clock mismatch")
        _text(timing["witness_url"], "witness URL"); _hash(timing["witness_body_sha256"], "witness body hash")
    use = line["source_use"]
    _need(type(use) is dict and set(use) == USE_FIELDS, "Invalid source-use review")
    for key in USE_FIELDS - {"basis", "review_sha256"}:
        _need(use[key] is None or type(use[key]) is bool, "Source-use fields must be boolean or unknown")
    _need(use["private_research"] is not True or use["private_inspection"] is True, "Research scope requires admitted private inspection")
    _text(use["basis"], "source-use basis"); _hash(use["review_sha256"], "source-use review hash")
    eligibility = line["eligibility"]
    _need(type(eligibility) is dict and set(eligibility) == ELIGIBILITY_FIELDS and type(eligibility["gaps"]) is list, "Invalid historical eligibility")
    _need(all(type(gap) is str and gap for gap in eligibility["gaps"]), "Invalid eligibility gap")
    for key in ELIGIBILITY_FIELDS - {"gaps"}: _need(type(eligibility[key]) is bool, "Eligibility must be explicit boolean")
    _need(not eligibility["prospective"] and not eligibility["native_settlement"] and not eligibility["financial"], "Historical importer cannot admit prospective/native/financial records")
    if eligibility["strict_actual_line"]:
        # Statistical threshold comparison is independent of venue settlement.
        # Mathematical OVER/UNDER comparisons need not be selectable offers.
        # Missing sides/action rules keep native/financial claims prohibited above.
        _need(not any(gap in eligibility["gaps"] for gap in ("period_unverified", "overtime_unverified", "original_provider_observation_unverified")) and clocks["source_observed_at"] is not None and clocks["repository_existence_bound_at"] is not None and use["underlying_rights"] is True, "Strict line has unresolved evidence gaps")
        _need(period["basis"] == "SOURCE_EXPLICIT" and period["code"] != "UNKNOWN" and period["overtime"] != "UNKNOWN" and variant["basis"] == "SOURCE_EXPLICIT" and variant["code"] != "UNKNOWN" and use["private_research"] is True, "Strict line missing contract/evidence")
    _need(not eligibility["statistical_threshold_comparison"] or (line["category"] is not None and use["private_research"] is True), "Statistical comparison missing category/research scope")
    canonical(line)
    return line


def _make(row, index, *, source, body_hash, retrieved_at, imported_at, source_use, identity, category, threshold,
          mirror_clock=None, witness=None, variant="UNKNOWN", directions=(), prices=(), asserted_clock=None, supplied_price_fields=None, source_claims=None):
    src = {key: source[key] for key in ("publisher", "platform", "product", "repository", "revision", "path", "url")}
    src.update(body_sha256=body_hash, row_index=index, row_key=str(index), row_sha256=digest(row))
    existence = None
    timing = {"kind": "ASSERTED_SOURCE_CLOCK" if asserted_clock else "UNKNOWN", "witness_url": None, "witness_revision": None, "witness_body_sha256": None}
    if witness is not None:
        _need(witness["revision"] == source["revision"], "Witness does not identify source revision")
        existence = _clock(witness["exists_by"])
        timing = {"kind": "EXTERNAL_EXISTENCE_WITNESS", "witness_url": witness["url"], "witness_revision": witness["revision"], "witness_body_sha256": witness["body_sha256"]}
    gaps = ["period_unverified", "overtime_unverified", "native_action_rules_unverified", "original_provider_observation_unverified"]
    if identity["player_id"] is None: gaps.append("canonical_player_identity_unresolved")
    if identity["team_id"] is None: gaps.append("canonical_team_identity_unresolved")
    if identity["team_label"] is None or identity["opponent_label"] is None: gaps.append("historical_team_opponent_unresolved")
    if identity["event_start"] is None: gaps.append("scheduled_start_unresolved")
    if supplied_price_fields and not prices: gaps.append("supplied_price_format_unverified")
    if source_claims and any(key in source_claims for key in ("published", "tracking_only")):
        # These are raw source assertions, never pregame model features. They
        # disclose the upstream population instead of implying a complete board.
        gaps.append("upstream_preselection_tracking_not_complete_board")
    if not directions: gaps.append("offered_directions_unverified")
    if not category: gaps.append("category_unmapped")
    if source_use["private_research"] is not True: gaps.append("private_research_use_unadmitted")
    result = {"schema_version": SCHEMA_VERSION, "source": src, "identity": identity, "category": category,
              "period": {"code": "UNKNOWN", "overtime": "UNKNOWN", "basis": "UNKNOWN"},
              "threshold": _decimal(threshold), "available_directions": list(directions), "directions_status": "SOURCE_EXPLICIT" if directions else "UNKNOWN",
              "variant": {"code": variant, "basis": "SOURCE_EXPLICIT" if variant != "UNKNOWN" else "UNKNOWN"},
              "prices": list(prices), "supplied_price_fields": dict(supplied_price_fields or {}), "source_claims": dict(source_claims or {}), "price_status": "OBSERVED" if prices else "PRICE_UNAVAILABLE",
              "clocks": {"source_observed_at": _clock(asserted_clock), "mirror_scraped_at": _clock(mirror_clock), "repository_existence_bound_at": existence, "retrieved_at": _clock(retrieved_at), "imported_at": _clock(imported_at)},
              "timing_evidence": timing, "source_use": dict(source_use),
              "eligibility": {"statistical_threshold_comparison": bool(category and source_use["private_research"] is True), "strict_actual_line": False, "prospective": False, "native_settlement": False, "financial": False, "gaps": gaps}}
    result["line_id"] = digest(result)
    return validate_line(result)


def _identity(*, name, event_id=None, event_namespace=None, team=None, opponent=None, start=None):
    return {"league": "NBA", "event_namespace": event_namespace, "event_id": event_id,
            "player_namespace": None, "player_id": None, "player_name": _text(name, "player"),
            "team_namespace": None, "team_id": None, "team_label": team, "opponent_id": None,
            "opponent_label": opponent, "event_start": _clock(start)}


def import_prizepicks(raw, source, *, retrieved_at, imported_at, source_use, witness=None):
    """Normalize each original mirror row; no side/period/venue identity invented."""
    body_hash = _raw(raw); body = _json(raw)
    _need(type(body) is dict and body.get("sport") == "NBA" and body.get("source") == "PrizePicks API" and type(body.get("props")) is list, "Unsupported NBA mirror envelope")
    _need(source.get("platform") == "prizepicks", "Mirror attribution must remain PrizePicks (third party)")
    rows = body["props"]
    _need(len(rows) <= MAX_ROWS and type(body.get("totalProps")) is int and body["totalProps"] == len(rows), "Mirror row count mismatch or exceeded bound")
    # A conflicting game revision invalidates every associated row, rather than
    # treating whichever row appeared first as authoritative.
    game_versions = {}
    for row in rows:
        if type(row) is not dict or type(row.get("gameId")) is not str:
            continue
        try:
            start = _clock(row.get("startTimeIso"))
            team, opponent = row.get("teamCode"), row.get("opponentCode")
            if start and type(team) is str and type(opponent) is str:
                game_versions.setdefault(row["gameId"], set()).add((start, tuple(sorted((team, opponent)))))
        except (IntegrityError, TypeError, ValueError):
            continue
    conflicts = {key for key, versions in game_versions.items() if len(versions) > 1}
    records = []; quarantine = []; coverage = Counter(); observed = Counter()
    for index, row in enumerate(rows):
        if type(row) is dict and row.get("sport") == "NBA":
            observed[LABELS.get(row.get("stat")) or "UNMAPPED"] += 1
        try:
            _need(type(row) is dict and row.get("sport") == "NBA", "Conflicting row league")
            category = LABELS.get(row.get("stat")); game = row.get("gameId")
            _need(game is None or type(game) is str, "Invalid mirror event identity")
            _need(game not in conflicts, "Conflicting same-snapshot event identity")
            team, opponent = row.get("teamCode"), row.get("opponentCode")
            _need(team is None or opponent is None or team != opponent, "Contradictory event teams")
            if row.get("startDateCST") is not None:
                _need(row.get("startTimeIso") is not None and utc(row["startTimeIso"]).astimezone(ZoneInfo("America/Chicago")).date().isoformat() == row["startDateCST"], "Conflicting Central slate date")
            record = _make(row, index, source=source, body_hash=body_hash, retrieved_at=retrieved_at, imported_at=imported_at, source_use=source_use,
                           identity=_identity(name=row["player"], event_id=game, event_namespace="enkday-prizepicks-mirror" if game is not None else None,
                                              team=row.get("teamCode"), opponent=row.get("opponentCode"), start=row.get("startTimeIso")),
                           category=category, threshold=row["line"], mirror_clock=body.get("scrapedAt"), witness=witness,
                           variant="STANDARD" if row.get("oddsType") == "standard" else "UNKNOWN",
                           asserted_clock=row.get("providerFetchedAt"),
                           source_claims={k: row[k] for k in ("projectionId", "playerId", "status", "providerFetchedAt", "Team", "Opponent", "startDateCST", "startTime", "startTimeCST", "stat", "oddsType") if k in row})
            records.append(record); coverage[category or "UNMAPPED"] += 1
        except (IntegrityError, KeyError, TypeError, ValueError) as exc:
            quarantine.append({"row_index": index, "row_sha256": digest(row), "reason": str(exc)})
    return {"schema_version": REPORT_VERSION, "source_body_sha256": body_hash, "raw_rows": len(rows), "parsed_rows": len(records), "records": records, "quarantine": quarantine,
            "coverage": {cat: {"observed": observed[cat], "parsed": coverage[cat], "status": "OBSERVED_PARSED" if coverage[cat] else "OBSERVED_UNPARSED" if observed[cat] else "UNOBSERVED_IN_BOUNDED_SAMPLE"} for cat in CATEGORIES},
            "additional_research_coverage": {cat: {"observed": observed[cat], "parsed": coverage[cat], "status": "OBSERVED_PARSED" if coverage[cat] else "OBSERVED_UNPARSED" if observed[cat] else "UNOBSERVED_IN_BOUNDED_SAMPLE", "current_R0_K0_probability_support": False} for cat in ADDITIONAL_CATEGORIES},
            "unmapped_rows": coverage["UNMAPPED"], "complete_contracts": 0, "prospective_forecasts": 0}


def _csv_rows(raw, profile, schema_evidence=None):
    """Yield every complete row or a quarantine marker; never zip away columns."""
    _raw(raw); _need(type(profile) is str and profile in CSV_PROFILES, "Unsupported CSV source profile")
    try:
        text = raw.decode("utf-8-sig")
        reader = csv.reader(io.StringIO(text, newline=""), strict=True)
        header = next(reader)
    except (UnicodeDecodeError, csv.Error, StopIteration) as exc:
        raise IntegrityError("Invalid CSV original/header") from exc
    _need(len(header) == len(set(header)), "Duplicate CSV header")
    required = {"FANDUEL_TRACKING_V1": {"game_date", "player", "prop", "line", "source", "bookmaker", "event_id", "commence_time", "snapshot_ts", "over_price", "under_price", "dec_over", "dec_under", "logged_at"},
                "DK_FD_HISTORY_V1": set(DK_HEADER),
                "ESPN_SHEET_V1": {"Date", "Game", "Team", "Opponent", "Player", "Market", "Line"}}[profile]
    _need(required <= set(header), "Missing required CSV columns")
    if profile == "DK_FD_HISTORY_V1": _need(header == DK_HEADER, "Unrecognized history header order")
    index = -1
    while True:
        try:
            values = next(reader)
        except StopIteration:
            return
        except csv.Error as exc:
            raise IntegrityError("Truncated or malformed CSV record") from exc
        index += 1
        _need(index < MAX_ROWS, "CSV exceeds bounded row count; no truncation")
        effective = header
        if len(values) != len(header):
            if profile == "DK_FD_HISTORY_V1" and len(values) == 16 and schema_evidence is not None:
                _need(set(schema_evidence) == {"header_15_revision", "header_15_sha256", "header_16_revision", "header_16_sha256", "appended_field"}, "Invalid writer evidence")
                for key in ("header_15_revision", "header_16_revision"):
                    value = schema_evidence[key]
                    _need(type(value) is str and len(value) == 40 and all(x in "0123456789abcdef" for x in value), "Invalid writer revision")
                _hash(schema_evidence["header_15_sha256"], "15-field writer hash"); _hash(schema_evidence["header_16_sha256"], "16-field writer hash")
                _need(schema_evidence["appended_field"] == "p_appear", "Unverified appended history field")
                effective = header + ["p_appear"]
            else:
                yield index, None, values, "unmapped_csv_width"
                continue
        yield index, dict(zip(effective, values)), values, None


def _confirmed_american(raw_price, raw_decimal, key, side):
    """Use both supplied representations; never infer a multiplier's odds unit."""
    try:
        american = Decimal(raw_price); decimal = Decimal(raw_decimal)
    except (InvalidOperation, TypeError): return None
    if not american.is_finite() or not decimal.is_finite() or abs(american) < 100 or decimal <= 1: return None
    implied = Decimal(1) + (american / Decimal(100) if american > 0 else Decimal(100) / -american)
    if abs(implied - decimal) > Decimal("0.000000001"): return None
    return {"direction": side, "format": "AMERICAN", "value": str(american), "source_key": key}


def iter_history_csv(raw, source, *, profile, retrieved_at, imported_at, source_use, schema_evidence=None) -> Iterator[dict]:
    """Stream inspections so a large source need not duplicate its whole table.

    Each result is PARSED or QUARANTINED and points to the exact original row.
    The optional 16-column mapping requires separately retained writer evidence.
    Raw model, outcome and future columns are never passed to `_make`.
    """
    body_hash = _raw(raw)
    for index, row, original_values, reason in _csv_rows(raw, profile, schema_evidence):
        if reason:
            yield {"status": "QUARANTINED", "row_index": index, "row_sha256": digest(original_values), "reason": reason}
            continue
        try:
            prices = []; supplied = {}; directions = []; start = None; event = None; namespace = None; source_clock = None; logged = None
            if profile == "FANDUEL_TRACKING_V1":
                _need(row["bookmaker"] == "fanduel" and row["source"] == "odds_api_fanduel", "Conflicting FanDuel source attribution")
                name, stat, line = row["player"], row["prop"], row["line"]
                team = opponent = None; start = row["commence_time"]
                event, namespace = row["event_id"], "odds-api-event"
                _text(event, "historical event")
                source_clock, logged = row["snapshot_ts"], row["logged_at"]
                variant = "STANDARD" if row.get("projection_type") == "standard" and row.get("is_promo") == "False" else "UNKNOWN"
                supplied = {k: row[k] for k in ("over_price", "under_price", "dec_over", "dec_under")}
                for side, key, dec_key in (("OVER", "over_price", "dec_over"), ("UNDER", "under_price", "dec_under")):
                    if row[key] != "": directions.append(side)
                    price = _confirmed_american(row[key], row[dec_key], key, side)
                    if price is not None: prices.append(price)
            elif profile == "DK_FD_HISTORY_V1":
                _need(row["book"] in {"draftkings", "fanduel"}, "Unrecognized originating book")
                name, stat, line = row["player"], row["market"], row["line"]
                team, opponent = row["team"], row["opp"]
                _need(team != opponent and bool(team) and bool(opponent), "Conflicting/missing event teams")
                source_clock = row["fetched_utc"]
                variant = "UNKNOWN"  # Writer says main, but no per-row original designation survives.
                supplied = {key: row[key] for key in ("over_price", "under_price")}
                directions = [side for side, key in (("OVER", "over_price"), ("UNDER", "under_price")) if row[key] != ""]
            else:
                name, stat, line = row["Player"], row["Market"], row["Line"]
                team, opponent = row["Team"], row["Opponent"]
                _need(team != opponent and bool(team) and bool(opponent), "Conflicting/missing event teams")
                variant = "UNKNOWN"  # A calendar date is not a quote observation clock.
            src = dict(source)
            if profile == "DK_FD_HISTORY_V1": src["platform"] = row["book"]
            elif profile == "FANDUEL_TRACKING_V1": src["platform"] = "fanduel"
            record = _make(original_values, index, source=src, body_hash=body_hash, retrieved_at=retrieved_at, imported_at=imported_at, source_use=source_use,
                           identity=_identity(name=name, event_id=event, event_namespace=namespace, team=team, opponent=opponent, start=start),
                           category=LABELS.get(stat), threshold=line, variant=variant, directions=directions, prices=prices,
                           asserted_clock=source_clock, mirror_clock=logged, supplied_price_fields=supplied,
                           source_claims={k: row[k] for k in ("game_date", "Date", "Game", "bookmaker", "source", "projection_type", "is_promo", "fetched_utc", "snapshot_ts", "logged_at", "published", "tracking_only") if k in row})
            if source_clock and start:
                _need(utc(source_clock) < utc(start), "Quote claim is at/after listed game start")
            yield {"status": "PARSED", "row_index": index, "record": record}
        except (IntegrityError, KeyError, TypeError, ValueError) as exc:
            yield {"status": "QUARANTINED", "row_index": index, "row_sha256": digest(original_values), "reason": str(exc)}


def inspect_csv(raw, *, profile, schema_evidence=None):
    """Schema-only inventory retaining bad-width counts, not a use admission."""
    _raw(raw); widths = Counter(); reasons = Counter(); dates = Counter(); categories = Counter(); books = Counter(); unique = set(); players = set(); events = set(); raw_rows = 0
    for index, row, values, reason in _csv_rows(raw, profile, schema_evidence):
        raw_rows += 1; widths[len(values)] += 1
        if reason: reasons[reason] += 1; continue
        if profile == "FANDUEL_TRACKING_V1":
            date, name, stat, line, book = row["game_date"], row["player"], row["prop"], row["line"], row["bookmaker"]
            event = row["event_id"]
            key = (event, name, stat, line, book, row["snapshot_ts"])
        elif profile == "DK_FD_HISTORY_V1":
            date, name, stat, line, book = row["game_date"], row["player"], row["market"], row["line"], row["book"]
            event = (date, row["team"], row["opp"])
            key = (date, row["team"], row["opp"], name, stat, line, book)
        else:
            date, name, stat, line, book = row["Date"], row["Player"], row["Market"], row["Line"], "ESPN_ATTRIBUTION_UNVERIFIED"
            event = (date, row["Game"])
            key = (date, row["Game"], row["Team"], name, stat, line)
        dates[date] += 1; players.add(name); events.add(event); unique.add(key); categories[LABELS.get(stat) or "UNMAPPED"] += 1; books[book] += 1
    return {"schema_version": REPORT_VERSION, "profile": profile, "original_sha256": hashlib.sha256(raw).hexdigest(), "original_bytes": len(raw), "raw_rows": raw_rows,
            "width_counts": dict(widths), "quarantine": dict(reasons), "mapped_rows": raw_rows - sum(reasons.values()), "unique_terms": len(unique),
            "unique_players": len(players), "unique_event_keys": len(events), "date_count": len(dates), "first_date": min(dates) if dates else None, "last_date": max(dates) if dates else None,
            "categories": dict(categories), "book_labels": dict(books), "complete_contracts": 0, "use_admitted": False,
            "counting_note": "Distinct keys are source-specific. Team-oriented keys can count both team views of one game; this is not canonical NBA event coverage. Repeated snapshots are not independent outcomes."}
