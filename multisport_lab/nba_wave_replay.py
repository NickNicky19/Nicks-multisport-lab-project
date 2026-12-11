"""Inactive, arithmetic-only replay of the existing NBA production clocks.

This module opens no source connection, computes no forecast, and writes no
production record. Durations are declared assumptions, not measurements.
"""

from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta
import heapq
from pathlib import Path

from . import sdv_production_common as common
from . import sdv_production_inputs as inputs
from .integrity import _decode, canonical, stamp, utc
from .sdv_production_runner import archive_object_liability
from .sdv_production_store import archive_liability, empty_capacity

REPORT_SCHEMA = "nba-held-wave-capacity-replay-v1"
KNOWN_ARCHIVE_OBJECT_CEILING = 100_000


@dataclass(frozen=True)
class WaveTiming:
    """Seconds of occupied work charged to each exact simulated operation."""

    launch: int
    shared_capture: int
    shard_recovery: int
    prepare_local: int
    checkpoint: int
    prepared_laws_setup: int
    pair: int
    interwave_handoff: int
    grade_before_release: int

    def __post_init__(self):
        common.require(all(type(value) is int and 0 <= value <= 3600 for value in vars(self).values())
                       and min(self.shared_capture, self.checkpoint, self.pair) > 0,
                       "Simulated durations must be bounded whole seconds and actual tasks require positive time")


SCENARIOS = {
    "short_assumptions": WaveTiming(45, 60, 20, 15, 15, 5, 5, 30, 30),
    "long_start_queue": WaveTiming(2400, 120, 30, 25, 25, 20, 8, 45, 120),
    "slow_model_pairs": WaveTiming(120, 180, 45, 35, 30, 25, 14, 45, 90),
    "remote_checkpoint_timeout": WaveTiming(120, 180, 45, 35, 61, 15, 12, 45, 90),
    "slow_global_handoff": WaveTiming(120, 120, 30, 25, 25, 20, 8, 900, 120),
}


def _seconds(count):
    return timedelta(seconds=count)


def _rounded_seconds(start, finish):
    return (finish - start).total_seconds()


_POLICY = common.make_policy("v2")


def _verified_events(plan):
    inputs.validate_plan(plan)
    common.require(plan["policy"]["policy_id"] == _POLICY["policy_id"],
                   "Wave replay needs the exact v2 operational policy")
    common.require(bool(plan["events"]), "Wave replay needs at least one eligible frozen game")
    return sorted(plan["events"], key=lambda item: (item["cutoff_at"], item["event"]["event_id"]))


def _capture_groups(events):
    groups = defaultdict(list)
    for event in events:
        groups[(event["capture_opens_at"], event["cutoff_at"])].append(event)
    gathered = []
    for (opens, cutoff), rows in sorted(groups.items()):
        # A T150–T90 group uses one set of original schedule and roster bytes.
        # Do not borrow an observation across different start/cutoff groups.
        gathered.append((utc(opens), utc(cutoff), rows))
    return gathered


def _planned_waves(events):
    remaining = _POLICY["maximum_parallel_shards"]
    wave = []
    for cohort in _capture_groups(events):
        _, _, rows = cohort
        same_tip_shards = sum(len(row["shards"]) for row in rows)
        if wave and same_tip_shards > remaining:
            yield wave
            wave = []
            remaining = _POLICY["maximum_parallel_shards"]
        wave.append(cohort)
        remaining -= same_tip_shards
    if wave:
        yield wave


def _checkpoint_jobs(players, timing):
    checkpoint_subjects = _POLICY["checkpoint_subjects"]
    sizes = [min(checkpoint_subjects, players - offset) for offset in range(0, players, checkpoint_subjects)]
    return [size * timing.pair + timing.checkpoint for size in sizes]


def _original_elapsed(players, timing):
    # A shard reuses a single PreparedLaws.started_at for each pair. Every
    # original's latest allowed readback therefore shares that initial clock.
    return timing.prepared_laws_setup + sum(_checkpoint_jobs(players, timing))


def _raw_issue_seconds(players, timing):
    # OPEN precedes any pair. Full footprint, close proof and final status
    # consume three checkpoints after all original pairs were recovered.
    return 4 * timing.checkpoint + _original_elapsed(players, timing)


def projected_storage(plan, *, existing_reserved_objects, existing_reserved_bytes,
                      observed_archive_objects_floor, observed_archive_bytes_floor):
    """Add unopened shards without subtracting any known existing obligation."""
    events = _verified_events(plan)
    return _projected_storage(events, existing_reserved_objects, existing_reserved_bytes,
                              observed_archive_objects_floor, observed_archive_bytes_floor)


