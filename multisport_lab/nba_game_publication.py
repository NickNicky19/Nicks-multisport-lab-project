"""Strict, independent NBA Game Predictions publication channel.

The default builder exports Central-date inventories and reconciled native
finals from exact admitted source captures. One-time private predictions enter
only an explicit owner preview, after their packet and witness are verified.
"""

from collections import defaultdict
import csv
from datetime import date, timedelta
import hashlib
import math
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from .integrity import IntegrityError, _bounded_bytes, _decode, canonical, digest, load_json, stamp, utc
from .sdv_production_common import exact, require, sha

SCHEMA = "nba-game-research-public-v1"
STATUS = "GAME_RESEARCH_ONLY"
MAX_BYTES = 1024 * 1024
MAX_FINAL_PACKS = 3
CENTRAL = ZoneInfo("America/Chicago")
POINT_METHODS = {"G0", "G1", "G2"}
METHODS = (*sorted(POINT_METHODS), "G3", "HOME_CONTROL", "WIN_RATE_CONTROL")
STATES = {"SCHEDULED", "IN_PROGRESS", "FINAL", "POSTPONED", "CANCELLED", "UNVERIFIED"}
IDENTITY = re.compile(r"[1-9][0-9]{0,17}")
PROTOCOL = re.compile(r"[A-Z0-9][A-Z0-9._-]{0,79}")
SOURCE_STATES = {
    "STATUS_SCHEDULED": "SCHEDULED", "STATUS_IN_PROGRESS": "IN_PROGRESS",
    "STATUS_HALFTIME": "IN_PROGRESS", "STATUS_END_PERIOD": "IN_PROGRESS",
    "STATUS_FINAL": "FINAL", "STATUS_POSTPONED": "POSTPONED",
    "STATUS_CANCELED": "CANCELLED", "STATUS_CANCELLED": "CANCELLED",
}
NO_METHOD = "No independently witnessed game forecast is admitted to this publication."
NO_MARKET = "No qualifying contemporaneous game market was retained."
FINAL_PENDING = "Verified final score pending. The registered final evidence could not be reconciled."
FINAL_BOUND = "Verified final score pending. This build reached its bounded final-source recovery limit."
SCHEDULED_TIME_PASSED = "Scheduled start has passed. Last retained schedule still reports this game as scheduled."
SCHEDULE_STALE = "Schedule publisher snapshot exceeds the 36-hour age limit."
CAPTURE_ERRORS = (ValueError, TypeError, KeyError, OSError, csv.Error)


def _text(value):
    return type(value) is str and value == value.strip() and 0 < len(value) <= 300


def _whole(value, low, high):
    return type(value) is int and low <= value <= high


def _score(value):
    return type(value) in (int, float) and 0 <= value <= 300 and math.isfinite(value)


def _match(value, pattern):
    return type(value) is str and pattern.fullmatch(value) is not None


def _winner(game, home, away):
    return None if home == away else game["home" if home > away else "away"]["id"]


def _validate_method(row, game, generated, method_ids, available):
    exact(row, {"method", "version", "protocol_id", "evidence_lane", "cutoff_at", "issued_at",
                "independently_verified_at", "id", "projected_home", "projected_away", "winner",
                "history_games", "win_probability", "blowout_probability"}, "public game method")
    method = row["method"]
    require(type(method) is str and method in METHODS and method != "G3" and method not in available
            and _text(row["version"]) and _match(row["protocol_id"], PROTOCOL)
            and row["evidence_lane"] == "INDEPENDENTLY_WITNESSED_RESEARCH"
            and row["win_probability"] is None and row["blowout_probability"] is None,
            "Invalid witnessed game method or unsupported probability")
    require(sha(row["id"]) not in method_ids, "Duplicate game forecast identity")
    exact(row["history_games"], {"home", "away"}, "earlier game counts")
    counts = tuple(row["history_games"][side] for side in ("home", "away"))
    require(all(_whole(count, 0, 150) for count in counts), "Invalid earlier game count")
    cutoff, issue, witness = (utc(row[key]) for key in ("cutoff_at", "issued_at", "independently_verified_at"))
    require(cutoff <= issue <= witness < utc(game["scheduled_at"]) and witness <= generated,
            "Game forecast or independent witness missed its original pregame window")
    home, away = row["projected_home"], row["projected_away"]
    if method in POINT_METHODS:
        require(_score(home) and _score(away) and row["winner"] == _winner(game, home, away)
                and min(counts) >= (10 if method == "G2" else 1),
                "Game scores, winner or earlier history differ")
    else:
        require(home is None and away is None and row["winner"] in (None, game["home"]["id"], game["away"]["id"]),
                "Winner control has a score or different team")
        require((row["winner"] == game["home"]["id"] and counts == (0, 0)) if method == "HOME_CONTROL"
                else min(counts) >= 1, "Winner control changed its registered definition")
    method_ids.add(row["id"])
    available.add(method)


