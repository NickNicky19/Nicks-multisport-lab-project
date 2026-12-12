import copy
import hashlib
import json
import unittest

from multisport_lab.historical_line_import import (
    ADDITIONAL_CATEGORIES, CATEGORIES, DK_HEADER, SCHEMA_VERSION, import_prizepicks, inspect_csv,
    iter_history_csv, validate_line,
)
from multisport_lab.integrity import IntegrityError, canonical, digest

SOURCE = {"publisher": "Example mirror", "platform": "prizepicks", "product": "third-party historical mirror",
          "repository": "example/mirror", "revision": "a" * 40, "path": "data/nba.json", "url": "https://example.test/original.json"}
USE = {"private_inspection": True, "private_research": True, "public_redistribution": False,
       "scheduled_ingestion": False, "basis": "SYNTHETIC_TEST scope only", "underlying_rights": None, "review_sha256": "b" * 64}
RETRIEVED = "2026-12-10T12:00:00Z"
IMPORTED = "2026-12-10T12:01:00Z"
ROW = {"player": "Example Player", "stat": "Points", "line": 18.5, "sport": "NBA", "startTimeIso": "2026-06-04T00:40:00-04:00",
       "teamCode": "AAA", "opponentCode": "BBB", "gameId": "mirror-123", "oddsType": "standard"}
WITNESS = {"revision": "a" * 40, "exists_by": "2026-06-03T12:00:00Z", "url": "https://example.test/run/1", "body_sha256": "c" * 64}


def mirror(rows=None, **extra):
    rows = [copy.deepcopy(ROW)] if rows is None else rows
    body = {"sport": "NBA", "source": "PrizePicks API", "props": rows, "totalProps": len(rows), "scrapedAt": "2026-06-02T12:00:00Z"}
    body.update(extra)
    return canonical(body)


def parsed(raw=None, **kwargs):
    return import_prizepicks(raw or mirror(), SOURCE, retrieved_at=RETRIEVED, imported_at=IMPORTED, source_use=USE, **kwargs)


def reseal(record):
    record["line_id"] = digest({k: v for k, v in record.items() if k != "line_id"})
    return record