def _projected_storage(events, reserved_objects, reserved_bytes, observed_objects, observed_bytes):
    sizes = (reserved_objects, reserved_bytes, observed_objects, observed_bytes)
    common.require(all(type(value) is int and value >= 0 for value in sizes), "Invalid observed storage floor")
    count = sum(len(row["shards"]) for row in events)
    capacity = empty_capacity()
    # The per-shard planner reserves all empty roles. Future source/metadata
    # overhead is not subtracted from costs or counted as already stored here.
    other_objects = count * archive_object_liability(capacity)
    other_bytes = count * archive_liability(capacity)
    object_floor = reserved_objects + observed_objects + other_objects
    bytes_floor = reserved_bytes + observed_bytes + other_bytes
    return {"added_shards": count, "added_unopened_shard_objects": other_objects,
            "added_unopened_shard_bytes": other_bytes, "observed_archive_objects_floor": observed_objects,
            "observed_archive_bytes_floor": observed_bytes, "existing_reserved_objects": reserved_objects,
            "existing_reserved_bytes": reserved_bytes, "minimum_projected_objects": object_floor,
            "minimum_projected_bytes": bytes_floor,
            "maximum_remaining_object_headroom": KNOWN_ARCHIVE_OBJECT_CEILING - object_floor,
            "known_object_ceiling_exceeded": object_floor > KNOWN_ARCHIVE_OBJECT_CEILING,
            "known_global_byte_ceiling_exceeded": bytes_floor > _POLICY["archive_total_bytes"],
            "storage_funding_verified": False}


def observed_held_launch(plan, *, prepared_at, observed_worker_reports):
    """Time-only explanation plus actual, explicit worker-report observations.

    A job admitted by the long-wait rule does not thereby issue a forecast.
    """
    events = _verified_events(plan)
    prepared_at = utc(prepared_at)
    common.require(type(observed_worker_reports) is list and 0 < len(observed_worker_reports) <= _POLICY["held_maximum_tasks"],
                   "Expected bounded original held worker reports")
    rows = []
    seats = _POLICY["held_maximum_tasks"]
    for row in events:
        count = len(row["shards"])
        closes = utc(row["issuance_closes_at"])
        opens, cutoff = utc(row["capture_opens_at"]), utc(row["cutoff_at"])
        if cutoff <= prepared_at:
            reason = "CUTOFF_PASSED"
        elif closes - prepared_at > _seconds(_POLICY["held_runtime_maximum_seconds"]):
            reason = "OUTSIDE_HELD_HORIZON"
        elif prepared_at > opens - _seconds(_POLICY["held_minimum_prepare_seconds"]):
            reason = "CAPTURE_PREPARATION_MARGIN_MISSED"
        elif count > seats:
            reason = "COMPLETE_EVENT_HELD_CAPACITY_UNAVAILABLE"
        else:
            seats -= count
            reason = "HELD_SLOT_ALLOCATED"
        rows.append({"event_id": row["event"]["event_id"], "shards": count, "decision": reason})
    intervals = []
    for report in observed_worker_reports:
        start, end = utc(report["started_at"]), utc(report["completed_at"])
        forecasts = report["genuine_issued"]
        common.require(start >= prepared_at and start <= end and type(forecasts) is int and forecasts >= 0,
                       "Original report has incompatible clocks or missing genuine count")
        intervals.append((start, end, forecasts))
    actual_issued = sum(count for _, _, count in intervals)
    elapsed = sum(_rounded_seconds(start, end) for start, end, _ in intervals)
    return {"lane": "ORIGINAL_HOSTED_WORKER_REPORTS_AND_HELD_ADMISSION_REPLAY",
            "prepared_at": stamp(prepared_at), "covered_events": sum(row["decision"] == "HELD_SLOT_ALLOCATED" for row in rows),
            "shards_allocated": _POLICY["held_maximum_tasks"] - seats,
            "shards_observed": len(intervals), "genuine_issued_reported": actual_issued,
            "worker_elapsed_seconds": elapsed, "reports": rows}


