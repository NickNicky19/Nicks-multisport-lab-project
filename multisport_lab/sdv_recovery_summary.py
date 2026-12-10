"""A dated, bounded statistical checkpoint from recovered native originals.

This is not a collector, issuance path, season-wide total, or market-line test.
Construction consumes complete validated record projections, never supplied
performance metrics. The compact public checkpoint retains the exact immutable
source heads and projection digests needed for independent private replay.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal
import hashlib
import math
from pathlib import Path
import re

from . import sdv_production_common as common
from .baseline import MARKETS
from .integrity import IntegrityError, canonical, digest, load_json, stamp, utc, _bounded_bytes, _decode

SCHEMA = "nba-sdv-recovered-performance-v1"
MAX_BYTES = 128 * 1024
LANE = "SDV_PRODUCTION_PROSPECTIVE"
SCOPE = "DATED_RECOVERY_CHECKPOINT_NOT_LIFETIME"
STATUS = "STATIC_RECOVERY_CHECKPOINT"
CHECKPOINT_PATH = Path("evidence/research/sdv-recovered-performance-20261210.json")
BRANCH = re.compile(r"records/sdv-prod-[0-9]{8}-[1-9][0-9]*-[a-f0-9]{12}-s[0-3]")
IDENTITY_FIELDS = ("protocol_id", "policy_id", "league", "id_namespace", "season_ending_year", "season_type", "evidence_lane",
    "model_key", "model_version", "producer_version", "producer_commit", "producer_binding_id",
    "history_panel_sha256", "history_panel_cutoff", "conditioning", "period", "extra_time_policy")
GROUP_COUNTS = {"originals", "eligible", "scored", "dnp", "pending", "excluded"}
METRIC_FIELDS = {"code", "n", "mae", "bias", "mean_crps", "mean_log_loss", "log_loss_status",
                 "zero_support_count", "mean_brier", "interval80_coverage"}
FIELDS = {"schema_version", "protocol_id", "evidence_lane", "scope", "as_of", "generated_at",
    "source_registry", "source_shards", "originals_digest", "coverage", "counts", "groups",
    "qualification", "financial_settlement", "market_line_evaluation", "summary_id"}


def _integer(value, maximum=1000000):
    common.require(type(value) is int and 0 <= value <= maximum, "Invalid recovered-performance count")


def _number(value, *, signed=False):
    common.require(type(value) is str and len(value) <= 256
        and value != "-0" and re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]*[1-9])?", value),
        "Invalid recovered-performance canonical decimal text")
    number = float(value)
    common.require(math.isfinite(number) and (signed or number >= 0),
                   "Invalid recovered-performance finite metric")
    return number


def _wire_metric(value):
    """Decimal text preserves the same sealed JSON bytes across Python/JS."""
    if value is None: return None
    common.require(math.isfinite(value), "Cannot publish a nonfinite recovered metric")
    if value == 0: return "0"
    text = format(Decimal(str(value)), "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def validate_summary(body, *, now):
    """Validate the compact contract; source replay remains separately required."""
    from .sdv_production_publication import COUNT_FIELDS
    common.exact(body, FIELDS, "recovered performance")
    common.require(body["schema_version"] == SCHEMA and body["protocol_id"] == common.PROTOCOL_ID
        and body["evidence_lane"] == LANE and body["scope"] == SCOPE
        and body["qualification"] == "UNAVAILABLE" and body["financial_settlement"] == "NOT_EVALUATED"
        and body["market_line_evaluation"] == "NOT_EVALUATED", "Wrong recovered-performance scope")
    as_of, generated = common.clock(body["as_of"]), common.clock(body["generated_at"])
    common.require(as_of <= generated <= utc(now), "Recovered-performance clocks follow publication")
    common.exact(body["source_registry"], {"commit", "registry_id"}, "summary registry")
    common.sha(body["source_registry"]["commit"], 40); common.sha(body["source_registry"]["registry_id"])
    common.sha(body["originals_digest"])
    sources = body["source_shards"]
    common.require(type(sources) is list and 1 <= len(sources) <= 1024, "Unbounded recovered shard inventory")
    branches = []
    for source in sources:
        common.exact(source, {"branch", "commit", "snapshot_ref", "snapshot_sha256", "projection_sha256", "recovered_at"},
                     "summary source shard")
        common.require(type(source["branch"]) is str and BRANCH.fullmatch(source["branch"]), "Invalid summary shard branch")
        common.sha(source["commit"], 40); common.sha(source["snapshot_sha256"]); common.sha(source["projection_sha256"])
        common.archive_ref(source["snapshot_ref"])
        common.require(common.clock(source["recovered_at"]) <= as_of, "Summary precedes its actual source readback")
        branches.append(source["branch"])
    common.require(branches == sorted(set(branches)), "Duplicate or unordered recovered source heads")
    coverage = body["coverage"]
    common.exact(coverage, {"status", "requested_shards", "recovered_shards", "unrecovered_shards",
                            "from_game_date", "to_game_date"}, "summary coverage")
    _integer(coverage["requested_shards"], 1024); _integer(coverage["recovered_shards"], 1024)
    missing = coverage["unrecovered_shards"]
    common.require(type(missing) is list and all(type(x) is str and BRANCH.fullmatch(x) for x in missing)
        and missing == sorted(set(missing)) and not set(missing).intersection(branches)
        and coverage["recovered_shards"] == len(sources)
        and coverage["requested_shards"] == len(sources)+len(missing)
        and coverage["status"] == ("PARTIAL_RECOVERY" if missing else "COMPLETE_RETAINED_INVENTORY"),
        "Recovered-performance coverage contradicts source inventory")
    counts = body["counts"]; common.exact(counts, COUNT_FIELDS, "recovery counts")
    for value in counts.values(): _integer(value)
    common.require(counts["development_forecasts"] == 0 and counts["eligible_forecasts"] == counts["genuine_forecasts"]
        and counts["scored_grades"]+counts["dnp_grades"]+counts["pending_grades"] == counts["eligible_forecasts"]
        and counts["eligible_forecasts"] <= counts["forecasts"]
        and counts["scored_grades"]+counts["dnp_grades"] <= counts["active_grades"] <= counts["grades"]
        and counts["active_grades"] <= counts["eligible_forecasts"]
        and counts["players"] <= counts["eligible_forecasts"] and counts["events"] <= counts["eligible_forecasts"],
        "Recovered-performance disposition counts conflict")
    groups = body["groups"]
    common.require(type(groups) is list and len(groups) <= 256, "Unbounded recovered-performance groups")
    keys, dates, totals = [], [], defaultdict(int)
    for group in groups:
        common.exact(group, {*IDENTITY_FIELDS, "game_date", "counts", "players", "events", "cycle_ids", "categories"},
                     "recovered model group")
        day = group["game_date"]
        common.require(type(day) is str and re.fullmatch(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}", day)
            and utc(day+"T00:00:00Z").date().isoformat() == day, "Invalid recovered game date")
        common.require(group["protocol_id"] == common.PROTOCOL_ID and group["evidence_lane"] == LANE
            and group["league"] == "NBA" and group["id_namespace"] == "espn"
            and type(group["season_ending_year"]) is int and 2000 <= group["season_ending_year"] <= 2099
            and group["season_type"] in {"1", "2", "3"}
            and group["model_key"] in common.MODEL_VERSIONS
            and group["model_version"] == common.MODEL_VERSIONS[group["model_key"]]
            and group["conditioning"] == "CONDITIONAL_ON_APPEARANCE" and group["period"] == "full_game"
            and group["extra_time_policy"] == "includes_overtime", "Recovered group changed scientific identity")
        for key in ("policy_id", "producer_binding_id", "history_panel_sha256"): common.sha(group[key])
        policy = common.policy_for_id(group["policy_id"]); common.sha(group["producer_commit"], 40)
        from .sdv_production_forecasts import PRODUCERS
        common.require(group["producer_version"] == PRODUCERS[group["model_key"]]
            and group["history_panel_sha256"] == common.HISTORY_SHA256, "Recovered producer or historical panel changed")
        common.require(utc(day+"T00:00:00Z") >= common.clock(policy["enabled_after"]),
                       "Recovered group precedes its registered operating policy")
        common.require(common.clock(group["history_panel_cutoff"]) <= min(as_of, utc(day+"T00:00:00Z")),
                       "Recovered historical panel cutoff follows its forecast day")
        gc = group["counts"]; common.exact(gc, GROUP_COUNTS, "recovered group counts")
        for value in gc.values(): _integer(value)
        common.require(gc["originals"] > 0 and gc["originals"] == gc["eligible"]+gc["excluded"]
            and gc["eligible"] == gc["scored"]+gc["dnp"]+gc["pending"], "Recovered group dispositions conflict")
        common.require(not (gc["scored"] or gc["dnp"]) or day <= as_of.date().isoformat(),
                       "Upcoming recovered records cannot have completed statistical results")
        for key in ("players", "events"):
            _integer(group[key]); common.require((1 <= group[key] <= gc["eligible"]) if gc["eligible"] else group[key] == 0,
                                                "Recovered group population contradicts admission")
        cycles = group["cycle_ids"]
        common.require(type(cycles) is list and cycles == sorted(set(cycles)) and 1 <= len(cycles) <= 128
            and all(type(x) is str and re.fullmatch(r"prod-"+day.replace("-", "")+r"-[1-9][0-9]*-[a-f0-9]{12}", x) for x in cycles),
            "Invalid recovered cycle inventory")
        common.require(all(any(branch.startswith("records/sdv-"+cycle+"-s") for branch in branches) for cycle in cycles),
                       "Recovered model group has no matching source cycle")
        common.require(group["events"] <= len(cycles), "Recovered group events exceed its exact cycles")
        categories = group["categories"]
        common.require(type(categories) is list and all(type(x) is dict for x in categories)
            and [x.get("code") for x in categories] == list(MARKETS),
                       "Recovered group must preserve all 14 categories")
        for metric in categories:
            common.exact(metric, METRIC_FIELDS, "recovered category metric")
            common.require(metric["n"] == gc["scored"] and type(metric["n"]) is int, "Recovered category sample differs")
            _integer(metric["zero_support_count"])
            numeric = ("mae", "bias", "mean_crps", "mean_log_loss", "mean_brier", "interval80_coverage")
            if metric["n"] == 0:
                common.require(all(metric[k] is None for k in numeric) and metric["log_loss_status"] == "UNSCORED"
                    and metric["zero_support_count"] == 0, "Unscored recovery has invented metrics")
                continue
            numbers = {key: _number(metric[key]) for key in ("mae", "mean_crps", "interval80_coverage")}
            bias = _number(metric["bias"], signed=True)
            common.require(abs(bias) <= numbers["mae"]+1e-10 and 0 <= numbers["interval80_coverage"] <= 1
                and metric["zero_support_count"] <= metric["n"], "Recovered metric bounds conflict")
            if metric["zero_support_count"]:
                common.require(metric["log_loss_status"] == "ZERO_SUPPORT" and metric["mean_log_loss"] is None,
                               "Zero-support infinite loss was hidden")
            else:
                common.require(metric["log_loss_status"] == "FINITE", "Invalid recovered log-loss status")
                _number(metric["mean_log_loss"])
            if metric["code"] in {"DD", "TD"}:
                brier = _number(metric["mean_brier"])
                common.require(brier <= 1 and numbers["mae"] <= 1 and abs(brier-numbers["mean_crps"]) <= 1e-10,
                               "Recovered binary Brier differs from its distribution score")
            else: common.require(metric["mean_brier"] is None, "Count score has invented binary Brier")
        identity = {key: group[key] for key in ("game_date", *IDENTITY_FIELDS)}
        keys.append(canonical(identity)); dates.append(day)
        for key, value in gc.items(): totals[key] += value
    common.require(keys == sorted(set(keys)), "Duplicate or unordered recovered model groups")
    common.require(totals["originals"] == counts["forecasts"] and totals["eligible"] == counts["eligible_forecasts"]
        and totals["scored"] == counts["scored_grades"] and totals["dnp"] == counts["dnp_grades"]
        and totals["pending"] == counts["pending_grades"], "Recovered groups do not reconcile aggregate dispositions")
    common.require(coverage["from_game_date"] == min(dates, default=None)
        and coverage["to_game_date"] == max(dates, default=None), "Recovered coverage dates differ from original groups")
    for key in ("players", "events"):
        common.require(max((group[key] for group in groups), default=0) <= counts[key]
            <= sum(group[key] for group in groups), "Recovered distinct population counts conflict")
    common.check_seal(body, "summary_id")
    common.require(len(canonical(body)) <= MAX_BYTES, "Recovered performance exceeds 128-KiB bound; no truncation")
    return body


def make_summary(shards, *, registry_commit, registry, expected_shards, as_of, generated_at=None):
    """Recompute aggregate scores from strict original projections and pins."""
    from . import sdv_production_publication as public
    from .sdv_production_runner import validate_registry
    validate_registry(registry); common.sha(registry_commit, 40)
    common.require(type(shards) is list and 1 <= len(shards) <= 1024 and type(expected_shards) is list
        and 1 <= len(expected_shards) <= 1024 and all(type(x) is str and BRANCH.fullmatch(x) for x in expected_shards)
        and expected_shards == sorted(set(expected_shards)), "Recovery requires its complete requested inventory")
    sources, unique, projection_bytes = [], {}, 0
    for shard in shards:
        common.exact(shard, {"source", "records"}, "summary recovered shard")
        source, rows = deepcopy(shard["source"]), shard["records"]
        common.exact(source, {"branch", "commit", "snapshot_ref", "snapshot_sha256", "projection_sha256", "recovered_at"},
                     "summary recovered source")
        raw = canonical(rows); projection_bytes += len(raw)
        common.require(projection_bytes <= public.MAX_TOTAL_BYTES, "Recovery projection inputs exceed the existing 512-MiB budget")
        common.require(type(rows) is list and hashlib.sha256(raw).hexdigest() == source["projection_sha256"],
                       "Recovered projection differs from strict readback fingerprint")
        common.require(source["branch"] in expected_shards, "Recovery introduces an unrequested branch")
        sources.append(source)
        for row in rows:
            body = public.original_record(row)
            common.require(body.get("mode") != "DEVELOPMENT_ONLY", "Development records cannot become recovered native performance")
            if body["schema_version"] == common.FORECAST_SCHEMA:
                common.require(body["evidence_lane"] == LANE
                    and source["branch"].startswith("records/sdv-"+body["cycle_id"]+"-s"),
                    "Recovered forecast crossed its native source cycle")
            unique[digest(row)] = row
    records = [unique[key] for key in sorted(unique)]
    public.validate_records(records, generated_at=stamp(as_of), allow_development=False)
    forecasts = {}
    inputs = {}
    for row in records:
        body = public.original_record(row)
        if body["schema_version"] == common.FORECAST_SCHEMA: forecasts[body["forecast_id"]] = (row, body)
        elif body["schema_version"] == common.INPUT_SCHEMA: inputs[body["input_id"]] = body
    gaps = public.unresolved_grading(records)
    grades = {body["forecast_id"]: body for body in public.active_grades(records) if body["forecast_id"] not in gaps}
    groups = {}
    for row, forecast in forecasts.values():
        inp = inputs[forecast["input_id"]]
        identity = {"game_date": forecast["event_starts_at"][:10], "protocol_id": forecast["protocol_id"],
            "policy_id": inp["policy"]["policy_id"], "league": inp["event"]["league"], "id_namespace": inp["event"]["id_namespace"],
            "season_ending_year": inp["event"]["season_ending_year"], "season_type": inp["event"]["season_type"],
            "evidence_lane": forecast["evidence_lane"], "model_key": forecast["model_key"], "model_version": forecast["model_version"],
            "producer_version": forecast["producer_version"], "producer_commit": forecast["producer_binding"]["commit"],
            "producer_binding_id": forecast["producer_binding"]["binding_id"], "history_panel_sha256": forecast["history_panel_sha256"],
            "history_panel_cutoff": forecast["history_panel_cutoff"], "conditioning": forecast["conditioning"],
            "period": forecast["period"], "extra_time_policy": forecast["extra_time_policy"]}
        key = canonical(identity)
        group = groups.setdefault(key, {**identity, "counts": {key: 0 for key in GROUP_COUNTS},
            "players": set(), "events": set(), "cycle_ids": set(), "samples": {code: [] for code in MARKETS}})
        group["counts"]["originals"] += 1; group["cycle_ids"].add(forecast["cycle_id"])
        if not row["admission"]["eligible"]:
            group["counts"]["excluded"] += 1
            continue
        group["counts"]["eligible"] += 1; group["players"].add(forecast["player_id"]); group["events"].add(forecast["event_id"])
        grade = grades.get(forecast["forecast_id"])
        status = grade["status"] if grade is not None else "PENDING"
        group["counts"]["scored" if status == "SCORED" else "dnp" if status == "DNP_NOT_SCORED" else "pending"] += 1
        if status != "SCORED": continue
        marginals = {category["code"]: category for category in forecast["categories"]}
        for metric in grade["categories"]:
            marginal = marginals[metric["code"]]
            group["samples"][metric["code"]].append({"error": float(marginal["mean"])-metric["observed"],
                "crps": float(metric["crps"]), "loss": None if metric["log_loss_status"] == "ZERO_SUPPORT" else float(metric["log_loss"]),
                "brier": None if metric["brier"] is None else float(metric["brier"]),
                "covered": int(marginal["interval80"][0] <= metric["observed"] <= marginal["interval80"][1])})
    result_groups = []
    for key in sorted(groups):
        group = groups[key]; samples = group.pop("samples"); metrics = []
        for code in MARKETS:
            rows = samples[code]; n = len(rows); zeros = sum(row["loss"] is None for row in rows)
            average = lambda values: math.fsum(values)/n if n else None
            metric = {"code": code, "n": n, "mae": average(abs(row["error"]) for row in rows),
                "bias": average(row["error"] for row in rows), "mean_crps": average(row["crps"] for row in rows),
                "mean_log_loss": None if zeros else average(row["loss"] for row in rows),
                "log_loss_status": "UNSCORED" if not n else "ZERO_SUPPORT" if zeros else "FINITE",
                "zero_support_count": zeros, "mean_brier": average(row["brier"] for row in rows) if code in {"DD", "TD"} else None,
                "interval80_coverage": average(row["covered"] for row in rows)}
            for field in ("mae", "bias", "mean_crps", "mean_log_loss", "mean_brier", "interval80_coverage"):
                metric[field] = _wire_metric(metric[field])
            metrics.append(metric)
        group.update(players=len(group["players"]), events=len(group["events"]), cycle_ids=sorted(group["cycle_ids"]), categories=metrics)
        result_groups.append(group)
    sources.sort(key=lambda source: source["branch"])
    missing = sorted(set(expected_shards)-{source["branch"] for source in sources})
    dates = [group["game_date"] for group in result_groups]
    fingerprints = [{"reference": row["reference"], "original_id": row["original_id"], "admission": row["admission"],
                     "record_sha256": hashlib.sha256(row["record_json"].encode()).hexdigest()} for row in records]
    generated = common.now() if generated_at is None else utc(generated_at)
    body = common.seal({"schema_version": SCHEMA, "protocol_id": common.PROTOCOL_ID, "evidence_lane": LANE, "scope": SCOPE,
        "as_of": stamp(as_of), "generated_at": stamp(generated),
        "source_registry": {"commit": registry_commit, "registry_id": registry["registry_id"]}, "source_shards": sources,
        "originals_digest": digest(fingerprints), "coverage": {"status": "PARTIAL_RECOVERY" if missing else "COMPLETE_RETAINED_INVENTORY",
            "requested_shards": len(expected_shards), "recovered_shards": len(sources), "unrecovered_shards": missing,
            "from_game_date": min(dates, default=None), "to_game_date": max(dates, default=None)},
        "counts": public.counts(records), "groups": result_groups, "qualification": "UNAVAILABLE",
        "financial_settlement": "NOT_EVALUATED", "market_line_evaluation": "NOT_EVALUATED"}, "summary_id")
    return validate_summary(body, now=generated)


def descriptor(body):
    validate_summary(body, now=body["generated_at"])
    raw = canonical(body); sha = hashlib.sha256(raw).hexdigest()
    return {"path": "sdv-recovered-performance."+sha+".json", "sha256": sha, "bytes": len(raw),
            "as_of": body["as_of"], "status": STATUS}


def validate_descriptor(body, *, now):
    common.exact(body, {"path", "sha256", "bytes", "as_of", "status"}, "recovery summary descriptor")
    common.sha(body["sha256"])
    common.require(body["path"] == "sdv-recovered-performance."+body["sha256"]+".json"
        and type(body["bytes"]) is int and 0 < body["bytes"] <= MAX_BYTES and body["status"] == STATUS
        and common.clock(body["as_of"]) <= utc(now), "Invalid recovery summary path, bound or clock")
    return body


def source_from_recovery_proof(item, proof):
    """Keep the witnessed instant while canonicalizing its UTC spelling."""
    common.require(proof.get("status") == "STRICT_TYPED_AND_REGISTERED_SOURCE_RECOVERY_PASS"
        and proof.get("branch") == item["branch"] and proof.get("head") == item["head"],
        "Strict recovery proof changed its status or exact requested source head")
    return {"branch": item["branch"], "commit": item["head"], "snapshot_ref": item["snapshot_ref"],
        "snapshot_sha256": item["pointer"]["snapshot_id"], "projection_sha256": proof["projection_sha256"],
        "recovered_at": stamp(utc(proof["completed_at"]))}


def main(argv=None):
    """Offline-only generation from the private completed strict-recovery files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recovery-root", required=True); parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    root = Path(args.recovery_root)
    inventory = load_json(root/"pointer-inventory.json", max_bytes=2*1024*1024)
    registry = load_json(root/"registry-original.json", max_bytes=2*1024*1024)
    proofs = {}
    for line in _bounded_bytes(root/"strict-recovery-results.ndjson", 4*1024*1024).decode().splitlines():
        proof = _decode(line.encode())
        if proof.get("status") == "STRICT_TYPED_AND_REGISTERED_SOURCE_RECOVERY_PASS": proofs[proof["branch"]] = proof
    shards = []
    for item in inventory["items"]:
        proof = proofs.get(item["branch"])
        if proof is None: continue
        source = source_from_recovery_proof(item, proof)
        path = root/"ledgers"/item["branch"].rsplit("/", 1)[-1]/"private-public-projection.json"
        raw = _bounded_bytes(path, 2*common.make_policy()["runtime_ledger_bytes"]); rows = _decode(raw)
        common.require(raw == canonical(rows) and hashlib.sha256(raw).hexdigest() == proof["projection_sha256"],
                       "Private projection changed after strict readback")
        shards.append({"source": source, "records": rows})
    now = common.now()
    summary = make_summary(shards, registry_commit=inventory["registry_commit"], registry=registry,
        expected_shards=sorted(item["branch"] for item in inventory["items"]), as_of=now)
    from .publication import _write_atomic
    _write_atomic(Path(args.output), canonical(summary))
    print(canonical({"status": "DATED_NATIVE_RECOVERY_CHECKPOINT_WRITTEN", "descriptor": descriptor(summary),
        "coverage": summary["coverage"], "counts": summary["counts"]}).decode())


if __name__ == "__main__": main()
