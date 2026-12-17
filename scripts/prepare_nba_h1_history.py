"""Prepare an offline edition of H1 from exact, retained native final sources."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import timedelta
import hashlib
import json
from pathlib import Path

from multisport_lab.baseline import COUNT_FIELDS, HistoricalAppearance
from multisport_lab.integrity import canonical, stamp, utc
from multisport_lab.sdv_daily_producer import retained_history
from multisport_lab import sdv_production_common as common
from multisport_lab import sdv_production_forecasts as forecasts
from multisport_lab import sdv_production_runner as runner

ROOT = Path(__file__).resolve().parents[1]
H0_SHA = "489b7148db26cc68e3096cacc1c6960d2b7652d0a82755c215efbd6a96876c8c"
STANDARD_TEAMS = {str(n) for n in range(1,31)}
MAX_EDITION_BYTES = 16 * 1024 * 1024


def chronological_rows(schedule, boxes, *, season, observed_at, freeze):
    """Use a single actually observed edition. Each row shares that conservative availability."""
    common.require(observed_at <= freeze, "H1 edition was observed after the history freeze")
    events = {}
    for row in schedule:
        event = row["game_id"]
        common.require(event.isdecimal() and event not in events, "Invalid or duplicate H1 event identity")
        events[event] = row
    groups = defaultdict(list)
    identities = set()
    for row in boxes:
        key = row["game_id"], row["athlete_id"]
        if key[1] and key in identities:
            raise ValueError("Duplicate H1 player-game identity")
        identities.add(key)
        groups[key[0]].append(row)
    excluded = Counter()
    rows = []
    participation = Counter()
    for event, row in events.items():
        if row["season"] != str(season) or row["season_type"] != "2":
            excluded["OUTSIDE_SEASON_STAGE"] += 1
            continue
        if (row["status_type_name"],row["status_type_state"],row["status_type_completed"]) != ("STATUS_FINAL","post","true"):
            excluded["NONFINAL"] += 1
            continue
        home, away = row["home_id"],row["away_id"]
        if home not in STANDARD_TEAMS or away not in STANDARD_TEAMS or home == away:
            excluded["NONSTANDARD_TEAMS"] += 1
            continue
        periods=row["format_regulation_periods"].removesuffix(".0")
        period=row["status_period"].removesuffix(".0")
        if periods != "4" or not period.isdecimal() or int(period) < 4:
            excluded["NONSTANDARD_DURATION"] += 1
            continue
        start=utc(row["game_date_time"])
        if start+timedelta(hours=4) > observed_at:
            excluded["TOO_RECENT_FOR_FINAL_HISTORY"] += 1
            continue
        if not groups[event]:
            excluded["MISSING_BOX"] += 1
            continue
        if any(not item["athlete_id"].isdecimal() or int(item["athlete_id"]) <= 0 for item in groups[event]):
            excluded["MISSING_OR_MALFORMED_ATHLETE"] += 1
            continue
        scores={home:forecasts._count(row["home_score"]),away:forecasts._count(row["away_score"])}
        subtotal=Counter()
        pending=[]
        statuses=Counter()
        try:
            for raw in groups[event]:
                line=forecasts._line(raw,row)
                common.require(forecasts._count(raw["team_score"]) == scores[line.team_id]
                    and forecasts._count(raw["opponent_team_score"]) == scores[line.opponent_id],
                    "H1 player and team final score differs")
                statuses[line.participation]+=1
                common.require(line.participation in {"APPEARED","DNP"},"Unresolved H1 appearance")
                if line.participation == "DNP":
                    continue
                common.require(line.minutes is not None and all(getattr(line,key) is not None for key in COUNT_FIELDS),
                    "Incomplete H1 appearance")
                subtotal[line.team_id]+=line.points
                pending.append(HistoricalAppearance(event,line.player_id,line.team_id,line.opponent_id,start,
                    observed_at,line.minutes,**{key:getattr(line,key) for key in COUNT_FIELDS},
                    minutes_precision=line.minutes_precision,game_duration_minutes=48+5*(int(period)-4)))
            common.require(subtotal == scores,"H1 two teams do not reconcile to final points")
        except (TypeError,ValueError,KeyError,common.IntegrityError):
            excluded["FAILED_BOX_INTEGRITY"]+=1
            continue
        participation.update(statuses)
        rows.extend(pending)
    return rows, dict(excluded), dict(participation)


def _edition(source_pack_ref, pack, sources, observed_readback_at):
    common.require(set(sources) == {"schedule","boxscore"}, "H1 requires exact final schedule and player box originals")
    captured=common.clock(pack["captured_at"])
    # A cold replay performed today can prepare only a later UTC freeze.
    freeze=observed_readback_at.replace(hour=0,minute=0,second=0,microsecond=0)+timedelta(days=1)
    schedule, box = (sources[role] for role in ("schedule","boxscore"))
    seasons = {int(item[1]["asset_name"][-8:-4]) for item in (schedule,box)}
    common.require(len(seasons) == 1, "H1 source seasons disagree")
    season = seasons.pop()
    schedule_rows = forecasts._rows(schedule[0])
    box_rows = forecasts._rows(box[0])
    current, excluded, participation=chronological_rows(schedule_rows,box_rows,season=season,
        observed_at=observed_readback_at,freeze=freeze)
    _, base, provenance=retained_history(ROOT)
    common.require(provenance["normalized_panel_sha256"]==H0_SHA and len(base)==26645,"H0 original differs")
    seen={(row.event_id,row.player_id) for row in base}
    common.require(all((row.event_id,row.player_id) not in seen for row in current),"H1 repeats part of H0")
    body={"history_version":"NBA-H1-EARLIER-EDITIONS-001","protocol":"NBA_HISTORY_FRESHNESS_COMPARISON_001",
        "status":"OFFLINE_EDITION_UNREGISTERED_FOR_ISSUANCE","freeze":stamp(freeze),
        "readback_at":stamp(observed_readback_at),"capture_at":pack["captured_at"],
        "source_pack_ref":source_pack_ref,"source_attribution":pack["attribution"],"season":season,
        "h0_sha256":H0_SHA,"h0_count":len(base),"h1_recent_rows":len(current),
        "matched_events":len({row.event_id for row in current}),"excluded":excluded,"participation":participation,
        "current_edition":[{**row.to_record(),"availability_semantics":"independently_read_native_final_edition"}
            for row in sorted(current,key=lambda row:(row.event_start,row.event_id,row.player_id))]}
    return common.seal(body,"edition_id")


def prepare_history(archive, source_pack_ref):
    """Build an offline edition using the actual completion clock of its first readback."""
    pack,sources=runner.recover_source_pack(source_pack_ref,archive)
    readback=common.now()
    common.require(common.clock(pack["captured_at"]) <= readback,"H1 readback clock conflicts with original capture")
    return _edition(source_pack_ref,pack,sources,readback)


def select_daily_history_pack(registry, *, history_freeze, observed_at):
    """Select today's latest exact, acknowledged final source for the next UTC freeze."""
    runner.validate_registry(registry)
    freeze=common.clock(history_freeze)
    start=freeze-timedelta(days=1)
    common.require(freeze.hour == freeze.minute == freeze.second == freeze.microsecond == 0
        and start <= observed_at < freeze,"H1 refresh is outside the requested UTC history day")
    finals=[attempt for attempt in registry["attempts"]
        if attempt["phase"] == "FINAL" and attempt["status"] == "CAPTURED"
        and attempt["source_pack_ref"] is not None and start <= common.clock(attempt["started_at"]) <= observed_at]
    common.require(finals,"No acknowledged final source pack for this UTC history edition")
    latest=max(common.clock(attempt["started_at"]) for attempt in finals)
    candidates=[attempt for attempt in finals if common.clock(attempt["started_at"]) == latest]
    common.require(len(candidates) == 1,"H1 has conflicting latest final capture reservations")
    return common.archive_ref(candidates[0]["source_pack_ref"])