def _validate_game(game, central_day, generated, event_ids, method_ids, final_ids):
    exact(game, {"event_id", "season", "scheduled_at", "home", "away", "state",
                 "reason", "methods", "unavailable", "final", "market"}, "public game inventory")
    require(_match(game["event_id"], IDENTITY) and game["event_id"] not in event_ids
            and _whole(game["season"], 2000, 2100) and type(game["state"]) is str and game["state"] in STATES
            and _text(game["reason"]) and game["market"] is None
            and type(game["methods"]) is list and len(game["methods"]) <= 5,
            "Invalid game inventory or unsupported market terms")
    for side in ("home", "away"):
        exact(game[side], {"id", "name"}, "public game team")
        require(_match(game[side]["id"], IDENTITY) and _text(game[side]["name"]), "Invalid game team")
    start = utc(game["scheduled_at"])
    require(game["home"]["id"] != game["away"]["id"] and start.astimezone(CENTRAL).date() == central_day,
            "Game sides or Central date differ")
    if game["state"] in {"IN_PROGRESS", "FINAL"}:
        require(start <= generated, "Playing state precedes the scheduled game")
    available = set()
    for method in game["methods"]:
        _validate_method(method, game, generated, method_ids, available)
    exact(game["unavailable"], set(METHODS) - available, "game availability")
    require(all(_text(reason) for reason in game["unavailable"].values()), "Missing game-method reason")
    final = game["final"]
    if final is not None:
        exact(final, {"home", "away", "observed_at", "revision", "periods"}, "public game final")
        require(game["state"] == "FINAL" and all(_whole(final[side], 1, 300) for side in ("home", "away"))
                and final["home"] != final["away"] and _whole(final["periods"], 4, 20)
                and sha(final["revision"]) not in final_ids and start <= utc(final["observed_at"]) <= generated,
                "Invalid verified game final")
        final_ids.add(final["revision"])
    event_ids.add(game["event_id"])


def validate_asset(asset, *, now):
    exact(asset, {"schema_version", "league", "generated_at", "days"}, "public game research")
    generated = utc(asset["generated_at"])
    require(asset["schema_version"] == SCHEMA and asset["league"] == "NBA" and generated <= utc(now)
            and type(asset["days"]) is list and len(asset["days"]) <= 366,
            "Invalid game research asset or publication clock")
    dates, event_ids, method_ids, final_ids = set(), set(), set(), set()
    for day in asset["days"]:
        exact(day, {"central_date", "schedule_observed_at", "expected_games", "entries"}, "public Central game date")
        central_day = date.fromisoformat(day["central_date"])
        require(central_day.isoformat() == day["central_date"] and central_day not in dates
                and utc(day["schedule_observed_at"]) <= generated and _whole(day["expected_games"], 0, 32)
                and type(day["entries"]) is list and len(day["entries"]) == day["expected_games"],
                "Game day inventory is incomplete or duplicated")
        for game in day["entries"]:
            _validate_game(game, central_day, generated, event_ids, method_ids, final_ids)
        dates.add(central_day)
    require(len(canonical(asset)) <= MAX_BYTES, "Game research exceeds public byte limit")
    return asset


