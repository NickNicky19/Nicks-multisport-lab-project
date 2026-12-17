from dataclasses import replace
from datetime import timedelta
import unittest
from unittest.mock import patch

from multisport_lab.integrity import IntegrityError, canonical, stamp, utc
from multisport_lab.nba_game_research import Game
from multisport_lab import sdv_production_common as common
from scripts import prepare_nba_h1_history as history
from scripts.backtest_nba_team_references import replay, replay_possessions, score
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

    def test_h1_freeze_needs_exact_independent_bytes_and_strict_pre_freeze_clock(self):
        freeze=utc("2026-12-15T00:00:00Z")
        observed=freeze-timedelta(minutes=10)
        edition={"readback_at":stamp(observed),"freeze":stamp(freeze),"edition_id":"e"*64}
        witness={"receipt_id":"private-witness","observed_at":stamp(observed),"payload":b"edition"}
        with patch.object(history,"verify_history_edition",return_value=edition), \
                patch.object(common,"now",return_value=freeze+timedelta(seconds=2)):
            def verify(value):
                return history.verify_history_freeze(None,{},b"edition",history_freeze=stamp(freeze),
                    independent_readback=lambda:value)
            self.assertEqual(verify(witness)["status"],"INPUT_REPLAY_ONLY_NO_ISSUANCE_AUTHORITY")
            for change,reason in (({"payload":b"changed"},"bytes differ"),
                                  ({"observed_at":stamp(freeze)},"missed the history freeze")):
                with self.assertRaisesRegex(IntegrityError,reason):verify({**witness,**change})

    def test_h1_daily_selection_never_falls_back_to_an_old_edition_or_failed_attempt(self):
        freeze=utc("2026-12-15T00:00:00Z")
        observed=freeze-timedelta(hours=2)
        def source(value):
            return {"tag":"nml-nba-records-v1-202612","name":"object-"+value*64+".z","sha256":value*64,"bytes":20}
        def entry(hours,status,value):
            return {"phase":"FINAL","status":status,"source_pack_ref":source(value),
                "started_at":stamp(freeze-timedelta(hours=hours))}
        rows=[entry(25,"CAPTURED","a"),entry(8,"CAPTURED","b"),entry(4,"FAILED","c"),entry(1,"CAPTURED","d")]
        with patch.object(history.runner,"validate_registry"):
            def select(choices):
                return history.select_daily_history_pack({"attempts":choices},history_freeze=stamp(freeze),observed_at=observed)
            self.assertEqual(select(rows),source("b"))
            with self.assertRaisesRegex(IntegrityError,"No acknowledged"):select(rows[:1])
            with self.assertRaisesRegex(IntegrityError,"conflicting"):select([*rows,entry(8,"CAPTURED","e")])

    def test_team_replay_accepts_one_pass_input_and_keeps_missing_possessions_separate(self):
        start=utc("2026-12-01T01:00:00Z")
        game=Game("901",start,"2027","2","1","2","H","A","STATUS_FINAL",True,120,100,0)
        rows=[]
        for side,team,opponent,score_,against in (("home","1","2","120","100"),("away","2","1","100","120")):
            rows.append(dict(game_id="901",team_home_away=side,team_id=team,opponent_team_id=opponent,
                season="2027",season_type="2",game_date_time=stamp(start),team_score=score_,opponent_team_score=against,
                field_goals_attempted="90",free_throws_attempted="20",offensive_rebounds="10",total_turnovers="11"))
        self.assertEqual(set(replay_possessions(iter(rows),{"901":game})[0]),{"901"})
        rows[0]["total_turnovers"]="None"
        self.assertEqual(replay_possessions(iter(rows),{"901":game}),({}, {"901":"MISSING_TEAM_POSSESSION_COUNT"}))