class HistoricalLineImportTests(unittest.TestCase):
    def test_mirror_preserves_missing_terms_and_distinct_clocks(self):
        raw = mirror(); record = parsed(raw, witness=WITNESS)["records"][0]
        self.assertEqual(record["source"]["body_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(record["source"]["row_sha256"], digest(ROW))
        self.assertEqual(record["identity"]["event_namespace"], "enkday-prizepicks-mirror")
        self.assertIsNone(record["identity"]["player_id"])
        self.assertEqual(record["threshold"], "18.5")
        self.assertEqual(record["available_directions"], [])
        self.assertEqual(record["price_status"], "PRICE_UNAVAILABLE")
        self.assertEqual(record["period"], {"code": "UNKNOWN", "overtime": "UNKNOWN", "basis": "UNKNOWN"})
        self.assertIsNone(record["clocks"]["source_observed_at"])
        self.assertNotEqual(record["clocks"]["mirror_scraped_at"], record["clocks"]["repository_existence_bound_at"])
        self.assertFalse(record["eligibility"]["strict_actual_line"])
        self.assertEqual(set(parsed()["coverage"]), set(CATEGORIES))
        self.assertEqual(validate_line(record), record)

    def test_modern_mirror_preserves_unverified_native_id_and_clock_claims(self):
        row = dict(ROW, playerId="provider-claimed-person", projectionId="provider-claimed-projection", status="pre_game", providerFetchedAt="2026-06-02T11:59:00Z")
        record = parsed(mirror([row]))["records"][0]
        self.assertEqual(record["source_claims"]["playerId"], "provider-claimed-person")
        self.assertEqual(record["source_claims"]["projectionId"], "provider-claimed-projection")
        self.assertIsNone(record["identity"]["player_id"])
        self.assertEqual(record["timing_evidence"]["kind"], "ASSERTED_SOURCE_CLOCK")
        self.assertEqual(record["clocks"]["source_observed_at"], "2026-06-02T11:59:00.000000Z")
        self.assertIn("original_provider_observation_unverified", record["eligibility"]["gaps"])
        self.assertFalse(record["eligibility"]["strict_actual_line"])

    def test_numeric_threshold_precision_loss_is_rejected_not_rounded(self):
        raw = mirror().replace(b'18.5', b'1.0000000000000000001')
        with self.assertRaisesRegex(IntegrityError, "loses decimal precision"):
            parsed(raw)
        row = dict(ROW, line="1.0000000000000000001")
        record = parsed(mirror([row]))["records"][0]
        self.assertEqual(record["threshold"], "1.0000000000000000001")

    def test_quarter_label_stays_unmapped(self):
        row = dict(ROW, stat="First Quarter Points")
        report = parsed(mirror([row]))
        self.assertEqual(report["parsed_rows"], 1)
        self.assertIsNone(report["records"][0]["category"])
        self.assertEqual(report["unmapped_rows"], 1)
        self.assertFalse(report["records"][0]["eligibility"]["statistical_threshold_comparison"])

    def test_event_version_and_central_date_conflicts_are_not_silently_fixed(self):
        report = parsed(mirror([ROW, dict(ROW, startTimeIso="2026-06-04T00:50:00-04:00")]))
        self.assertEqual(report["parsed_rows"], 0)
        self.assertEqual(len(report["quarantine"]), 2)
        row = dict(ROW, startTimeIso="2026-06-04T01:00:00Z", startDateCST="2026-06-03")
        record = parsed(mirror([row]))["records"][0]
        self.assertEqual(record["identity"]["event_start"], "2026-06-04T01:00:00.000000Z")
        self.assertEqual(parsed(mirror([dict(row, startDateCST="2026-06-04")]))["parsed_rows"], 0)
        self.assertEqual(parsed(mirror([dict(ROW, opponentCode="AAA")]))["parsed_rows"], 0)

    def test_additional_opportunity_stats_do_not_displace_core_or_claim_models(self):
        labels = ["FG Attempted", "FG Made", "3-PT Attempted", "Two Pointers Attempted", "Two Pointers Made", "Free Throws Attempted", "Free Throws Made", "Offensive Rebounds", "Defensive Rebounds", "Personal Fouls"]
        report = parsed(mirror([dict(ROW, stat=label) for label in labels]))
        self.assertEqual({r["category"] for r in report["records"]}, set(ADDITIONAL_CATEGORIES))
        self.assertEqual(set(report["coverage"]), set(CATEGORIES))
        self.assertEqual(sum(v["parsed"] for v in report["coverage"].values()), 0)
        self.assertTrue(all(v["parsed"] == 1 and v["current_R0_K0_probability_support"] is False for v in report["additional_research_coverage"].values()))

    def test_raw_count_conflict_rejects_no_truncation(self):
        with self.assertRaisesRegex(IntegrityError, "row count"):
            parsed(mirror(totalProps=2))
        with self.assertRaisesRegex(IntegrityError, "Duplicate JSON"):
            parsed(b'{"sport":"NBA","sport":"NBA","props":[],"totalProps":0}')

    def test_contradictory_rows_are_quarantined_not_filled(self):
        report = parsed(mirror([dict(ROW, sport="NFL"), dict(ROW, gameId=123), dict(ROW, line=True)]))
        self.assertEqual(report["parsed_rows"], 0)
        self.assertEqual(len(report["quarantine"]), 3)
        self.assertEqual(report["coverage"]["PTS"]["observed"], 2)
        self.assertEqual(report["coverage"]["PTS"]["parsed"], 0)
        self.assertEqual([q["row_index"] for q in report["quarantine"]], [0, 1, 2])

    def test_bad_source_and_witness_clocks_quarantine(self):
        self.assertEqual(parsed(mirror(scrapedAt="2027-01-01T00:00:00Z"))["parsed_rows"], 0)
        self.assertEqual(parsed(witness=dict(WITNESS, revision="d" * 40))["parsed_rows"], 0)
        with self.assertRaisesRegex(IntegrityError, "Non-finite"):
            parsed(b'{"sport":"NBA","props":[],"totalProps":0,"number":1e999}')

    def test_consistent_checksum_invalid_meaning_still_rejects(self):
        record = parsed()["records"][0]
        for field, value in (("prospective", True), ("native_settlement", True), ("financial", True)):
            changed = copy.deepcopy(record); changed["eligibility"][field] = value
            with self.assertRaises(IntegrityError): validate_line(reseal(changed))
        changed = copy.deepcopy(record); changed["period"]["code"] = "FULL_GAME"
        with self.assertRaises(IntegrityError): validate_line(reseal(changed))
        changed = copy.deepcopy(record); changed["clocks"]["imported_at"] = "2026-01-01T00:00:00Z"
        with self.assertRaises(IntegrityError): validate_line(reseal(changed))

    def test_invalid_nested_types_raise_integrity_errors_with_consistent_seals(self):
        original = parsed()["records"][0]
        for field, nested, value in (("period", "code", {}), ("variant", "code", []), ("timing_evidence", "kind", {})):
            record = copy.deepcopy(original); record[field][nested] = value
            with self.assertRaises(IntegrityError): validate_line(reseal(record))
        record = copy.deepcopy(original); record["available_directions"] = [{}]
        with self.assertRaises(IntegrityError): validate_line(reseal(record))

    def test_strict_statistical_threshold_without_offered_sides_stays_unselectable(self):
        # SYNTHETIC_TEST: sufficient statistical evidence is distinct from native
        # offer/action/payout evidence. No real mirror is promoted by this fixture.
        record = parsed(witness=WITNESS)["records"][0]
        record["period"] = {"code": "FULL_GAME", "overtime": "INCLUDED", "basis": "SOURCE_EXPLICIT"}
        record["source_use"]["underlying_rights"] = True
        record["clocks"]["source_observed_at"] = "2026-06-03T11:30:00.000000Z"
        record["eligibility"]["strict_actual_line"] = True
        record["eligibility"]["gaps"] = ["offered_directions_unverified", "native_action_rules_unverified"]
        self.assertEqual(validate_line(reseal(record)), record)
        self.assertEqual(record["available_directions"], [])
        self.assertEqual(record["directions_status"], "UNKNOWN")
        self.assertEqual(record["prices"], [])
        self.assertFalse(record["eligibility"]["native_settlement"])
        self.assertFalse(record["eligibility"]["financial"])
        from multisport_lab.actual_line_evaluation import score_threshold
        score = score_threshold([{"value": 10, "probability": .5}, {"value": 20, "probability": .5}],
                                record["threshold"], 20, offered_directions=record["available_directions"])
        self.assertEqual(set(score["sides"]), {"OVER", "UNDER"})
        self.assertTrue(all(side["offered_direction_evidenced"] is False for side in score["sides"].values()))
        self.assertEqual(score["selection_qualification"], "UNAVAILABLE")
        self.assertEqual(score["financial_settlement"], "UNAVAILABLE")
        for native_claim in ("native_settlement", "financial"):
            changed = copy.deepcopy(record); changed["eligibility"][native_claim] = True
            with self.assertRaises(IntegrityError): validate_line(reseal(changed))

    def test_mixed_csv_width_quarantine_and_reviewed_mapping(self):
        row15 = ["2026-10-30T11:20:23Z", "2026-10-30", "AAA", "BBB", "Example Player", "pts", "draftkings", "8.5", "-127", "100", ".5", ".5", "9", "8", ".8"]
        raw = (",".join(DK_HEADER) + "\n" + ",".join(row15) + "\n" + ",".join(row15 + [".9"]) + "\n").encode()
        initial = inspect_csv(raw, profile="DK_FD_HISTORY_V1")
        self.assertEqual(initial["width_counts"], {15: 1, 16: 1})
        self.assertEqual(initial["quarantine"], {"unmapped_csv_width": 1})
        evidence = {"header_15_revision": "1" * 40, "header_15_sha256": "2" * 64,
                    "header_16_revision": "3" * 40, "header_16_sha256": "4" * 64, "appended_field": "p_appear"}
        mapped = inspect_csv(raw, profile="DK_FD_HISTORY_V1", schema_evidence=evidence)
        self.assertEqual(mapped["mapped_rows"], 2)
        events = list(iter_history_csv(raw, SOURCE, profile="DK_FD_HISTORY_V1", retrieved_at=RETRIEVED, imported_at=IMPORTED, source_use=USE, schema_evidence=evidence))
        self.assertEqual([x["status"] for x in events], ["PARSED", "PARSED"])
        record = events[1]["record"]
        self.assertNotIn("our_mean", json.dumps(record))
        self.assertNotIn("p_appear", json.dumps(record))
        self.assertEqual(record["source"]["platform"], "draftkings")
        self.assertEqual(record["supplied_price_fields"], {"over_price": "-127", "under_price": "100"})
        self.assertEqual(record["prices"], [])  # The writer did not establish odds units.
        self.assertIsNone(record["identity"]["event_start"])

    def test_fanduel_price_mapping_verified_with_supplied_decimal_pair(self):
        fields = ["game_date", "player", "prop", "line", "source", "bookmaker", "event_id", "commence_time", "snapshot_ts", "over_price", "under_price", "dec_over", "dec_under", "logged_at", "projection_type", "is_promo", "actual", "model_side_prob", "published", "tracking_only"]
        values = ["2026-12-01", "Example Player", "PTS", "12.5", "odds_api_fanduel", "fanduel", "source-event-1", "2026-12-02T01:00:00Z", "2026-12-01T12:00:00Z", "-100", "150", "2", "2.5", "2026-12-01T12:00:30Z", "standard", "False", "99", ".99", "False", "True"]
        raw = (",".join(fields) + "\n" + ",".join(values) + "\n").encode()
        record = next(iter_history_csv(raw, SOURCE, profile="FANDUEL_TRACKING_V1", retrieved_at=RETRIEVED, imported_at=IMPORTED, source_use=USE))["record"]
        self.assertEqual([x["direction"] for x in record["prices"]], ["OVER", "UNDER"])
        self.assertEqual(record["available_directions"], ["OVER", "UNDER"])
        self.assertEqual(record["price_status"], "OBSERVED")
        self.assertNotIn("model_side_prob", json.dumps(record))
        self.assertEqual(record["source_claims"]["published"], "False")
        self.assertEqual(record["source_claims"]["tracking_only"], "True")
        self.assertIn("upstream_preselection_tracking_not_complete_board", record["eligibility"]["gaps"])
        self.assertFalse(record["eligibility"]["strict_actual_line"])
        values[12] = "3"  # inconsistent Under decimal cannot become a supported price
        broken = (",".join(fields) + "\n" + ",".join(values) + "\n").encode()
        result = next(iter_history_csv(broken, SOURCE, profile="FANDUEL_TRACKING_V1", retrieved_at=RETRIEVED, imported_at=IMPORTED, source_use=USE))["record"]
        self.assertEqual(len(result["prices"]), 1)
        self.assertEqual(result["supplied_price_fields"]["dec_under"], "3")

    def test_at_start_and_missing_clock_do_not_become_pregame(self):
        fields = ["game_date", "player", "prop", "line", "source", "bookmaker", "event_id", "commence_time", "snapshot_ts", "over_price", "under_price", "dec_over", "dec_under", "logged_at"]
        values = ["2026-12-01", "Example Player", "PTS", "12.5", "odds_api_fanduel", "fanduel", "source-event-1", "2026-12-02T01:00:00Z", "2026-12-02T01:00:00Z", "-100", "150", "2", "2.5", "2026-12-02T01:00:30Z"]
        raw = (",".join(fields) + "\n" + ",".join(values) + "\n").encode()
        event = next(iter_history_csv(raw, SOURCE, profile="FANDUEL_TRACKING_V1", retrieved_at=RETRIEVED, imported_at=IMPORTED, source_use=USE))
        self.assertEqual(event["status"], "QUARANTINED")
        self.assertIn("at/after", event["reason"])

    def test_unrecognized_csv_header_and_truncation_reject(self):
        with self.assertRaisesRegex(IntegrityError, "Duplicate CSV"):
            inspect_csv(b"player,player\na,b\n", profile="FANDUEL_TRACKING_V1")
        with self.assertRaises(IntegrityError):
            inspect_csv(b"player,line\nExample,1\n", profile="FANDUEL_TRACKING_V1")
        malformed = (",".join(DK_HEADER) + '\n"unfinished').encode()
        with self.assertRaisesRegex(IntegrityError, "Truncated or malformed"):
            inspect_csv(malformed, profile="DK_FD_HISTORY_V1")


if __name__ == "__main__": unittest.main()