def read_asset(data_dir, descriptor, *, now):
    exact(descriptor, {"path", "sha256", "generated_at", "status", "retained", "error", "bytes"},
          "public game descriptor")
    expected = sha(descriptor["sha256"])
    require(descriptor["path"] == f"nba-games.{expected}.json" and descriptor["status"] == STATUS
            and _whole(descriptor["bytes"], 1, MAX_BYTES) and type(descriptor["retained"]) is bool
            and (_text(descriptor["error"]) if descriptor["retained"] else descriptor["error"] is None),
            "Invalid game descriptor")
    raw = _bounded_bytes(Path(data_dir) / descriptor["path"], MAX_BYTES)
    require(len(raw) == descriptor["bytes"] and hashlib.sha256(raw).hexdigest() == expected,
            "Game research asset bytes differ")
    asset = validate_asset(_decode(raw), now=now)
    require(asset["generated_at"] == descriptor["generated_at"], "Game asset clock differs")
    return asset


def _entry(event_id, season, start, home, away, state, reason):
    return {"event_id": event_id, "season": season, "scheduled_at": stamp(start), "home": home, "away": away,
            "state": state, "reason": reason, "methods": [], "unavailable": dict.fromkeys(METHODS, NO_METHOD) | {"G3": NO_MARKET},
            "final": None, "market": None}


def _one_asset(days, now):
    return validate_asset({"schema_version": SCHEMA, "league": "NBA", "generated_at": stamp(now), "days": days}, now=now)


def _recover_capture(attempt, archive, now):
    from .sdv_production_runner import recover_source_pack

    pack, sources = recover_source_pack(attempt["source_pack_ref"], archive)
    roles = {"schedule", "boxscore"} if attempt["phase"] == "FINAL" else {"schedule", "roster"}
    require(utc(attempt["started_at"]) <= utc(pack["requests"][0]["retrieval_started_at"])
            <= utc(pack["captured_at"]) <= utc(now) and len(pack["requests"]) == attempt["used_gets"]
            and set(sources) == roles, "Schedule pack is outside its registered capture")
    return pack, sources


def _latest_schedule(attempts, archive, now):
    """Keep the inventory independent of an unavailable newest final pack."""
    newest = max(attempts, key=lambda row: (utc(row["started_at"]), row["attempt_id"]))
    try:
        pack, sources = _recover_capture(newest, archive, now)
    except CAPTURE_ERRORS:
        older = [row for row in attempts if row["phase"] in {"PLAN", "INPUT"}]
        if newest["phase"] != "FINAL" or not older:
            raise
        fallback = max(older, key=lambda row: (utc(row["started_at"]), row["attempt_id"]))
        _, sources = _recover_capture(fallback, archive, now)
        return sources["schedule"], (newest, None)
    return sources["schedule"], (newest, (pack, sources))


def _partition_final_rows(raw, event_ids, max_bytes, max_rows):
    from .nba_game_research_grading import exact_rows

    selected = defaultdict(list)
    for number, row in enumerate(exact_rows(raw, max_bytes), 1):
        require(number <= max_rows, "Final CSV exceeds the registered row bound")
        if row["game_id"] in event_ids:
            selected[row["game_id"]].append(row)
    return selected


def _final_identity(game, *, season_type):
    return {"event_id": game["event_id"], "home_id": game["home"]["id"], "away_id": game["away"]["id"],
            "season": str(game["season"]), "season_type": season_type, "scheduled_start": game["scheduled_at"]}


def _final_pending(game, reason):
    game["reason"] = reason + " " + game["reason"]


def _player_coverage(shards, held_branches, start, now, issue_seconds):
    if not shards:
        return "No original player forecasting assignment is retained."
    issued = sum(shard["issued_input_task_ref"] is not None for shard in shards)
    total = len(shards)
    if issued:
        return f"Original player forecasts were acknowledged for {issued} of {total} shards."
    cutoff = start - timedelta(minutes=90)
    closed = now > cutoff + timedelta(seconds=issue_seconds)
    inputs = sum(shard["input_task_ref"] is not None for shard in shards)
    if inputs:
        return (f"Pregame inputs retained for {inputs} of {total} shards. No original forecast acknowledgment."
                + (" Issuance window passed." if closed else ""))
    if now >= cutoff and any(shard["branch"] in held_branches for shard in shards):
        return "A worker was assigned. No bound pregame input or original forecast acknowledgment is retained."
    if closed:
        return "The listed issuance window passed without a retained input or forecast acknowledgment."
    return "Player forecasts pending. No bound pregame input or original forecast acknowledgment is retained yet."


