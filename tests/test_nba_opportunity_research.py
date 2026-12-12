"""Invented offline contracts only; actual-source coverage is a separate audit."""
from copy import deepcopy
import csv
import hashlib
import io
import unittest

from multisport_lab import nba_opportunity_research as research
from multisport_lab import sdv_production_inputs as inputs
from multisport_lab.integrity import IntegrityError, canonical

AT="2026-12-10T16:00:00.000000Z"


def row():
    return {"game_id":"900", "athlete_id":"10", "team_id":"1", "opponent_team_id":"2", "season":"2027",
        "game_date_time":"2026-12-01T01:30:00.000000Z", "athlete_display_name":"Invented Research Player",
        "minutes":"30", "did_not_play":"false", "field_goals_made":"8", "field_goals_attempted":"16",
        "three_point_field_goals_made":"2", "three_point_field_goals_attempted":"6", "free_throws_made":"3",
        "free_throws_attempted":"4", "offensive_rebounds":"2", "defensive_rebounds":"4", "rebounds":"6",
        "points":"21", "fouls":"3"}


def source(rows):
    output=io.StringIO(newline="");writer=csv.DictWriter(output,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    raw=output.getvalue().encode();tag="espn_nba_player_boxscores";name="player_box_2027.csv"
    url="https://github.com/sportsdataverse/sportsdataverse-data/releases/download/"+tag+"/"+name
    original=canonical({"tag_name":tag, "assets":[{"id":999, "name":name, "size":len(raw), "browser_download_url":url,
        "digest":"sha256:"+hashlib.sha256(raw).hexdigest(), "updated_at":"2026-12-10T12:00:00.000000Z"}]})
    meta=inputs.source_metadata(raw,original,{"role":"boxscore", "release_tag":tag, "asset_name":name, "asset_url":url},
        retrieval_started_at="2026-12-10T15:59:00.000000Z",retrieved_at=AT,
        metadata_retrieval_started_at="2026-12-10T15:57:00.000000Z",metadata_retrieved_at="2026-12-10T15:58:00.000000Z")
    return raw,meta,original


def normalize(rows):
    return research.normalize_player_box(*source(rows),period="FULL_GAME",overtime_treatment="UNKNOWN",imported_at=AT)


def stints(periods=4):
    lineups={"1":["1","2","3","4","5"], "2":["11","12","13","14","15"]}
    return {"schema_version":"nba-research-substitution-input-v1", "event_id":"900", "team_ids":["1","2"],
        "source_sha256":"a"*64, "game_final":True, "retrieved_at":AT, "normalized_at":AT, "upstream_observed_at":None,
        "periods":[{"number":number,"complete":True,"initial_lineups":deepcopy(lineups),"substitutions":[]}
            for number in range(1,periods+1)]}


class OpportunityObservationTests(unittest.TestCase):
    def test_observed_and_derived_stats_preserve_original_source_and_clocks(self):
        result=normalize([row()]);observation=result["observations"][0]
        self.assertEqual(set(observation["statistics"]),set(research.RESEARCH_STATS))
        self.assertEqual(observation["statistics"]["2PA"],10);self.assertEqual(observation["statistics"]["2PM"],6)
        self.assertEqual(observation["statistics"]["PF"],3)
        self.assertEqual(observation["statistic_origin"]["2PA"],"DERIVED_FROM_OBSERVED_FGA_AND_3PA")
        self.assertEqual(result["retrieved_at"],AT);self.assertIsNone(result["upstream_observed_at"])
        self.assertEqual(result["source_sha256"],hashlib.sha256(source([row()])[0]).hexdigest())
        self.assertEqual(result["finality"],"NOT_ESTABLISHED_BY_ASSET_ROWS_ALONE")
        self.assertEqual(result["forecast_probability_support"],"NOT_IMPLEMENTED_FOR_ADDITIONAL_CATEGORIES")

    def test_missing_and_dnp_do_not_become_zero_opportunities(self):
        missing=row();missing["field_goals_attempted"]="";missing["did_not_play"]=""
        result=normalize([missing]);observation=result["observations"][0]
        self.assertIsNone(observation["statistics"]["FGA"]);self.assertIsNone(observation["statistics"]["2PA"])
        self.assertEqual(observation["participation"],"UNKNOWN")
        dnp=row();dnp.update(minutes="0",did_not_play="true")
        for field in research.FIELDS.values():dnp[field]="0"
        result=normalize([dnp]);self.assertTrue(all(v is None for v in result["observations"][0]["statistics"].values()))
        self.assertEqual(result["observations"][0]["status"],"DNP_NOT_SCORED")
        dnp["field_goals_attempted"]="1";self.assertEqual(len(normalize([dnp])["quarantined"]),1)

    def test_contradictory_counts_duplicate_identities_and_future_rows_are_quarantined(self):
        changes=[{"field_goals_made":"17"},{"three_point_field_goals_attempted":"17"},
            {"offensive_rebounds":"3"},{"FG2M":"7"},{"team_id":"2"},
            {"game_date_time":"2026-12-11T01:30:00.000000Z"}]
        for change in changes:
            changed={**row(),**change}
            with self.subTest(change=change):self.assertEqual(len(normalize([changed])["quarantined"]),1)
        result=normalize([row(),row()]);self.assertEqual(result["observations"],[])
        self.assertEqual(len(result["quarantined"]),2)

    def test_raw_hash_period_and_import_clock_fail_closed(self):
        raw,meta,original=source([row()])
        for kwargs in ({"period":"FIRST_QUARTER","overtime_treatment":"UNKNOWN"},
            {"period":"FULL_GAME","overtime_treatment":"EXCLUDED"},
            {"period":"FULL_GAME","overtime_treatment":"UNKNOWN","imported_at":"2026-12-10T15:00:00.000000Z"}):
            with self.subTest(kwargs=kwargs),self.assertRaises(IntegrityError):research.normalize_player_box(raw,meta,original,**kwargs)
        with self.assertRaises(IntegrityError):research.normalize_player_box(raw+b"x",meta,original,period="FULL_GAME",overtime_treatment="UNKNOWN")


class SubstitutionContractTests(unittest.TestCase):
    def test_regulation_and_overtime_have_distinct_exact_durations(self):
        normal=research.validate_substitution_intervals(stints())
        self.assertEqual(normal["player_seconds"]["1"],2880)
        extra=research.validate_substitution_intervals(stints(5))
        self.assertEqual(extra["player_seconds"]["1"],3180);self.assertEqual(extra["overtime_periods"],1)
        self.assertEqual(extra["native_source_adapter"],"UNVERIFIED")

    def test_substitution_and_explicit_box_precision_reconcile(self):
        body=stints();body["periods"][0]["substitutions"]=[{"sequence":1,"seconds_remaining":360,
            "team_id":"1","player_out":"1","player_in":"6"}]
        complete={player:48 for player in ("1","2","3","4","5","11","12","13","14","15")}
        complete.update({"1":42,"6":6})
        result=research.validate_substitution_intervals(body,box_minutes=complete,tolerance_seconds=0)
        self.assertEqual(result["status"],"RESEARCH_INTERVALS_VALIDATED")
        self.assertTrue(result["box_minutes_reconciled"])
        for partial in ({},{"1":42}):
            partial_result=research.validate_substitution_intervals(body,box_minutes=partial,tolerance_seconds=0)
            self.assertEqual(partial_result["status"],"UNRESOLVED_BOX_MINUTES")
            self.assertFalse(partial_result["box_minutes_reconciled"])
            self.assertTrue(any(row["reason"] == "MISSING_BOXSCORE_PLAYER" for row in partial_result["unresolved_box_minutes"]))
        missing=research.validate_substitution_intervals(body,box_minutes={"99":0,"100":None},tolerance_seconds=0)
        self.assertEqual(missing["status"],"UNRESOLVED_BOX_MINUTES")
        self.assertFalse(missing["box_minutes_reconciled"])
        mismatch=research.validate_substitution_intervals(body,box_minutes={**complete,"1":43},tolerance_seconds=0)
        self.assertEqual(mismatch["status"],"MINUTES_MISMATCH")
        with self.assertRaises(IntegrityError):research.validate_substitution_intervals(body,box_minutes={"1":42})

    def test_missing_lineups_nonfinal_and_ambiguous_substitutions_remain_unresolved(self):
        body=stints();body["periods"][2]["initial_lineups"]=None
        result=research.validate_substitution_intervals(body);self.assertEqual(result["reason"],"MISSING_INITIAL_LINEUPS")
        self.assertIsNone(result["player_seconds"]);self.assertEqual(result["intervals"],[])
        body=stints();body["game_final"]=False
        self.assertEqual(research.validate_substitution_intervals(body)["reason"],"NONFINAL_OR_UNVERIFIED_GAME")
        body=stints();body["periods"][0]["substitutions"]=[{"sequence":n,"seconds_remaining":360,
            "team_id":"1","player_out":"1","player_in":str(6+n)} for n in (1,2)]
        self.assertEqual(research.validate_substitution_intervals(body)["reason"],"AMBIGUOUS_SIMULTANEOUS_SUBSTITUTIONS")

    def test_wrong_period_clock_order_identity_and_source_clock_reject(self):
        cases=[]
        body=stints();body["periods"][0]["number"]=True;cases.append(body)
        body=stints();body["periods"][0]["substitutions"]=[{"sequence":1,"seconds_remaining":721,
            "team_id":"1","player_out":"1","player_in":"6"}];cases.append(body)
        body=stints();body["periods"][1]["initial_lineups"]["2"][0]="1";cases.append(body)
        body=stints();body["normalized_at"]="2026-12-10T15:00:00Z";cases.append(body)
        body=stints();body["upstream_observed_at"]="2026-12-10T16:00:01Z";cases.append(body)
        for body in cases:
            with self.subTest(body=body),self.assertRaises(IntegrityError):research.validate_substitution_intervals(body)
        body=stints();body.pop("retrieved_at")
        self.assertEqual(research.validate_substitution_intervals(body)["reason"],"MISSING_SOURCE_CLOCKS")


if __name__ == "__main__":unittest.main()