def _merged_slots(captured_groups, event_rows, timing, planning_start, reservation_usage):
    """One serial, stage-aware capture writer. Recovery is included in bounds."""
    p = _POLICY
    capture_available = planning_start
    usage = defaultdict(int, reservation_usage)
    capture_finish = planning_start
    for opens, cutoff, events in captured_groups:
        latest_new = cutoff - timedelta(minutes=15)
        begin = max(capture_available, opens, planning_start + _seconds(timing.launch))
        hour = begin.replace(minute=0, second=0, microsecond=0)
        # Hour/day limits count reservations, even for an eventual failed capture.
        if sum(len(row["shards"]) for row in events) > p["maximum_parallel_shards"]:
            reason = "SAME_TIP_COHORT_EXCEEDS_AVAILABLE_HELD_SLOTS"
        elif begin > latest_new:
            reason = "NEW_CAPTURE_GATE_MISSED"
        elif usage[hour] + p["source_gets_per_capture"] > p["maximum_source_gets_per_hour"]:
            reason = "UTC_HOUR_SOURCE_RESERVATION_EXHAUSTED"
        elif sum(value for hour, value in usage.items() if hour.date() == begin.date()) + p["source_gets_per_capture"] > p["maximum_source_gets_per_utc_day"]:
            reason = "UTC_DAY_SOURCE_RESERVATION_EXHAUSTED"
        else:
            usage[hour] += p["source_gets_per_capture"]
            capture_available = begin + _seconds(timing.shared_capture)
            capture_finish = capture_available
            reason = None if capture_available < cutoff else "CAPTURE_ACKNOWLEDGMENT_MISSED_T90"
        for row in events:
            event_id = row["event"]["event_id"]
            event_rows[event_id].update(capture_started_at=stamp(begin) if reason in (None, "CAPTURE_ACKNOWLEDGMENT_MISSED_T90") else None,
                                        common_input_ready_at=stamp(capture_available) if reason is None else None,
                                        capture_failure_reason=reason)
    return usage, capture_finish


def _bounds(events, timing):
    """Necessary lower bounds for any allocator, granting free handoffs.

    The per-tip work bound does not predict performance across different tips.
    """
    p = _POLICY
    groups = []
    for _, cutoff, rows in _capture_groups(events):
        jobs = [_raw_issue_seconds(len(shard), timing) for row in rows for shard in row["shards"]]
        work = sum(jobs)
        simultaneous_seconds = p["maximum_parallel_shards"] * p["generation_window_seconds"]
        required_work = sum(_admission_seconds(len(shard), timing) for row in rows for shard in row["shards"])
        groups.append({"cutoff": stamp(cutoff), "events": len(rows), "shards": len(jobs),
                       "minimum_worker_seconds_until_full_footprint": work,
                       "minimum_worker_seconds_until_original_readback": required_work,
                       "maximum_registered_issue_worker_seconds": simultaneous_seconds,
                       "impossible_slot_overlap": required_work > simultaneous_seconds,
                       "impossible_single_shard_duration": any(
                           _admission_seconds(len(shard), timing) > p["generation_window_seconds"]
                           for row in rows for shard in row["shards"]),
                       "impossible_original_latency": any(
                           _original_elapsed(len(shard), timing) > p["original_latency_seconds"]
                           for row in rows for shard in row["shards"])})
    return groups


def _checkpoint_failure(players, timing):
    p = _POLICY
    if timing.checkpoint > p["remote_checkpoint_seconds"]:
        return "CHECKPOINT_OPERATION_BUDGET_EXCEEDED"
    if _original_elapsed(players, timing) > p["original_latency_seconds"]:
        return "ORIGINAL_RECOVERY_LATENCY_EXCEEDED"
    return None


def _admission_seconds(players, timing):
    # OPEN consumes one checkpoint before setup. The close and status proofs
    # are separate obligations and can hold slots after original admission.
    return timing.checkpoint + _original_elapsed(players, timing)


def _simulate_shard(slots, *, cutoff, close, input_ready, players, timing):
    # Deterministic, conservative nonbacktracking allocator. The earliest free
    # slot prepares the shard, then remains assigned through issuance/recovery.
    # The two laws may share a shard host but the registered pairs are serial.
    available, index = slots[0]
    prep_begins = max(available, input_ready)
    prep_seconds = timing.launch + timing.shard_recovery + timing.prepare_local + 3 * timing.checkpoint
    prepared = prep_begins + _seconds(prep_seconds)
    if prepared >= cutoff:
        return {"state": "MISSED", "reason": "NO_SLOT_TO_RECOVER_INTENT_BEFORE_T90"}
    issue_begins = cutoff
    recovered = issue_begins + _seconds(_admission_seconds(players, timing))
    if recovered > close:
        return {"state": "MISSED", "reason": "PREDICTED_COMPLETE_READBACK_AFTER_T75"}
    close_proof = issue_begins + _seconds(_raw_issue_seconds(players, timing))
    released = close_proof + _seconds(timing.grade_before_release)
    if _rounded_seconds(prep_begins, close_proof) > _POLICY["held_runtime_maximum_seconds"]:
        return {"state": "MISSED", "reason": "SIMULATED_WORKER_RUNTIME_EXCEEDS_HELD_LIMIT"}
    heapq.heapreplace(slots, (released, index))
    return {"state": "SIMULATED_TIMELY", "reason": None, "slot": index,
            "slot_allocated_at": stamp(prep_begins),
            "prep_started_at": stamp(prep_begins), "intent_recovered_at": stamp(prepared),
            "issuance_start": stamp(issue_begins), "all_originals_recovered_at": stamp(recovered),
            "slot_released_at": stamp(released),
            "maximum_original_recovery_seconds": _original_elapsed(players, timing)}


