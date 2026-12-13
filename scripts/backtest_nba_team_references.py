"""Replay the frozen team point laws with verified, earlier-only schedule history."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date, timedelta
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path

from multisport_lab.integrity import canonical, stamp
from multisport_lab.nba_game_research import (
    CENTRAL, MAX_SCHEDULE_BYTES, MAX_TEAM_BOX_BYTES, Game, game_predictions, lined_history,
    paired_possessions, require, source_rows,
)
from scripts.prepare_nba_panel import read_parquet

SEASONS = ("2024", "2025", "2026", "2027")
LAST_DAY = date(2026, 12, 11)
SCOPE_SHA256 = "676e022ad6e5db7c2403e195c7335174a36818b5e8d46cada8a845ee57f853ff"
CURRENT_SCHED_SHA256 = "e108c5261e71066a5915399adaa50c669cc3300cb0874dc44c9220f07177ca70"
CURRENT_TEAM_SHA256 = "86a2690a11888e724fcb4bb5cfa13f4611de2b26a8cdf7a81b9f33022df193c5"
HISTORICAL_TEAM_ASSETS = {
    "2024": (200185, "c150894729fd03ee6ac0f73b7f6366775495857f505b32c309837a78990e0c6c"),
    "2025": (200464, "02484161355b0cd77b391017701364def98a88fc0412b55a2e00ccf03453cd68"),
    "2026": (206125, "cc3e89be566d1850725b2fa980055189eb998e724a15699743d288d607951938"),
}


def cell(value):
    if type(value) is bool:
        return str(value).lower()
    if type(value) is float and value.is_integer():
        return str(int(value))
    return str(value)


def historical_team_rows(directory, season):
    path = directory / f"team_box_{season}.parquet"
    expected_bytes, expected_sha = HISTORICAL_TEAM_ASSETS[season]
    with path.open("rb") as stream:
        wire = stream.read(expected_bytes+1)
    require(len(wire) == expected_bytes and sha256(wire).hexdigest() == expected_sha,
            "Historical team box identity differs")
    rows,evidence = read_parquet(path)
    require(evidence["sha256"] == expected_sha, "Team box changed during parsing")
    return [{key:cell(value) for key,value in row.items()} for row in rows]


def replay_possessions(rows, finals):
    """Identify incomplete historical inputs before using the unchanged possession law."""
    required = ("field_goals_attempted", "free_throws_attempted", "offensive_rebounds", "total_turnovers")
    rows = list(rows)
    incomplete = {row["game_id"] for row in rows if row["game_id"] in finals
        and any(row.get(field) in {None,"","None","NA","nan"} for field in required)}
    possessions,gaps = paired_possessions(rows,{event:game for event,game in finals.items() if event not in incomplete})
    gaps.update({event:"MISSING_TEAM_POSSESSION_COUNT" for event in incomplete})
    return possessions,gaps


def season_finals(rows, season):
    inventory = {}
    excluded = defaultdict(int)
    for row in rows:
        if (cell(row["season"]), cell(row["season_type"])) != (season,"2"):
            excluded["outside_regular_season_stage"] += 1
            continue
        if row["status_type_name"] != "STATUS_FINAL":
            require(cell(row["status_type_completed"]) == "false", "Nonfinal schedule reports completed")
            excluded["nonfinal"] += 1
            continue
        normalized = {key:cell(value) for key,value in row.items()}
        for key in ("format_regulation_periods","status_period"):
            text = normalized[key]
            if text.endswith(".0") and text[:-2].isdecimal():
                normalized[key] = text[:-2]
        periods = normalized["status_period"]
        if normalized["format_regulation_periods"] != "4" or not periods.isdecimal() or int(periods) < 4:
            excluded["nonstandard_or_unresolved_duration"] += 1
            continue
        game = Game.from_schedule(normalized)
        if season == "2027" and game.starts_at.astimezone(CENTRAL).date() > LAST_DAY:
            excluded["after_current_season_cap"] += 1
            continue
        require(game.event_id not in inventory, "Duplicate regular-season final")
        if min(int(game.home_id),int(game.away_id)) < 1 or max(int(game.home_id),int(game.away_id)) > 30:
            excluded["nonstandard_team_identity"] += 1
            continue
        inventory[game.event_id] = game
    return inventory, dict(excluded)


def replay(finals, possessions):
    rows = []
    history = {}
    cursor = 0
    games = sorted(finals.values(),key=lambda game:(game.starts_at, game.event_id))
    for game in games:
        cutoff = game.starts_at - timedelta(minutes=90)
        day = game.starts_at.astimezone(CENTRAL).date()
        while cursor < len(games) and games[cursor].starts_at + timedelta(days=1) <= cutoff:
            earlier = games[cursor]
            require(earlier.starts_at.astimezone(CENTRAL).date() < day
                and earlier.event_id != game.event_id, "Current result entered earlier-only team history")
            history[earlier.event_id] = earlier
            cursor += 1
        possessions_before = {event:possessions[event] for event in history if event in possessions}
        league_efficiency = (100 * sum(history[event].home_score + history[event].away_score
            for event in possessions_before) / (2 * sum(possessions_before.values()))) if possessions_before else None
        target = replace(game, status="RECONSTRUCTED_TARGET", is_final=False,
            home_score=None, away_score=None, overtime_periods=None)
        forecast = game_predictions(target,history=lined_history(history),possessions=possessions_before,
            league_efficiency=league_efficiency)
        rows.append({"event_id":game.event_id,"central_date":day.isoformat(),"cutoff":stamp(cutoff),
            "home_score":game.home_score,"away_score":game.away_score,
            "winner":game.home_id if game.home_score>game.away_score else game.away_id,
            "methods":{row["method"]:row for row in forecast}})
    return rows


def score(rows, method):
    available = [row for row in rows if row["methods"][method]["status"] != "UNAVAILABLE"]
    picks = [row for row in available if row["methods"][method]["predicted_winner"] is not None]
    wins = sum(row["methods"][method]["predicted_winner"] == row["winner"] for row in picks)
    result = {"games":len(rows),"available":len(available),"unavailable":len(rows)-len(available),
        "abstentions":len(available)-len(picks),"winner_wins":wins,"winner_losses":len(picks)-wins,
        "winner_accuracy":wins/len(picks) if picks else None}
    forecasts = [row for row in available if row["methods"][method]["status"] == "POINT_FORECAST"]
    errors = defaultdict(list)
    for row in forecasts:
        predicted = row["methods"][method]
        h = predicted["home_points"]-row["home_score"]
        a = predicted["away_points"]-row["away_score"]
        errors["team_score"].extend((h,a))
        errors["margin"].append(h-a)
        errors["total"].append(h+a)
    result["numerical"] = {key:{"n":len(values),"mae":sum(map(abs,values))/len(values),
        "rmse":sqrt(sum(x*x for x in values)/len(values)),"bias":sum(values)/len(values)}
        for key,values in errors.items()}
    return result


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("scope",type=Path)
    parser.add_argument("historical",type=Path)
    parser.add_argument("current_schedule",type=Path)
    parser.add_argument("current_team_box",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--historical-team-boxes",type=Path)
    args=parser.parse_args()
    raw=args.scope.read_bytes()
    require(sha256(raw).hexdigest()==SCOPE_SHA256,"Historical publisher scope differs")
    require(args.output.resolve().is_relative_to(Path("/workspace/private")),"Team replay must stay owner-private")
    scope=json.loads(raw)
    result={}
    methods=("HOME","PRIOR_WIN_PCT","G0","G1","G2","G3")
    for season in SEASONS:
        if season == "2027":
            rows=source_rows(args.current_schedule,max_bytes=MAX_SCHEDULE_BYTES,sha=CURRENT_SCHED_SHA256)
        else:
            asset=next(x for x in scope["assets"] if (str(x["season"]),x["role"]) == (season,"schedule"))
            rows,evidence=read_parquet(args.historical/asset["name"])
            require(evidence["sha256"]==asset["sha256"] and evidence["bytes"]==asset["bytes"],"Historical schedule identity differs")
        finals, exclusions=season_finals(rows,season)
        possessions, gaps=({}, {})
        if season == "2027":
            boxes=source_rows(args.current_team_box,max_bytes=MAX_TEAM_BOX_BYTES,sha=CURRENT_TEAM_SHA256)
            possessions,gaps=replay_possessions(boxes,finals)
        elif args.historical_team_boxes is not None:
            possessions,gaps=replay_possessions(historical_team_rows(args.historical_team_boxes,season),finals)
        scored=replay(finals,possessions)
        game_pairs={}
        for first,second in (("G0","G2"),("G0","G1"),("G0","HOME"),("G0","PRIOR_WIN_PCT")):
            matched=[row for row in scored if all(row["methods"][m]["status"]!="UNAVAILABLE" for m in (first,second))]
            common_picks=[row for row in matched if all(row["methods"][m]["predicted_winner"] is not None for m in (first,second))]
            game_pairs[first+"-"+second]={"common_available":len(matched),"common_winner_picks":len(common_picks),
                "on_available":{m:score(matched,m) for m in (first,second)},
                "paired_winner_wins":{m:score(common_picks,m)["winner_wins"] for m in (first,second)}}
        result[season]={"games":len(scored),"exclusions":exclusions,"possession_games":len(possessions),
            "possession_exclusions":dict(Counter(gaps.values())) if gaps else {},
            "methods":{m:score(scored,m) for m in methods},"matched":game_pairs,"original_reconstructions":scored}
    with args.output.open("xb") as stream:
        stream.write(canonical({"protocol":"NBA_TEAM_HISTORICAL_REFERENCE_001","lane":"RECONSTRUCTED_ONLY",
            "qualifying_market_observations":0,"seasons":result}))


if __name__=="__main__":
    main()
