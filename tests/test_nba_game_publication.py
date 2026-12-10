"""Synthetic game publication checks. Source and prospective receipts are tested separately."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from multisport_lab import nba_game_publication as games
from multisport_lab import publication
from multisport_lab.integrity import IntegrityError, canonical, stamp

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