def replay_waves(plan, *, planning_start, timing, reserved_source_gets_by_hour=None):
    """Pure replay. Never use these simulated rows as production authority."""
    events = _verified_events(plan)
    p = _POLICY
    initial_launch = planning_start = utc(planning_start)
    common.require(isinstance(timing, WaveTiming), "Declare all hypothetical operation durations")
    reservations = {} if reserved_source_gets_by_hour is None else reserved_source_gets_by_hour
    common.require(isinstance(reservations, dict) and len(reservations) <= 48, "Unbounded source reservation assumptions")
    usage = {}
    for clock, value in reservations.items():
        hour = utc(clock)
        common.require(hour == hour.replace(minute=0, second=0, microsecond=0)
                       and type(value) is int and 0 <= value <= p["maximum_source_gets_per_hour"],
                       "Invalid preexisting source reservation clock or count")
        usage[hour] = value
    rows = {row["event"]["event_id"]: {"event_id": row["event"]["event_id"], "candidates": len(row["candidates"]),
                                       "capture_started_at": None, "common_input_ready_at": None,
                                       "capture_failure_reason": None, "shards": []} for row in events}
    for wave_number, wave in enumerate(_planned_waves(events), start=1):
        usage, capture_finish = _merged_slots(wave, rows, timing, planning_start, usage)
        slots = [(planning_start, i) for i in range(p["maximum_parallel_shards"])]
        for _, cutoff, cohort in wave:
            for event in cohort:
                report = rows[event["event"]["event_id"]]
                report["wave"], report["wave_launch_at"] = wave_number, stamp(planning_start)
                # Do not admit a subset of one event. Keep its provisional
                # decisions without spending slots or counting its forecasts.
                provisional = list(slots)
                for shard_index, members in enumerate(event["shards"]):
                    cohort_size = len(members)
                    reason = report["capture_failure_reason"] or _checkpoint_failure(cohort_size, timing)
                    result = ({"state": "MISSED", "reason": reason}
                              if reason else _simulate_shard(provisional, cutoff=cutoff,
                                  close=utc(event["issuance_closes_at"]), input_ready=utc(report["common_input_ready_at"]),
                                  players=cohort_size, timing=timing))
                    report["shards"].append({"shard_index": shard_index, "players": cohort_size, **result})
                if all(shard["state"] == "SIMULATED_TIMELY" for shard in report["shards"]):
                    report["state"] = "COMPLETE_SIMULATION"
                    slots = provisional
                else:
                    report["state"] = "INCOMPLETE_SIMULATION"
                    for shard in report["shards"]:
                        if shard["state"] == "SIMULATED_TIMELY":
                            shard["state"] = "NOT_ALLOCATED_INCOMPLETE_EVENT"
        wave_finish = max(capture_finish, max(available for available, _ in slots))
        planning_start = wave_finish + _seconds(timing.interwave_handoff)
    compiled = list(rows.values())
    return {"schema_version": REPORT_SCHEMA, "lane": "ARITHMETIC_ASSUMPTIONS_ONLY",
            "plan_id": plan["plan_id"], "planning_start": stamp(initial_launch),
            "wave_launch_policy": "SERIAL_GLOBAL_WHOLE_TIP_GROUPS",
            "parameters_seconds": dict(vars(timing)), "simulated_parallel_shards": p["maximum_parallel_shards"],
            "maximum_model_workers_per_shard": p["maximum_model_workers"],
            "games_inventory": len(events), "shards_inventory": sum(len(row["shards"]) for row in compiled),
            "candidates_inventory": sum(row["candidates"] for row in compiled),
            "wave_count": len({row["wave"] for row in compiled}),
            "games_simulated_complete": sum(row["state"] == "COMPLETE_SIMULATION" for row in compiled),
            "shards_simulated_complete": sum(shard["state"] == "SIMULATED_TIMELY" for row in compiled for shard in row["shards"]),
            "source_get_reservations": {stamp(hour): count for hour, count in sorted(usage.items())},
            "necessary_issuance_limits": _bounds(events, timing), "game_details": compiled,
            "forecast_records_created": 0, "source_requests_made": 0, "operating_activation": False}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--planning-start", required=True, help="assumed UTC start, with offset")
    parser.add_argument("--scenario", choices=sorted(SCENARIOS), default="short_assumptions")
    args = parser.parse_args()
    with args.plan.open("rb") as source:
        raw = source.read(2 * 1024 * 1024 + 1)
    common.require(len(raw) <= 2 * 1024 * 1024, "Retained plan exceeds diagnostic input limit")
    result = replay_waves(_decode(raw), planning_start=args.planning_start, timing=SCENARIOS[args.scenario])
    print(canonical(result).decode())


if __name__ == "__main__":
    main()