def _bound_plan_event(identity, cycle, day, archive, cache, now):
    from .sdv_production_inputs import validate_plan

    day_key = day["game_date"]
    if day_key not in cache:
        cache[day_key] = None
        plan = validate_plan(archive.get_json(day["plan_ref"]))
        require(plan["mode"] == "PROSPECTIVE_RESEARCH" and plan["plan_id"] == day["plan_id"]
                and plan["game_date"] == day_key and utc(plan["planned_at"]) <= utc(now),
                "Game final lacks its exact registered prospective day plan")
        cache[day_key] = ({event["cycle_id"]: event["event"] for event in plan["events"]}, plan["policy"])
    require(cache[day_key] is not None, "Registered game plan readback already failed")
    bound, policy = cache[day_key]
    require(cycle in bound, "Game final is outside its frozen plan population")
    event = bound[cycle]
    unchanged = {"event_id": event["event_id"], "home_id": event["home_team_id"], "away_id": event["away_team_id"],
                 "season": str(event["season_ending_year"]), "season_type": event["season_type"],
                 "scheduled_start": event["event_starts_at"]}
    require(identity == unchanged, "Current schedule differs from the original game plan")
    return unchanged, policy


def _reconcile_final(identity, schedule_rows, box_rows, attempt, pack, sources, policy):
    from .nba_game_research_grading import final_for_event

    start = utc(identity["scheduled_start"])
    deadline = start + timedelta(days=policy["correction_capture_days"])
    metadata = tuple(data[1] for data in sources.values())
    clocks = tuple(utc(item["retrieved_at"]) for item in metadata)
    capture = utc(pack["captured_at"])
    minimum = start + timedelta(seconds=policy.get("final_capture_minimum_game_age_seconds", 0))
    require(all(item["asset_name"].endswith(f"_{identity['season']}.csv")
                and start <= utc(item["publisher_updated_at"]) <= utc(item["retrieved_at"])
                for item in metadata) and minimum <= utc(attempt["started_at"]) <= min(clocks)
                <= max(clocks) <= capture <= deadline,
            "Game final is outside its registered source window")
    require(all(row["uid"] == f"s:40~l:46~e:{identity['event_id']}~c:{identity['event_id']}"
                and row["time_valid"] == "true" for row in schedule_rows), "Invalid final event identity or clock")
    result = final_for_event(identity, schedule_rows, box_rows)
    require(result["status"] == "FINAL", "Final schedule or player totals are incomplete")
    periods = 4 + result["overtime_periods"]
    require(_whole(periods, 4, 20), "Final period count is outside the game publication contract")
    final = {"home": result["home_score"], "away": result["away_score"], "observed_at": stamp(max(clocks)),
             "periods": periods}
    return {**final, "revision": digest({"event": identity, "final": final, "attempt_id": attempt["attempt_id"],
                                        "source_pack_id": pack["source_pack_id"]})}


