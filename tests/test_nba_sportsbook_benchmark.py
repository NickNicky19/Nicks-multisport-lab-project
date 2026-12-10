"""Invented prices exercise the comparison without making real market claims."""

from copy import deepcopy
import unittest

from multisport_lab import actual_line_evaluation as lines
from multisport_lab.integrity import IntegrityError, canonical, digest
from multisport_lab.nba_sportsbook_benchmark import compare
from test_actual_line_evaluation import CUTOFF, START, PMF, forecast, line, binding, reseal


OBSERVED = "2026-01-10T18:10:00.000000Z"
ADMITTED = {(book, "sportsbook"): {"sportsbook": book, "review_sha256": digest(book)}
            for book in ("book-a", "book-b")}


def scores(book, *, line_text="10.5", time=OBSERVED, value=11, over="-125", under="+105", product="sportsbook"):
    snapshot_hash = digest([book, time, line_text, product, over, under])
    terms = {"period": {"code": "FULL_GAME", "overtime": "INCLUDED", "basis": "SOURCE_EXPLICIT"},
             "variant": {"code": "STANDARD", "basis": "SOURCE_EXPLICIT"}, "threshold": line_text,
             "clocks": {"source_observed_at": time, "repository_existence_bound_at": "2026-01-10T18:15:00.000000Z"}}
    result = []
    for model, pmf in (("R0", PMF), ("K0", [{"value": 9, "probability": .25}, {"value": 11, "probability": .75}])):
        prices = [{"direction": side, "value": price, "format": "AMERICAN", "source_key": side.lower()}
                  for side, price in (("OVER", over), ("UNDER", under))]
        row = {"lane": lines.STRICT, "platform": book, "product": product, "line_id": snapshot_hash,
               "protocol_id": "test-protocol", "plan_id": "plan", "cycle_id": "cycle", "input_id": "input",
               "event_snapshot_id": "event-snapshot", "event_id": "game", "player_id": "player",
               "team_id": "team", "opponent_id": "opponent", "event_starts_at": START, "cutoff_at": CUTOFF,
               "conditioning": "APPEARED", "season_type": "2", "category": "PTS", "period": "FULL_GAME",
               "overtime": "INCLUDED", "source_revision": "a"*40, "source_body_sha256": snapshot_hash,
               "source_row_sha256": snapshot_hash, "source_use_review_sha256": digest(book),
               "timing_evidence": {"kind": "EXTERNAL_EXISTENCE_WITNESS"}, "line_terms": terms,
               "model": model, "forecast_id": "forecast-"+model, "model_version": model, "outcome_id": "outcome",
               "score": lines.score_threshold(pmf, line_text, value)}
        quote = {"price_status": "OBSERVED", "directions_status": "SOURCE_EXPLICIT", "prices": prices,
                 "source": {"platform": book, "product": product, "body_sha256": snapshot_hash},
                 "category": "PTS", **terms}
        row["market_benchmark"] = lines._market_benchmark(quote, row["score"], row)
        result.append(row)
    return result


class SportsbookBenchmarkTests(unittest.TestCase):
    def test_market_consensus_preserves_books_and_scores_original_controls_on_same_sample(self):
        rows = scores("book-a") + scores("book-b", over="+125", under="-145")
        before = canonical(rows)
        report = compare(rows, sportsbook_products=ADMITTED)
        sample, = report["samples"]
        a, b = sample["books"]
        self.assertEqual([a["sportsbook"], b["sportsbook"]], ["book-a", "book-b"])
        self.assertEqual(a["original_prices"][0]["value"], "-125")
        fair = (a["no_vig"]["OVER"] + b["no_vig"]["OVER"]) / 2
        self.assertAlmostEqual(sample["market_consensus"]["OVER"], fair)
        self.assertAlmostEqual(sample["market_consensus"]["UNDER"], 1-fair)
        self.assertAlmostEqual(sample["scores"]["MARKET_CONSENSUS"]["OVER"]["brier"], (1-fair)**2)
        self.assertEqual(sample["scores"]["R0"]["OVER"]["probability"], .5)
        self.assertEqual(sample["scores"]["K0"]["OVER"]["probability"], .75)
        self.assertEqual(report["scored_samples"], 1)
        self.assertEqual(report["groups"][0]["games"], 1)
        self.assertEqual(canonical(rows), before)

    def test_refreshed_mismatched_threshold_or_unreviewed_quote_cannot_make_consensus(self):
        for changed in (scores("book-b", time="2026-01-10T18:10:01.000000Z"),
                        scores("book-b", line_text="11.5"),
                        scores("book-b", product="pick-em")):
            report = compare(scores("book-a") + changed, sportsbook_products=ADMITTED)
            self.assertEqual(report["scored_samples"], 0)
            self.assertTrue(all(sample["market_consensus"] is None for sample in report["samples"]))

    def test_same_operator_does_not_vote_twice_and_input_must_have_both_models(self):
        products = {**ADMITTED, ("book-b", "other"): ADMITTED[("book-b", "sportsbook")]}
        rows = scores("book-a") + scores("book-b") + scores("book-b", product="other")
        report = compare(rows, sportsbook_products=products)
        self.assertEqual(report["samples"][0]["status"], "FEWER_THAN_TWO_SIMULTANEOUS_SPORTSBOOKS")
        self.assertEqual(report["exclusions"][0]["sportsbook"], "book-b")
        report = compare(scores("book-a") + scores("book-b")[:1], sportsbook_products=ADMITTED)
        self.assertEqual(report["samples"][0]["status"], "MISSING_PAIRED_MODEL")
        single, = report["individual_book_groups"]
        self.assertEqual(single["sportsbook"], "book-a")
        self.assertEqual({result["OVER"]["n"] for result in single["participant_scores"].values()}, {1})
        self.assertEqual(report["groups"], [])

    def test_ties_and_unsupported_decisive_model_are_excluded_from_all_scores(self):
        rows = scores("book-a", line_text="10", value=10) + scores("book-b", line_text="10", value=10)
        self.assertEqual(compare(rows, sportsbook_products=ADMITTED)["samples"][0]["status"], "TIE_EXCLUDED")
        rows = scores("book-a", line_text="10") + scores("book-b", line_text="10")
        for row in rows:
            if row["model"] == "R0":
                row["score"] = lines.score_threshold([{"value": 10, "probability": 1}], "10", 11)
        result = compare(rows, sportsbook_products=ADMITTED)
        self.assertEqual(result["samples"][0]["status"], "ZERO_DECISIVE_SUPPORT")
        self.assertEqual(result["groups"], [])

    def test_recalculation_rejects_modified_fair_price(self):
        rows = scores("book-a") + scores("book-b")
        rows[0]["market_benchmark"]["probabilities"]["OVER"] = .99
        with self.assertRaisesRegex(IntegrityError, "differs from original prices"):
            compare(rows, sportsbook_products=ADMITTED)

    def test_same_time_conflicting_side_prices_are_never_picked_by_line_id(self):
        a = line(strict=True)
        a["prices"] = [{"direction": "OVER", "format": "AMERICAN", "value": "-115", "source_key": "over"}]
        a["price_status"] = "OBSERVED"
        a = reseal(a)
        b = deepcopy(a)
        b["prices"][0]["value"] = "-112"
        b = reseal(b)
        result = lines.select_lines([a, b], forecast(), bindings={item["line_id"]: binding(item) for item in (a, b)})
        self.assertEqual(result["selected"], [])
        self.assertEqual({row["reasons"][0] for row in result["excluded"]}, {"CONFLICTING_LATEST_STANDARD_SNAPSHOT"})
