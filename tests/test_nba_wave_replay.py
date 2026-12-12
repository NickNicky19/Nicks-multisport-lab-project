"""Arithmetic scheduling bounds with invented NBA identities and source bytes."""

from copy import deepcopy
from datetime import timedelta
import unittest

from multisport_lab import nba_wave_replay as replay
from multisport_lab import sdv_production_common as common
from multisport_lab import sdv_production_inputs as inputs
from multisport_lab.integrity import IntegrityError, stamp, utc
import test_sdv_production_inputs as native_fixture


class WaveReplayTests(unittest.TestCase):
    def setUp(self):
        fixture = native_fixture.ProductionInputTests(
            "test_all_events_all_active_players_and_exact_shards_are_native_production_records")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.now = self.launch = utc("2026-10-24T20:03:13.185084Z")
        self.fixture = fixture
        self.tip = utc("2026-10-25T00:00:00.000000Z")
        self.tips = (0, 0, 0, 0, 30, 30, 60, 60, 120, 180, 180, 180, 210)
        self.sizes = (35, 36, 35, 35, 36, 34, 35, 35, 35, 35, 37, 34, 36)

    def plan(self, tips=None):
        fixture = self.fixture
        schedule, player = deepcopy(fixture.schedule[0]), deepcopy(fixture.roster[0])
        fixture.schedule = []
        fixture.roster = []
        for index, (offset, count) in enumerate(zip(tips or self.tips, self.sizes)):
            eid = str(900 + index)
            start = stamp(self.tip + timedelta(minutes=offset))
            row = schedule | {
                "id": eid, "game_id": eid, "uid": f"s:40~l:46~e:{eid}~c:{eid}",
                "date": start, "start_date": start, "game_date_time": start,
                "home_id": str(100 + 2 * index), "away_id": str(101 + 2 * index),
                "home_display_name": f"Invented Home {index}", "away_display_name": f"Invented Away {index}",
            }
            fixture.schedule.append(row)
            for athlete in range(count):
                side = "home" if athlete < count // 2 else "away"
                pid = str(1000 + index * 100 + athlete)
                fixture.roster.append(player | {"athlete_id": pid, "uid": f"s:40~l:46~a:{pid}",
                    "team_id": row[f"{side}_id"], "team_display_name": row[f"{side}_display_name"],
                    "display_name": f"Invented Player {pid}"})
        assets = fixture.assets()
        return inputs.make_plan(*assets[:4], source_originals=assets[4], game_date="2026-10-25",
                                producer_binding=fixture.binding, policy=common.make_policy("v2"))

    def test_thirteen_exact_window_shapes_with_serial_rolling_waves(self):
        plan = self.plan()
        report = replay.replay_waves(plan, planning_start=self.launch, timing=replay.SCENARIOS["short_assumptions"])
        self.assertEqual((report["games_inventory"], report["shards_inventory"], report["candidates_inventory"]),
                         (13, 39, 458))
        self.assertEqual((report["games_simulated_complete"], report["shards_simulated_complete"]), (13, 39))
        self.assertEqual(report["wave_count"], 3)
        self.assertEqual(report["forecast_records_created"], 0)
        self.assertFalse(report["operating_activation"])
        by_wave = {}
        for game, selected in zip(report["game_details"], plan["events"]):
            self.assertEqual(game["event_id"], selected["event"]["event_id"])
            capt = utc(game["capture_started_at"])
            self.assertLessEqual(utc(selected["capture_opens_at"]), capt)
            self.assertLessEqual(capt, utc(selected["cutoff_at"]) - timedelta(minutes=15))
            for shard, cohort in zip(game["shards"], selected["shards"]):
                self.assertEqual(shard["players"], len(cohort))
                self.assertLess(utc(shard["intent_recovered_at"]), utc(selected["cutoff_at"]))
                self.assertEqual(shard["issuance_start"], selected["cutoff_at"])
                self.assertLessEqual(utc(shard["all_originals_recovered_at"]), utc(selected["issuance_closes_at"]))
                by_wave.setdefault(game["wave"], [utc(game["wave_launch_at"]), []])[1].append(
                    utc(shard["slot_released_at"]))
        for old, new in zip(by_wave.values(), list(by_wave.values())[1:]):
            self.assertGreaterEqual(new[0], max(old[1]))

    def test_longer_interwave_handoff_misses_two_complete_games_without_backfill(self):
        plan = self.plan()
        report = replay.replay_waves(plan, planning_start=self.launch, timing=replay.SCENARIOS["slow_global_handoff"])
        failures = [game for game in report["game_details"] if game["state"] == "INCOMPLETE_SIMULATION"]
        self.assertEqual([row["event_id"] for row in failures], ["904", "905"])
        self.assertTrue(all(row["capture_failure_reason"] == "NEW_CAPTURE_GATE_MISSED" for row in failures))
        self.assertEqual(report["shards_simulated_complete"], 33)

    def test_shared_start_latency_and_remote_ceiling_are_independent(self):
        plan = self.plan()
        report = replay.replay_waves(plan, planning_start=self.launch, timing=replay.SCENARIOS["slow_model_pairs"])
        self.assertTrue(all(row["impossible_original_latency"] for row in report["necessary_issuance_limits"]))
        self.assertEqual(report["game_details"][0]["shards"][0]["reason"], "ORIGINAL_RECOVERY_LATENCY_EXCEEDED")
        self.assertGreater(replay._original_elapsed(16, replay.SCENARIOS["slow_model_pairs"]), 300)
        self.assertLess(max(replay._checkpoint_jobs(16, replay.SCENARIOS["slow_model_pairs"])), 300)
        remote = replay.replay_waves(plan, planning_start=self.launch, timing=replay.SCENARIOS["remote_checkpoint_timeout"])
        self.assertEqual(remote["game_details"][0]["shards"][0]["reason"], "CHECKPOINT_OPERATION_BUDGET_EXCEEDED")
        self.assertEqual(remote["games_simulated_complete"], 0)

    def test_unaffordable_same_tip_burst_preserves_original_inventory(self):
        plan = self.plan(tips=[0] * 13)
        timing = replay.WaveTiming(15, 60, 10, 15, 60, 20, 25, 15, 0)
        report = replay.replay_waves(plan, planning_start=self.launch, timing=timing)
        self.assertEqual(report["shards_inventory"], 39)
        self.assertEqual(report["shards_simulated_complete"], 0)
        self.assertEqual(report["source_get_reservations"], {})
        self.assertTrue(report["necessary_issuance_limits"][0]["impossible_slot_overlap"])
        self.assertEqual({shard["reason"] for game in report["game_details"] for shard in game["shards"]},
                         {"SAME_TIP_COHORT_EXCEEDS_AVAILABLE_HELD_SLOTS"})

    def test_reserved_source_hour_blocks_capture_without_spending_new_gets(self):
        plan = self.plan()
        hour = "2026-10-24T21:00:00.000000Z"
        report = replay.replay_waves(plan, planning_start=self.launch, timing=replay.SCENARIOS["short_assumptions"],
                                     reserved_source_gets_by_hour={hour: 24})
        self.assertTrue(all(game["capture_failure_reason"] == "UTC_HOUR_SOURCE_RESERVATION_EXHAUSTED"
                            for game in report["game_details"][:4]))
        self.assertEqual(report["source_get_reservations"][hour], 24)

    def test_report_replay_retains_held_exclusions_and_zero_genuine_issuance(self):
        plan = self.plan()
        template = {"started_at": stamp(self.launch + timedelta(seconds=15)),
                    "completed_at": stamp(self.launch + timedelta(hours=2)), "genuine_issued": 0}
        report = replay.observed_held_launch(plan, prepared_at=self.launch, observed_worker_reports=[template] * 15)
        self.assertEqual((report["covered_events"], report["shards_allocated"], report["shards_observed"]), (5, 15, 15))
        self.assertEqual(report["genuine_issued_reported"], 0)
        self.assertEqual(sum(row["decision"] == "COMPLETE_EVENT_HELD_CAPACITY_UNAVAILABLE" for row in report["reports"]), 7)
        self.assertEqual(sum(row["decision"] == "OUTSIDE_HELD_HORIZON" for row in report["reports"]), 1)

    def test_quota_floor_retains_prior_obligations_and_refuses_a_capacity_claim(self):
        floor = replay.projected_storage(self.plan(), existing_reserved_objects=68_163,
                                         existing_reserved_bytes=9_505_538_048,
                                         observed_archive_objects_floor=3_000, observed_archive_bytes_floor=44_153_242)
        self.assertEqual(floor["minimum_projected_objects"], 96_708)
        self.assertEqual(floor["maximum_remaining_object_headroom"], 3_292)
        self.assertFalse(floor["storage_funding_verified"])

    def test_tampered_membership_and_invalid_clock_fail_closed(self):
        plan = self.plan()
        plan["events"][0]["shards"][0].pop()
        with self.assertRaises(IntegrityError):
            replay.replay_waves(plan, planning_start=self.launch, timing=replay.SCENARIOS["short_assumptions"])
        with self.assertRaises(IntegrityError):
            replay.replay_waves(self.plan(), planning_start=self.launch, timing=replay.SCENARIOS["short_assumptions"],
                                reserved_source_gets_by_hour={"2026-10-24T21:30:00Z": 24})
