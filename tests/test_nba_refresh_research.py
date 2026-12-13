from dataclasses import replace
from datetime import timedelta
import unittest
from unittest.mock import patch

from multisport_lab.integrity import IntegrityError, canonical, stamp, utc
from multisport_lab.nba_game_research import Game
from multisport_lab import sdv_production_common as common
from scripts import prepare_nba_h1_history as history
from scripts.backtest_nba_team_references import replay, score
from scripts.prepare_nba_h1_history import chronological_rows


class RefreshResearchTests(unittest.TestCase):
    def test_h1_rejects_a_later_edition_before_using_any_outcomes(self):
        freeze = utc("2026-12-21T00:00:00Z")
        future = freeze + timedelta(microseconds=1)
        with self.assertRaisesRegex(IntegrityError,"observed after"):
            chronological_rows([], [], season=2027, observed_at=future, freeze=freeze)

    def test_h1_cold_replay_rejects_resealed_changes_and_preserves_original_bytes(self):
        observed = utc("2026-12-13T14:00:00Z")
        pack = {"captured_at": stamp(observed-timedelta(hours=1)), "attribution": []}
        metadata = {"asset_name": "2027.csv"}
        sources = {"schedule": (b"schedule", metadata), "boxscore": (b"box", metadata)}
        ref = {"test": "original"}
        with patch.object(history.runner, "recover_source_pack", return_value=(pack,sources)), \
                patch.object(history.forecasts, "_rows", return_value=[]), \
                patch.object(history, "retained_history", return_value=(None, [],
                    {"normalized_panel_sha256": history.H0_SHA})), \
                patch.object(common, "now", return_value=observed):
            body = common.seal({"source_pack_ref": ref, "readback_at": stamp(observed)}, "edition_id")
            with self.assertRaisesRegex(IntegrityError,"H0 original differs"):
                history.verify_history_edition(None, ref, canonical(body))
        with patch.object(history.runner, "recover_source_pack", return_value=(pack,sources)), \
                patch.object(history, "_edition", return_value=body) as reproduce, \
                patch.object(common, "now", return_value=observed+timedelta(days=1)):
            self.assertEqual(history.verify_history_edition(None,ref,canonical(body)),body)
            self.assertEqual(reproduce.call_args.args[-1],observed)
            changed=common.seal({"source_pack_ref": ref, "readback_at": stamp(observed),
                "h1_recent_rows": 99}, "edition_id")
            with self.assertRaisesRegex(IntegrityError,"replayed original bytes"):
                history.verify_history_edition(None,ref,canonical(changed))

    def test_team_replay_excludes_current_and_latest_not_yet_available_scores(self):
        start = utc("2026-12-01T01:00:00Z")
        earlier = Game("901",start,"2027","2","1","2","H","A","STATUS_FINAL",True,120,100,0)
        too_recent = replace(earlier,event_id="902",starts_at=start+timedelta(days=1,hours=2),home_score=140)
        target = replace(earlier,event_id="903",starts_at=start+timedelta(days=2),home_score=130,away_score=105)
        finals = {row.event_id:row for row in (earlier,too_recent,target)}
        results = replay(finals,{})
        expected = results[-1]["methods"]["G0"]
        self.assertEqual((expected["home_points"],expected["away_points"]),(120,100))
        self.assertEqual(results[-1]["methods"]["G1"]["status"],"UNAVAILABLE")
        self.assertEqual(results[-1]["methods"]["G2"]["status"],"UNAVAILABLE")
        self.assertEqual(score([results[-1]],"G0")["numerical"]["margin"]["bias"],-5)