def prepare_daily_history(archive, registry, *, history_freeze):
    """Make one offline daily edition through the existing cold archive reader."""
    ref=select_daily_history_pack(registry,history_freeze=history_freeze,observed_at=common.now())
    edition=prepare_history(archive,ref)
    common.require(edition["freeze"] == history_freeze,"H1 cold recovery crossed its requested UTC history freeze")
    common.require(len(canonical(edition))<=MAX_EDITION_BYTES,"H1 edition exceeds its proposed sixteen-MiB ceiling")
    return edition


def verify_history_edition(archive, source_pack_ref, payload):
    """Independently replay a retained edition without changing its declared clock.

    A matching replay authenticates source and normalized bytes only. Study
    admission must separately establish the edition's independent witness clock.
    """
    common.require(type(payload) is bytes and 0 < len(payload) <= MAX_EDITION_BYTES,"H1 edition exceeds its byte budget")
    body=json.loads(payload)
    common.require(type(body) is dict and canonical(body) == payload,"H1 edition bytes are not canonical")
    common.check_seal(body,"edition_id")
    common.require(body.get("source_pack_ref") == source_pack_ref,"H1 source pack reference differs")
    pack,sources=runner.recover_source_pack(source_pack_ref,archive)
    observed=common.clock(body.get("readback_at"))
    common.require(common.clock(pack["captured_at"]) <= observed <= common.now(),"H1 edition clock conflicts with original capture")
    replay=_edition(source_pack_ref,pack,sources,observed)
    common.require(payload == canonical(replay),"H1 edition differs from its replayed original bytes")
    return replay