def _add_finals(games, cycles, attempts, archive, now, policy, schedule_read):
    from .nba_game_research import MAX_SCHEDULE_BYTES

    # The final pack is for the exact native capture reservation. Publish
    # only its scoped retained cycles, never unrelated rows from the season
    # CSV. Use the latest captured attempt per scope, preserving unresolved
    # conflicts rather than falling back to a superseded final.
    latest, conflicts = {}, set()
    for attempt in attempts:
        if attempt["phase"] != "FINAL":
            continue
        for cycle in attempt["scope"]:
            current = latest.get(cycle)
            if current is None or utc(current["started_at"]) < utc(attempt["started_at"]):
                latest[cycle] = attempt
                conflicts.discard(cycle)
            elif current["started_at"] == attempt["started_at"] and current != attempt:
                conflicts.add(cycle)
    grouped = defaultdict(list)
    for event_id, (game, identity) in games.items():
        if game["state"] in {"POSTPONED", "CANCELLED", "UNVERIFIED"}:
            continue
        game_date = utc(game["scheduled_at"]).date().strftime("%Y%m%d")
        active = [cycle for cycle, day in cycles[event_id].items() if day["game_date"].replace("-", "") == game_date]
        if len(active) != 1 or active[0] in conflicts:
            if active:
                _final_pending(game, FINAL_PENDING)
            continue
        attempt = latest.get(active[0])
        if attempt is not None:
            grouped[attempt["attempt_id"]].append((attempt, game, identity, active[0], cycles[event_id][active[0]]))
    selected = sorted(grouped.values(),
                      key=lambda group: (utc(group[0][0]["started_at"]), group[0][0]["attempt_id"]), reverse=True)
    schedule_attempt, schedule_capture = schedule_read
    final_reads = int(schedule_attempt["phase"] == "FINAL")
    plan_cache = {}
    for group in selected:
        attempt = group[0][0]
        try:
            if attempt["attempt_id"] == schedule_attempt["attempt_id"]:
                require(schedule_capture is not None, "Final archive attempt already unreadable")
                pack, sources = schedule_capture
            else:
                if final_reads >= MAX_FINAL_PACKS:
                    for _, game, _, _, _ in group:
                        _final_pending(game, FINAL_BOUND)
                    continue
                final_reads += 1
                pack, sources = _recover_capture(attempt, archive, now)
            event_ids = {game["event_id"] for _, game, _, _, _ in group}
            rows = _partition_final_rows(sources["schedule"][0], event_ids, MAX_SCHEDULE_BYTES,
                                         policy["maximum_source_rows"])
            boxes = _partition_final_rows(sources["boxscore"][0], event_ids, policy["maximum_csv_bytes"],
                                          policy["maximum_source_rows"])
        except CAPTURE_ERRORS:
            for _, game, _, _, _ in group:
                _final_pending(game, FINAL_PENDING)
            continue
        for _, game, identity, cycle, day in group:
            try:
                event_id = game["event_id"]
                original, event_policy = _bound_plan_event(identity, cycle, day, archive, plan_cache, now)
                game["final"] = _reconcile_final(original, rows[event_id], boxes[event_id],
                                                attempt, pack, sources, event_policy)
            except CAPTURE_ERRORS:
                _final_pending(game, FINAL_PENDING)
            else:
                game["state"] = "FINAL"
                game["reason"] = "Final score reconciled to both teams' retained player box scores."


def make_schedule_asset(root, *, now, archive=None):
    """Project a bounded Central-date inventory from an admitted exact publisher capture."""
    from . import sdv_production_common as common
    from .sdv_production_archive import GitHubReleaseArchive
    from .sdv_production_inputs import _table
    from .sdv_production_publication import STATE_PATH
    from .sdv_production_runner import validate_registry
    from .sdv_recurring_plan import SCHEDULE_FIELDS

    path = Path(root) / STATE_PATH
    require(path.is_file() and not any(part.is_symlink() for part in (path, *path.parents)),
            "No verified NBA schedule was prepared for this build")
    state = load_json(path, max_bytes=4 * MAX_BYTES)
    exact(state, {"schema_version", "registry", "shards", "archived_days"}, "prepared publication state")
    require(state["schema_version"] == "nba-sdv-production-prepared-publication-v1", "Invalid publication state")
    registry = validate_registry(state["registry"])
    attempts = [*registry["attempts"], *(item for day in registry["days"] for item in day["attempts"])]
    attempts = [row for row in attempts if row["status"] == "CAPTURED"]
    require(bool(attempts), "No authenticated schedule capture is retained")
    reader = (archive or GitHubReleaseArchive()).fresh_reader()
    (raw, metadata, _), schedule_read = _latest_schedule(attempts, reader, now)
    central = utc(now).astimezone(CENTRAL).date()
    first, last = central - timedelta(days=6), central + timedelta(days=1)
    policy = common.policy_for_id(registry["policy_id"])
    observed_now = utc(now)
    stale = observed_now - utc(metadata["publisher_updated_at"]) > timedelta(
        seconds=policy["publisher_max_age_seconds"])
    inventory, by_event, cycles = defaultdict(list), defaultdict(list), defaultdict(dict)
    games = {}
    held_branches = {task["branch"] for day in registry["days"] for task in day.get("held_tasks", [])}
    for day in registry["days"]:
        for shard in day["shards"]:
            by_event[shard["event_id"]].append(shard)
            cycles[shard["event_id"]][shard["cycle_id"]] = day
    for row in _table(raw, SCHEDULE_FIELDS, "public game schedule"):
        clocks = [utc(row[key]) for key in ("date", "start_date", "game_date_time")]
        local_date = clocks[0].astimezone(CENTRAL).date()
        if not first <= local_date <= last:
            continue
        event = row["id"]
        require(clocks[0] == clocks[1] == clocks[2] and row["game_id"] == event
                and row["uid"] == f"s:40~l:46~e:{event}~c:{event}", "Schedule identity or game clocks conflict")
        state = SOURCE_STATES.get(row["status_type_name"], "UNVERIFIED")
        if (row["time_valid"] != "true" or (state == "FINAL") != (row["status_type_completed"] == "true")
                or state in {"FINAL", "IN_PROGRESS"} and clocks[0] > observed_now):
            state = "UNVERIFIED"
        bound = [shard for shard in by_event[event]
                 if cycles[event][shard["cycle_id"]]["game_date"] == clocks[0].date().isoformat()]
        reason = _player_coverage(bound, held_branches, clocks[0], observed_now, policy["generation_window_seconds"])
        if state == "FINAL":
            reason = "Schedule reports a final. " + reason
        if state == "SCHEDULED" and clocks[0] <= observed_now:
            reason = SCHEDULED_TIME_PASSED + " " + reason
        game = _entry(event, int(row["season"]), clocks[0],
            {"id": row["home_id"], "name": row["home_display_name"]},
            {"id": row["away_id"], "name": row["away_display_name"]}, state, reason)
        inventory[local_date].append(game)
        require(event not in games, "Duplicate public schedule event")
        games[event] = (game, _final_identity(game, season_type=row["season_type"]))
    _add_finals(games, cycles, attempts, reader, now, policy, schedule_read)
    if stale:
        for game, _ in games.values():
            game["reason"] = SCHEDULE_STALE + " " + game["reason"]
    days = [{"central_date": key.isoformat(), "schedule_observed_at": metadata["retrieved_at"],
             "expected_games": len(games), "entries": sorted(games, key=lambda game: (game["scheduled_at"], game["event_id"]))}
            for key, games in sorted(inventory.items())]
    return _one_asset(days, now)


