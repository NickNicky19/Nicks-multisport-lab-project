"""Synthetic game publication checks. Source and prospective receipts are tested separately."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from multisport_lab import nba_game_publication as games
from multisport_lab import publication
from multisport_lab import sdv_production_common as common, sdv_production_inputs as inputs, sdv_production_runner as runner
from multisport_lab.integrity import IntegrityError, canonical, digest, stamp
from multisport_lab.sdv_production_archive import FileArchive
from multisport_lab.sdv_production_publication import STATE_PATH
from multisport_lab.sdv_production_store import empty_capacity
from test_nba_game_research import game as schedule_row
from test_nba_game_research_grading import box_row
from test_sdv_daily_inputs import csv_bytes, fixtures

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-12-10"
ISSUE = "2026-12-10T23:17:01.123000Z"
TIP = "2026-12-11T00:00:00.000000Z"
NOW = datetime(2026, 12, 12, tzinfo=timezone.utc)


def fixture():
    game = games._entry("401", 2027, games.utc(TIP), {"id": "3", "name": "Example Home"},
                        {"id": "4", "name": "Example Away"}, "SCHEDULED", "Synthetic test.")
    row = {"method": "G1", "version": "zero-fit-test", "protocol_id": "SYNTHETIC",
           "evidence_lane": "INDEPENDENTLY_WITNESSED_RESEARCH", "cutoff_at": "2026-12-10T23:17:00.000000Z",
           "issued_at": ISSUE, "independently_verified_at": "2026-12-10T23:18:00.000000Z",
           "id": "a" * 64, "projected_home": 95.2, "projected_away": 98.1, "winner": "4",
           "history_games": {"home": 13, "away": 12}, "win_probability": None, "blowout_probability": None}
    game["methods"] = [row]
    del game["unavailable"]["G1"]
    return {"schema_version": games.SCHEMA, "league": "NBA", "generated_at": stamp(NOW),
            "days": [{"central_date": DATE, "schedule_observed_at": "2026-12-10T23:12:00.000000Z",
                      "expected_games": 1, "entries": [game]}]}


class GamePublicationTests(unittest.TestCase):
    def test_typed_game_requires_pregame_independent_readback_and_exact_team(self):
        asset = fixture()
        self.assertIs(games.validate_asset(asset, now=NOW), asset)
        for key, value in (("independently_verified_at", TIP), ("winner", "3"),
                           ("projected_home", float("nan")), ("win_probability", 0.5), ("method", ["G1"])):
            with self.subTest(field=key):
                invalid = deepcopy(asset)
                invalid["days"][0]["entries"][0]["methods"][0][key] = value
                with self.assertRaises(IntegrityError):
                    games.validate_asset(invalid, now=NOW)

    def test_partial_inventories_and_inconclusive_finals_fail_closed(self):
        asset = fixture()
        day = asset["days"][0]
        game = day["entries"][0]
        day["expected_games"] = 13
        with self.assertRaises(IntegrityError):
            games.validate_asset(asset, now=NOW)
        day["expected_games"] = 1
        day["central_date"] = "2026-12-11"
        with self.assertRaises(IntegrityError):
            games.validate_asset(asset, now=NOW)
        day["central_date"] = DATE
        game["state"] = "FINAL"
        game["final"] = {"home": 118, "away": 118, "revision": "b" * 64, "periods": 5,
                         "observed_at": "2026-12-11T03:12:00.000000Z"}
        with self.assertRaises(IntegrityError):
            games.validate_asset(asset, now=NOW)
        game["final"]["away"] = 116
        self.assertEqual(games.validate_asset(asset, now=NOW)["days"][0]["entries"][0]["final"]["periods"], 5)
        game["state"] = "POSTPONED"
        with self.assertRaises(IntegrityError):
            games.validate_asset(asset, now=NOW)

    def test_v8_missing_channel_and_retained_asset_do_not_erase_core(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "site"
            with patch.object(games, "make_schedule_asset", return_value=fixture()):
                first = publication.build_site(ROOT, output, build_commit="a" * 40, now=NOW)
            self.assertEqual(first["schema_version"], 8)
            ref = first["game_research"]
            raw = (output / "data" / ref["path"]).read_bytes()
            self.assertEqual(raw, canonical(fixture()))
            now = NOW + timedelta(seconds=1)
            with patch.object(games, "make_schedule_asset", side_effect=IntegrityError("Sensitive source body")):
                second = publication.build_site(ROOT, output, build_commit="b" * 40, now=now)
            self.assertTrue(second["game_research"]["retained"])
            self.assertEqual(second["game_research"]["generated_at"], ref["generated_at"])
            self.assertNotIn("Sensitive source body", str(second))
            self.assertEqual((output / "data" / ref["path"]).read_bytes(), raw)
            self.assertEqual(publication.read_manifest(output / "data", now=now), second)
            self.assertIsNotNone(second["sports"][0]["path"])


class RetainedGameFinalTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.archive = FileArchive(self.root / "archive")
        self.start = games.utc(TIP)
        self.published = self.start + timedelta(hours=8)
        self.at = self.start + timedelta(hours=6)
        self.tag = "nml-nba-records-v1-202612"
        self.policy = common.make_policy("v2")
        current = patch.object(common, "now", side_effect=lambda: self.published)
        current.start()
        self.addCleanup(current.stop)
        self.events = ("401", "402", "403")
        planned = self.start - timedelta(hours=12)
        planning_attempt, _ = self.capture("PLAN", planned, self.schedule(scheduled=True))
        self.plan_source = planning_attempt["source_pack_ref"]
        _, matched = runner.recover_source_pack(self.plan_source, self.archive)
        raw_schedule, schedule_meta, schedule_original = matched["schedule"]
        raw_roster, roster_meta, roster_original = matched["roster"]
        binding = common.seal({"schema_version":inputs.BINDING_SCHEMA, "commit":"1"*40,
            "files":{"multisport_lab/baseline.py":common.LAW_SHA256["R0"],
                     "multisport_lab/development_003.py":common.LAW_SHA256["K0"]},
            "law_sha256":common.LAW_SHA256}, "binding_id")
        with patch.object(common, "now", return_value=planned+timedelta(minutes=1)):
            plan = inputs.make_plan(raw_schedule, raw_roster, schedule_meta, roster_meta, game_date="2026-12-11",
                source_originals={"schedule":schedule_original, "roster":roster_original}, producer_binding=binding,
                mode="PROSPECTIVE_RESEARCH", policy=self.policy)
        self.plan_ref = self.archive.put_json(plan, tag=self.tag)
        self.plan_id = plan["plan_id"]
        self.cycles = {event["event"]["event_id"]:event["cycle_id"] for event in plan["events"]}

    def schedule(self, *, scheduled=False, points=(110, 100)):
        return [
            schedule_row(event, TIP, status="STATUS_SCHEDULED" if scheduled else "STATUS_FINAL", pts=points,
                         periods="5.0", team_ids=("1", "2"), uid=f"s:40~l:46~e:{event}~c:{event}")
            for event in self.events
        ]

    def boxes(self, *, points=(110, 100)):
        rows = []
        for event in self.events:
            rows.append(box_row("1011", "1", "2", "home", points[0], team_score=points[0], opponent_score=points[1])
                        | {"game_id": event, "game_date_time": TIP})
            rows.append(box_row("1012", "2", "1", "away", points[1], team_score=points[1], opponent_score=points[0])
                        | {"game_id": event, "game_date_time": TIP})
        return rows

    def capture(self, phase, at, schedule, boxes=None, *, scope=None, publisher_at=None):
        """Create typed hash-valid fake native source evidence on a real FileArchive."""
        if scope is None:
            scope = [self.cycles["401"], self.cycles["402"]] if phase == "FINAL" else ["2026-12-11"]
        roster = [{**row, "team_id":team, "team_display_name":f"Team {team}"}
                  for row, team in zip(fixtures()[3], ("1","1","2","2"))]
        assets = (csv_bytes(schedule), csv_bytes(boxes if phase == "FINAL" else roster))
        verified = stamp(at - timedelta(minutes=2))
        original_event = {"repository": {"full_name": common.REPOSITORY}, "schedule": common.CRON}
        original_run = {"id":123, "run_attempt":1, "event":"schedule", "path":common.WORKFLOW, "head_sha":"1"*40,
                        "head_branch":"main", "actor":{"login":"github-actions[bot]"},
                        "triggering_actor":{"login":"github-actions[bot]"}, "repository":{"full_name":common.REPOSITORY},
                        "status":"in_progress", "conclusion":None, "run_started_at":verified}
        auth = common.seal({"schema_version": common.AUTH_SCHEMA, "protocol_id": common.PROTOCOL_ID,
            "repository":common.REPOSITORY, "workflow_path":common.WORKFLOW, "event":"schedule",
            "actor":"github-actions[bot]", "run_id":123, "run_attempt":1, "head_sha":"1"*40,
            "run_started_at":verified, "verified_at":verified, "event_original":runner._encoded(canonical(original_event)),
            "run_original":runner._encoded(canonical(original_run)),
            "executed_files":{"multisport_lab/baseline.py":common.LAW_SHA256["R0"]}}, "authorization_id")
        sources, requests = [], []
        for index, (route, raw) in enumerate(zip(runner.source_routes(2027, final=phase == "FINAL"), assets)):
            started = at - timedelta(seconds=110 - index*50)
            observed, asset_start, asset_end = [started + timedelta(seconds=value) for value in (5, 10, 20)]
            metadata_raw = canonical({"tag_name": route["release_tag"], "assets": [{"id": 500+index, "size":len(raw),
                "digest":"sha256:"+hashlib.sha256(raw).hexdigest(), "name":route["asset_name"],
                "browser_download_url":route["asset_url"], "updated_at":stamp(publisher_at or at-timedelta(hours=1))}]})
            metadata = inputs.source_metadata(raw, metadata_raw, route, retrieval_started_at=asset_start,
                retrieved_at=asset_end, metadata_retrieval_started_at=started, metadata_retrieved_at=observed)
            sources.append({"role":route["role"], "metadata":metadata,
                            "source_ref":self.archive.retain_source(raw, metadata, metadata_raw, tag=self.tag)})
            for route_key, body, first, last, limit in (
                    ("metadata_url", metadata_raw, started, observed, self.policy["maximum_metadata_bytes"]),
                    ("asset_url", raw, asset_start, asset_end, self.policy["maximum_csv_bytes"])):
                requests.append({"request_number":len(requests)+1, "route":route[route_key], "status":200,
                                 "automatic_retries":0, "automatic_redirects":False, "retrieval_started_at":stamp(first),
                                 "retrieved_at":stamp(last), "response_limit_bytes":limit, "bytes":len(body),
                                 "sha256":hashlib.sha256(body).hexdigest()})
        pack = common.seal({"schema_version":runner.SOURCE_PACK_SCHEMA, "protocol_id":common.PROTOCOL_ID,
            "sources":sources, "requests":requests, "captured_at":stamp(at),
            "attribution":runner.source_attribution(), "authorization":auth}, "source_pack_id")
        identity = {"phase":phase, "scope":scope, "started_at":verified}
        return ({"attempt_id":digest(identity), **identity, "reserved_gets":6, "used_gets":len(requests),
                 "status":"CAPTURED", "source_pack_ref":self.archive.put_json(pack, tag=self.tag)}, pack)

    def prepare(self, attempts, *, input_events=(), held_events=()):
        shard = {"plan_id":self.plan_id, "latest_commit":None, "snapshot_ref":None, "input_task_ref":None,
                 "final_source_pack_ref":None, "prepared_input_task_ref":None, "issued_input_task_ref":None,
                 "graded_source_pack_ref":None, "shard_index":0}
        shards = [{**shard, "branch":common.shard_branch(cycle, 0), "cycle_id":cycle, "event_id":event}
                  for event, cycle in self.cycles.items()]
        for row in shards:
            if row["event_id"] in input_events:
                row["input_task_ref"] = self.plan_source
        holds = [{"branch":row["branch"], "hold_ref":self.plan_source} for row in shards
                 if row["event_id"] in held_events]
        day = {"schema_version":runner.HELD_DAY_SCHEMA, "game_date":"2026-12-11", "plan_ref":self.plan_ref,
               "source_pack_ref":self.plan_source, "plan_id":self.plan_id, "shards":shards, "attempts":[],
               "pending_inputs":[], "held_tasks":holds, "status":"SYNTHETIC"}
        registry = runner.empty_registry(at=self.published)
        registry.update(policy_id=self.policy["policy_id"], days=[day], attempts=attempts,
                        archive_budget=runner.make_archive_budget([
                            {"branch":row["branch"], "snapshot_ref":None, "capacity":empty_capacity()}
                            for row in shards], at=self.published))
        registry = common.seal({key:value for key,value in registry.items() if key != "registry_id"}, "registry_id")
        path = self.root / STATE_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(canonical({"schema_version":"nba-sdv-production-prepared-publication-v1",
                                    "registry":registry,"shards":[],"archived_days":[]}))

    def game_export(self):
        validated = games.make_schedule_asset(self.root, now=self.published, archive=self.archive)
        return {row["event_id"]:row for row in validated["days"][0]["entries"]}

    def test_complete_slate_preserves_bound_held_and_missed_coverage_reasons(self):
        captured, _ = self.capture("PLAN", self.start - timedelta(hours=2), self.schedule(scheduled=True),
                                   publisher_at=self.start - timedelta(hours=30))
        self.prepare([captured], input_events=("401",), held_events=("401", "402"))
        rows = self.game_export()
        self.assertEqual(set(rows), {"401", "402", "403"})
        self.assertIn("Pregame inputs retained for 1 of 1 shards", rows["401"]["reason"])
        self.assertIn("A worker was assigned", rows["402"]["reason"])
        self.assertIn("The listed issuance window passed", rows["403"]["reason"])
        for game in rows.values():
            self.assertEqual(game["methods"], [])
            self.assertIn(games.SCHEDULE_STALE, game["reason"])
            self.assertIn(games.SCHEDULED_TIME_PASSED, game["reason"])

    def test_scoped_reconciled_final_survives_later_pregame_capture_with_missing_player_peer(self):
        boxes = [row for row in self.boxes() if not (row["game_id"] == "402" and row["home_away"] == "away")]
        final, pack = self.capture("FINAL", self.at, self.schedule(), boxes)
        pregame, _ = self.capture("INPUT", self.at + timedelta(hours=1), self.schedule(scheduled=True))
        self.prepare([final, pregame])
        rows = self.game_export()
        self.assertEqual(set(rows), {"401", "402", "403"})
        self.assertEqual(rows["401"]["state"], "FINAL")
        self.assertEqual({key:value for key,value in rows["401"]["final"].items() if key != "revision"},
                         {"home":110, "away":100, "observed_at":pack["sources"][1]["metadata"]["retrieved_at"], "periods":5})
        self.assertEqual(len(rows["401"]["final"]["revision"]), 64)
        self.assertEqual(rows["401"]["methods"], [])
        self.assertIn(games.FINAL_PENDING, rows["402"]["reason"])
        self.assertIn(games.SCHEDULED_TIME_PASSED, rows["402"]["reason"])
        self.assertIsNone(rows["402"]["final"])
        self.assertIsNone(rows["403"]["final"])
        self.assertEqual(self.game_export(), rows)

    def test_corrupt_latest_final_uses_pregame_inventory_without_substituting_old_scores(self):
        first, _ = self.capture("FINAL", self.at, self.schedule(), self.boxes())
        pregame, _ = self.capture("INPUT", self.at + timedelta(minutes=10), self.schedule(scheduled=True))
        newest, _ = self.capture("FINAL", self.at + timedelta(hours=1), self.schedule(), self.boxes())
        ref = newest["source_pack_ref"]
        candidate = self.root / "archive" / ref["tag"] / ref["name"]
        candidate.unlink()
        self.prepare([first, pregame, newest])
        rows = self.game_export()
        self.assertEqual(len(rows), 3)
        self.assertIn(games.FINAL_PENDING, rows["401"]["reason"])
        self.assertIsNone(rows["401"]["final"])
        self.assertIsNone(rows["402"]["final"])
        self.assertIsNone(rows["403"]["final"])

    def test_final_clock_and_event_identity_gaps_are_isolated(self):
        wrong = [row if row["id"] != "402" else {**row, "home_id":"3"} for row in self.schedule()]
        final, _ = self.capture("FINAL", self.at, wrong, self.boxes())
        pregame, _ = self.capture("INPUT", self.at + timedelta(hours=1), self.schedule(scheduled=True))
        self.prepare([final,pregame])
        self.assertEqual(self.game_export()["401"]["final"]["home"], 110)
        self.assertIsNone(self.game_export()["402"]["final"])
        too_old, _ = self.capture("FINAL", self.at, self.schedule(), self.boxes(), publisher_at=self.start-timedelta(minutes=1))
        self.prepare([too_old,pregame])
        self.assertIn(games.FINAL_PENDING, self.game_export()["401"]["reason"])
        self.assertIsNone(self.game_export()["401"]["final"])

    def test_read_cap_and_conflicting_equal_time_final_captures_fail_closed(self):
        first, _ = self.capture("FINAL", self.at, self.schedule(), self.boxes(), scope=[self.cycles["401"]])
        same_time, _ = self.capture("FINAL", self.at, self.schedule(points=(120, 103)), self.boxes(points=(120, 103)),
                                    scope=[self.cycles["401"], self.cycles["403"]])
        older, _ = self.capture("FINAL", self.at-timedelta(minutes=30), self.schedule(), self.boxes(),
                                scope=[self.cycles["402"]])
        pregame, _ = self.capture("INPUT", self.at + timedelta(hours=1), self.schedule(scheduled=True))
        self.prepare([first, same_time, older, pregame])
        with patch.object(games, "MAX_FINAL_PACKS", 1), patch.object(games, "_recover_capture", wraps=games._recover_capture) as reads:
            rows = self.game_export()
        self.assertEqual([call.args[0]["attempt_id"] for call in reads.call_args_list],
                         [pregame["attempt_id"], same_time["attempt_id"]])
        self.assertIn(games.FINAL_PENDING, rows["401"]["reason"])
        self.assertIn(games.FINAL_BOUND, rows["402"]["reason"])
        self.assertEqual(rows["403"]["final"]["home"], 120)

    def test_two_latest_sources_agreeing_to_changed_start_cannot_rebind_registered_plan(self):
        changed_at = stamp(self.start + timedelta(minutes=30))
        schedule = [{**row,"date":changed_at,"start_date":changed_at,"game_date_time":changed_at}
                    if row["id"] == "401" else row for row in self.schedule()]
        boxes = [{**row,"game_date_time":changed_at} if row["game_id"] == "401" else row for row in self.boxes()]
        final, _ = self.capture("FINAL", self.at, schedule, boxes)
        pregame, _ = self.capture("INPUT", self.at + timedelta(hours=1), schedule)
        self.prepare([final,pregame])
        rows = self.game_export()
        self.assertEqual(rows["401"]["scheduled_at"], changed_at)
        self.assertIsNone(rows["401"]["final"])
        self.assertIn(games.FINAL_PENDING, rows["401"]["reason"])
        self.assertEqual(rows["402"]["final"]["home"], 110)

    def test_initial_final_pack_counts_even_when_read_fails_and_inventory_falls_back(self):
        newer, _ = self.capture("FINAL", self.at, self.schedule(), self.boxes(), scope=[self.cycles["401"]])
        older, _ = self.capture("FINAL", self.at-timedelta(hours=1), self.schedule(), self.boxes(),
                                scope=[self.cycles["402"]])
        pregame, _ = self.capture("INPUT", self.at-timedelta(minutes=30), self.schedule(scheduled=True))
        self.prepare([older,pregame,newer])
        with patch.object(games, "MAX_FINAL_PACKS", 1), patch.object(games, "_recover_capture", wraps=games._recover_capture) as reads:
            rows = self.game_export()
        self.assertEqual([call.args[0]["attempt_id"] for call in reads.call_args_list], [newer["attempt_id"]])
        self.assertEqual(rows["401"]["final"]["home"], 110)
        self.assertIn(games.FINAL_BOUND, rows["402"]["reason"])
        ref = newer["source_pack_ref"]
        (self.root / "archive" / ref["tag"] / ref["name"]).unlink()
        with patch.object(games, "MAX_FINAL_PACKS", 1), patch.object(games, "_recover_capture", wraps=games._recover_capture) as reads:
            rows = self.game_export()
        self.assertEqual([call.args[0]["attempt_id"] for call in reads.call_args_list],
                         [newer["attempt_id"], pregame["attempt_id"]])
        self.assertIn(games.FINAL_PENDING, rows["401"]["reason"])
        self.assertIn(games.FINAL_BOUND, rows["402"]["reason"])