def verify_history_freeze(archive, source_pack_ref, payload, *, history_freeze,
                          independent_readback):
    """Return a pinned input manifest after a caller authenticates a private witness.

    The operating writer must independently retrieve the exact bytes and clock
    from its approved witness service. A local receipt cannot stand in for it.
    No prospective issuer currently calls this research-only boundary.
    """
    edition=verify_history_edition(archive,source_pack_ref,payload)
    freeze=common.clock(history_freeze)
    common.require(freeze == common.clock(edition["freeze"]),"H1 edition belongs to a different UTC freeze")
    common.require(callable(independent_readback),"H1 requires an independent authenticated witness reader")
    witness=independent_readback()
    common.exact(witness,{"receipt_id","observed_at","payload"},"independent private H1 readback")
    common.require(type(witness["receipt_id"]) is str and 0 < len(witness["receipt_id"]) <= 256
        and type(witness["payload"]) is bytes and witness["payload"] == payload,
        "H1 independent witness bytes differ")
    witnessed=common.clock(witness["observed_at"])
    common.require(common.clock(edition["readback_at"]) <= witnessed < freeze and witnessed <= common.now(),
        "H1 independent readback missed the history freeze")
    return common.seal({"schema_version":"nba-h1-private-history-freeze-v1",
        "protocol":"NBA_HISTORY_FRESHNESS_COMPARISON_001","history_freeze":stamp(freeze),
        "h0_panel_sha256":H0_SHA,"h1_edition_sha256":hashlib.sha256(payload).hexdigest(),
        "h1_edition_id":edition["edition_id"],"h1_source_pack_ref":source_pack_ref,
        "witness_id":witness["receipt_id"],"witness_observed_at":stamp(witnessed),
        "status":"INPUT_REPLAY_ONLY_NO_ISSUANCE_AUTHORITY"},"manifest_id")


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("source_pack_ref",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--verify-existing",action="store_true")
    parser.add_argument("--registry-freeze",help="Interpret the first path as a cold registry for this next UTC freeze")
    args=parser.parse_args()
    # The CLI starts with a cold authenticated archive reader. It never calls a
    # data provider or writes to GitHub. Receipt clocks are observed, never CLI inputs.
    from multisport_lab.sdv_production_archive import GitHubReleaseArchive
    common.require(args.output.resolve().is_relative_to(Path("/workspace/private")),"Keep H1 edition owner-private")
    common.require(not (args.registry_freeze and args.verify_existing),"Choose registry preparation or exact edition replay")
    body=json.loads(args.source_pack_ref.read_bytes())
    archive=GitHubReleaseArchive()
    if args.verify_existing:
        payload=args.output.read_bytes()
        edition=verify_history_edition(archive,body,payload)
    else:
        edition=(prepare_daily_history(archive,body,history_freeze=args.registry_freeze)
            if args.registry_freeze else prepare_history(archive,body))
        payload=canonical(edition)
        common.require(len(payload)<=MAX_EDITION_BYTES,"H1 edition exceeds its proposed sixteen-MiB ceiling")
        with args.output.open("xb") as handle:
            handle.write(payload)
    print({key:edition[key] for key in ("status","edition_id","capture_at","freeze","h1_recent_rows","matched_events","excluded")})
    print("sha256",hashlib.sha256(payload).hexdigest())


if __name__=="__main__":
    main()