def witnessed_preview(raw, witness, *, specification_sha256, packet_sha256, now):
    """Owner-authorized local projection. The normal Pages build never reads it."""
    from .nba_game_research import authenticate_packet, utc as witness_clock

    packet, originals = authenticate_packet(raw, witness, expected_specification_sha256=specification_sha256,
                                             expected_packet_sha256=packet_sha256)
    proof = stamp(witness_clock(witness["readback_observed_at"].replace(" UTC", "+00:00")))
    entries = []
    aliases = {"HOME": "HOME_CONTROL", "PRIOR_WIN_PCT": "WIN_RATE_CONTROL"}
    for original in originals.values():
        game = _entry(original["event_id"], int(original["season"]), utc(original["scheduled_start"]),
                      {"id": original["home_id"], "name": original["home_name"]},
                      {"id": original["away_id"], "name": original["away_name"]}, "SCHEDULED",
                      "A separate pregame research packet was retained and independently witnessed.")
        if not original["methods"]:
            game["reason"] = original["reason"]
        point = next((item for item in original["methods"] if item["method"] == "G0"), {})
        for item in original["methods"]:
            method = aliases.get(item["method"], item["method"])
            if item["status"] == "UNAVAILABLE":
                continue
            count_source = point if method == "WIN_RATE_CONTROL" else item
            row = {"method": method, "version": packet["formula_version"], "protocol_id": packet["pilot_id"],
                   "evidence_lane": "INDEPENDENTLY_WITNESSED_RESEARCH", "cutoff_at": packet["cutoff"],
                   "issued_at": packet["generation_completed_at"], "independently_verified_at": proof,
                   "id": digest({"packet_id": packet["packet_id"], "event_id": original["event_id"], "method": method}),
                   "projected_home": item.get("home_points"), "projected_away": item.get("away_points"),
                   "winner": item["predicted_winner"], "history_games": {side: count_source.get(side + "_history_games", 0)
                                                                         for side in ("home", "away")},
                   "win_probability": None, "blowout_probability": None}
            game["methods"].append(row)
            del game["unavailable"][method]
        entries.append(game)
    return _one_asset([{"central_date": packet["central_date"], "schedule_observed_at": packet["schedule"]["retrieved_at"],
                        "expected_games": packet["coverage"]["games_expected"], "entries": entries}], now)
