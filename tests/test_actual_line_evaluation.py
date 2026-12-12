"""Invented threshold/evidence tests; no real forecasts or markets are scored."""
from copy import deepcopy
from datetime import timedelta
from decimal import Decimal
import math
from pathlib import Path
import tempfile
import unittest

from multisport_lab import actual_line_evaluation as evaluation
from multisport_lab.baseline import HistoricalAppearance, MARKETS
from multisport_lab.historical_line_import import import_prizepicks, validate_line
from multisport_lab.integrity import IntegrityError, canonical, digest, stamp, utc


START = "2026-01-10T20:00:00.000000Z"
CUTOFF = "2026-01-10T18:30:00.000000Z"
PMF = [{"value": 9, "probability": .2}, {"value": 10, "probability": .3}, {"value": 11, "probability": .5}]


def reseal(line):
    line = deepcopy(line)
    line["line_id"] = digest({key: value for key, value in line.items() if key != "line_id"})
    validate_line(line)
    return line


def forecast(**changes):
    return {"event_id": "synthetic-event", "player_id": "synthetic-player", "team_id": "synthetic-team",
            "opponent_id": "synthetic-opponent", "event_starts_at": START, "cutoff_at": CUTOFF,
            "history_freeze": "2026-01-10T00:00:00.000000Z", **changes}


def line(*, strict=False, observed="2026-01-10T18:10:00.000000Z", quote="10", index=0):
    """Invented source facts exercise admission; they are never actual offers."""
    source = {"publisher": "SYNTHETIC_TEST", "platform": "prizepicks", "product": "SYNTHETIC_TEST",
              "repository": "example/synthetic", "revision": "a"*40, "path": "invented.json",
              "url": "https://example.invalid/synthetic.json"}
    use = {"private_inspection": True, "private_research": True, "public_redistribution": False,
           "scheduled_ingestion": False, "basis": "SYNTHETIC_TEST_ONLY", "underlying_rights": True,
           "review_sha256": digest({"synthetic_use": 1})}
    raw = canonical({"sport": "NBA", "source": "PrizePicks API", "totalProps": 1, "scrapedAt": "2026-01-10T18:09:00.000000Z",
                     "props": [{"sport": "NBA", "player": "Synthetic Player", "stat": "Points", "line": quote,
                                "gameId": "synthetic-mirror-event", "teamCode": "AAA", "opponentCode": "BBB",
                                "startTimeIso": START, "oddsType": "standard"}]})
    witness_at = max(utc("2026-01-10T18:11:00.000000Z"), utc(observed)+timedelta(minutes=1))
    retrieved_at = max(utc("2026-01-10T18:15:00.000000Z"), witness_at+timedelta(minutes=1))
    witness = {"revision": source["revision"], "exists_by": stamp(witness_at),
               "url": "https://example.invalid/synthetic-witness", "body_sha256": digest({"synthetic_witness": 1})}
    result = import_prizepicks(raw, source, retrieved_at=stamp(retrieved_at),
                              imported_at=stamp(retrieved_at+timedelta(minutes=1)), source_use=use, witness=witness)["records"][0]
    result["source"]["row_index"] = index
    result["source"]["row_key"] = str(index)
    if strict:
        result["period"] = {"code": "FULL_GAME", "overtime": "INCLUDED", "basis": "SOURCE_EXPLICIT"}
        result["clocks"]["source_observed_at"] = observed
        result["available_directions"] = ["OVER", "UNDER"]
        result["directions_status"] = "SOURCE_EXPLICIT"
        result["eligibility"].update(strict_actual_line=True, gaps=["native_action_rules_unverified"])
    return reseal(result)


def binding(selected, *, identity=None):
    target = forecast()
    identity = identity or {"league": "NBA", "event_namespace": "espn", "event_id": target["event_id"],
                            "player_namespace": "espn", "player_id": target["player_id"],
                            "team_namespace": "espn", "team_id": target["team_id"],
                            "opponent_id": target["opponent_id"], "event_start": START}
    evidence = [{"sha256": digest({"synthetic_crosswalk": 1}), "url": "https://example.invalid/crosswalk",
                 "description": "Invented reviewed identity evidence, not a real source"}]
    return evaluation.make_identity_binding(selected, identity, evidence, reason="SYNTHETIC_TEST_ONLY")


def comparison(model="R0", *, event="g1", player="p1", line_id="l1", observed=11, pmf=None, date=START):
    score = evaluation.score_threshold(pmf or PMF, "10.5", observed)
    return {"forecast_id": f"synthetic-{event}-{player}-{model}", "line_id": line_id,
            "category": "PTS", "model": model, "model_version": "synthetic-"+model,
            "period": "FULL_GAME", "lane": evaluation.STRICT, "season_type": "2",
            "event_id": event, "player_id": player, "cycle_id": event, "outcome_id": event+player,
            "cutoff_at": CUTOFF, "event_starts_at": date, "score": score}


class ExactThresholdTests(unittest.TestCase):
    def test_integer_equality_has_real_mass_and_is_not_an_over_or_under_win(self):
        score = evaluation.score_threshold(PMF, "10", 10, offered_directions=["OVER"])
        self.assertEqual(score["probabilities"], {"below": .2, "equal": .3, "above": .5})
        self.assertAlmostEqual(score["three_way"]["brier"], .78)
        self.assertAlmostEqual(score["three_way"]["log_loss"], -math.log(.3))
        for side in score["sides"].values():
            self.assertEqual(side["decisive_status"], "TIE_EXCLUDED")
            self.assertIsNone(side["decisive"])
        self.assertTrue(score["sides"]["OVER"]["offered_direction_evidenced"])
        self.assertFalse(score["sides"]["UNDER"]["offered_direction_evidenced"])

    def test_decimal_threshold_is_not_rounded_to_an_integer(self):
        probabilities = evaluation.threshold_probabilities(PMF, "10.000000000000001")
        self.assertEqual(probabilities, {"below": .5, "equal": 0, "above": .5})
        with self.assertRaises(IntegrityError):
            evaluation.threshold_probabilities(PMF, 10.5)

    def test_both_sides_are_conditioned_on_decisiveness_separately_from_equal_mass(self):
        score = evaluation.score_threshold(PMF, Decimal("10"), 11)
        self.assertAlmostEqual(score["sides"]["OVER"]["decisive"]["probability"], 5/7)
        self.assertAlmostEqual(score["sides"]["UNDER"]["decisive"]["probability"], 2/7)
        self.assertEqual(score["sides"]["OVER"]["decisive"]["target"], 1)
        self.assertEqual(score["sides"]["UNDER"]["decisive"]["target"], 0)
        self.assertAlmostEqual(score["sides"]["OVER"]["p_equality"], .3)

    def test_out_of_support_count_loss_stays_infinite_even_with_correct_threshold_side(self):
        score = evaluation.score_threshold(PMF, "10.5", 20)
        self.assertIsNone(score["numerical"]["log_loss"])
        self.assertEqual(score["numerical"]["log_loss_status"], "ZERO_SUPPORT_INFINITE_LOSS")
        self.assertEqual(score["three_way"]["log_loss_status"], "FINITE")
        canonical(score)

    def test_zero_side_support_is_not_smoothed(self):
        score = evaluation.score_threshold([{"value": 0, "probability": 1}], "1.5", 2)
        self.assertEqual(score["sides"]["OVER"]["decisive"]["log_loss_status"], "ZERO_SUPPORT_INFINITE_LOSS")
        self.assertIsNone(score["sides"]["OVER"]["decisive"]["log_loss"])
        self.assertEqual(score["sides"]["OVER"]["decisive"]["brier"], 1)

    def test_dnp_missing_and_nonfinal_are_not_zero_production(self):
        for status in ("DNP", "MISSING", "NONFINAL", "UNRESOLVED", "POSTPONED"):
            score = evaluation.score_threshold(PMF, "10.5", status=status)
            self.assertIsNone(score["numerical"])
            self.assertIsNone(score["observed"])
            with self.assertRaises(IntegrityError):
                evaluation.score_threshold(PMF, "10.5", 0, status=status)
        zero = evaluation.score_threshold(PMF, "10.5", 0)
        self.assertEqual(zero["score_status"], "SCORED")

    def test_pmf_integrity_rejects_silent_renormalization_duplicate_values_and_nonfinite(self):
        for pmf in ([{"value": 0, "probability": .9}],
                    [{"value": 0, "probability": .5}, {"value": 0, "probability": .5}],
                    [{"value": True, "probability": 1}], [{"value": 0, "probability": "NaN"}]):
            with self.assertRaises(IntegrityError):
                evaluation.threshold_probabilities(pmf, "0.5")

    def test_dd_td_are_probability_targets_not_invented_numerical_thresholds(self):
        # This function consumes an AUTHENTIC supplied line; it supplies no default.
        pmf = [{"value": 0, "probability": .9}, {"value": 1, "probability": .1}]
        score = evaluation.score_threshold(pmf, "0.5", 1)
        self.assertAlmostEqual(score["sides"]["OVER"]["decisive"]["brier"], .81)


class ActualLineEvidenceTests(unittest.TestCase):
    def test_authentic_statistical_threshold_needs_no_available_side_or_action_rule(self):
        selected = line(strict=True, quote="10.5")
        selected.update(available_directions=[], directions_status="UNKNOWN")
        selected["eligibility"]["gaps"].append("directions_unverified")
        selected = reseal(selected)
        result = evaluation.select_lines([selected], forecast(), bindings={selected["line_id"]: binding(selected)})
        row, = result["selected"]
        self.assertEqual(row["lane"], evaluation.STRICT)
        self.assertEqual(row["direction_review"]["available_sides"], [])
        self.assertEqual(row["direction_review"]["standard_sides"], [])
        self.assertIsNone(row["direction_review"]["two_sided_price_pair"])
        self.assertEqual(evaluation.score_threshold(PMF, selected["threshold"], 11)["classification"], "above")
        self.assertFalse(selected["eligibility"]["financial"])

    def test_crosswalk_is_separate_and_never_fabricates_a_provider_player_id(self):
        selected = line(strict=True); original = canonical(selected)
        resolved = binding(selected)
        admitted = evaluation.line_eligibility(selected, forecast(), binding=resolved)
        self.assertTrue(admitted["strict"])
        self.assertIsNone(selected["identity"]["player_id"])
        self.assertEqual(canonical(selected), original)
        bad = deepcopy(resolved); bad["identity"]["player_id"] = "someone-else"
        with self.assertRaises(IntegrityError):
            evaluation.line_eligibility(selected, forecast(), binding=bad)
        for invalid in ({}, {"line_id": selected["line_id"]}, "not a mapping"):
            with self.assertRaises(IntegrityError):
                evaluation.line_eligibility(selected, forecast(), binding=invalid)
        with self.assertRaises(IntegrityError):
            evaluation.select_lines([selected], forecast(), bindings=[])

    def test_wrong_team_or_event_binding_never_joins_a_forecast(self):
        selected = line(strict=True)
        identity = dict(binding(selected)["identity"], team_id="different-team")
        result = evaluation.line_eligibility(selected, forecast(), binding=binding(selected, identity=identity))
        self.assertFalse(result["weak_diagnostic"])
        self.assertIn("EVENT_PLAYER_TEAM_OR_START_CONFLICT", result["strict_reasons"])

    def test_strict_source_clock_freshness_and_cutoff_boundaries(self):
        fresh = line(strict=True, observed="2026-01-10T17:30:00.000000Z")
        self.assertTrue(evaluation.line_eligibility(fresh, forecast(), binding=binding(fresh))["strict"])
        stale = line(strict=True, observed="2026-01-10T17:29:59.999999Z")
        result = evaluation.line_eligibility(stale, forecast(), binding=binding(stale))
        self.assertIn("QUOTE_OLDER_THAN_REGISTERED_60_MINUTES", result["strict_reasons"])
        self.assertFalse(result["strict"])

    def test_new_download_and_mirror_clock_do_not_authenticate_source_observation(self):
        selected = line(strict=True)
        selected["clocks"]["source_observed_at"] = None
        selected["eligibility"]["strict_actual_line"] = False
        selected = reseal(selected)
        result = evaluation.line_eligibility(selected, forecast(), binding=binding(selected))
        self.assertFalse(result["strict"])
        self.assertTrue(result["weak_diagnostic"])
        self.assertIn("AUTHENTIC_SOURCE_OBSERVATION_TIME_UNKNOWN", result["strict_reasons"])

    def test_period_assumption_is_weak_only_preserving_the_unknown_original(self):
        selected = line(); original = canonical(selected)
        resolved = binding(selected)
        initial = evaluation.line_eligibility(selected, forecast(), binding=resolved)
        self.assertFalse(initial["weak_diagnostic"])
        scope = evaluation.make_scope_assumption(selected, period="FULL_GAME", overtime="INCLUDED",
                                                reason="SYNTHETIC_REGISTERED_WEAK_DIAGNOSTIC")
        result = evaluation.line_eligibility(selected, forecast(), binding=resolved, scope_binding=scope)
        self.assertTrue(result["weak_diagnostic"])
        self.assertFalse(result["strict"])
        self.assertEqual(canonical(selected), original)

    def test_first_quarter_is_never_relabelled_as_full_game(self):
        selected = line(strict=True)
        selected["period"]["code"] = "FIRST_QUARTER"
        selected["period"]["overtime"] = "EXCLUDED"
        selected = reseal(selected)
        with self.assertRaises(IntegrityError):
            evaluation.make_scope_assumption(selected, period="FULL_GAME", overtime="INCLUDED", reason="not allowed")
        self.assertFalse(evaluation.line_eligibility(selected, forecast(), binding=binding(selected))["weak_diagnostic"])

    def test_post_start_or_contradictory_witness_is_not_a_pregame_snapshot(self):
        after = line(strict=True, observed="2026-01-10T20:01:00.000000Z")
        result = evaluation.line_eligibility(after, forecast(), binding=binding(after))
        self.assertFalse(result["weak_diagnostic"])
        self.assertIn("NO_PRESTART_EXISTENCE_WITNESS", result["unusable_reasons"])
        earlier = line(strict=True)
        earlier["clocks"]["source_observed_at"] = "2026-01-10T18:12:00.000000Z"
        earlier = reseal(earlier)
        result = evaluation.line_eligibility(earlier, forecast(), binding=binding(earlier))
        self.assertFalse(result["weak_diagnostic"])
        self.assertIn("SOURCE_OBSERVATION_AFTER_ITS_EXISTENCE_WITNESS", result["unusable_reasons"])

    def test_latest_snapshot_does_not_choose_the_most_favorable_threshold(self):
        old = line(strict=True, observed="2026-01-10T18:00:00.000000Z", quote="9.5")
        newer = line(strict=True, observed="2026-01-10T18:12:00.000000Z", quote="11.5", index=1)
        result = evaluation.select_lines([old, newer], forecast(), bindings={item["line_id"]: binding(item) for item in (old, newer)})
        self.assertEqual([row["line"]["threshold"] for row in result["selected"]], ["11.5"])
        self.assertEqual(result["excluded"][0]["reasons"], ["EARLIER_SNAPSHOT_NOT_SELECTED"])

    def test_conflicting_latest_thresholds_are_excluded_instead_of_cherry_picked(self):
        a = line(strict=True, quote="9.5")
        b = line(strict=True, quote="11.5", index=1)
        result = evaluation.select_lines([a, b], forecast(), bindings={item["line_id"]: binding(item) for item in (a, b)})
        self.assertEqual(result["selected"], [])
        self.assertEqual(len(result["excluded"]), 2)
        self.assertTrue(all(item["reasons"] == ["CONFLICTING_LATEST_STANDARD_SNAPSHOT"] for item in result["excluded"]))

    def test_exact_duplicate_terms_are_not_extra_observations(self):
        a = line(strict=True)
        b = line(strict=True, index=1)
        result = evaluation.select_lines([a, b], forecast(), bindings={item["line_id"]: binding(item) for item in (a, b)})
        self.assertEqual(len(result["selected"]), 1)
        self.assertEqual(result["excluded"][0]["reasons"], ["DUPLICATE_TERMS_AT_SELECTED_SNAPSHOT"])

    def test_unknown_research_rights_cannot_enter_a_score(self):
        selected = line(strict=True)
        selected["source_use"]["private_research"] = None
        selected["eligibility"].update(strict_actual_line=False, statistical_threshold_comparison=False)
        selected = reseal(selected)
        result = evaluation.line_eligibility(selected, forecast(), binding=binding(selected))
        self.assertFalse(result["weak_diagnostic"])
        self.assertIn("PRIVATE_RESEARCH_SOURCE_USE_NOT_ADMITTED", result["strict_reasons"])


class BenchmarkAndReportTests(unittest.TestCase):
    def price(self, direction, value, **changes):
        return {"platform": "synthetic-book", "product": "synthetic-sportsbook", **forecast(),
                "category": "PTS", "period": "FULL_GAME", "overtime": "INCLUDED", "threshold": "10.5",
                "variant": "STANDARD", "observed_at": "2026-01-10T18:10:00.000000Z",
                "source_snapshot_sha256": "a"*64, "direction": direction, "value": value, "format": "AMERICAN",
                "selection_verified": True, "price_format_verified": True, **changes}

    def test_simultaneous_american_prices_normalize_without_becoming_settlement(self):
        result = evaluation.no_vig_prices(self.price("OVER", "-110"), self.price("UNDER", "-110"))
        self.assertAlmostEqual(result["OVER"], .5)
        self.assertAlmostEqual(result["UNDER"], .5)
        self.assertGreater(result["overround"], 0)
        self.assertEqual(result["financial_settlement"], "UNAVAILABLE")

    def test_cross_book_line_clock_and_multiplier_prices_are_rejected(self):
        for changes in ({"platform": "another-book"}, {"threshold": "11.5"},
                        {"observed_at": "2026-01-10T18:11:00.000000Z"}, {"format": "PICKEM_MULTIPLIER"},
                        {"selection_verified": False}):
            with self.assertRaises(IntegrityError):
                evaluation.no_vig_prices(self.price("OVER", "-110"), self.price("UNDER", "-110", **changes))

    def test_earlier_only_baselines_exclude_target_same_day_and_late_available_rows(self):
        def appearance(event, player="synthetic-player", points=10, **changes):
            values = {"event_id": event, "player_id": player, "team_id": "t1", "opponent_id": "t2",
                      "event_start": utc("2026-01-08T20:00:00.000000Z"),
                      "outcome_available_at": utc("2026-01-08T23:00:00.000000Z"), "minutes": 30,
                      "fg2m": points//2, "fg3m": 0, "ftm": 0, "rebounds": 5, "assists": 2,
                      "turnovers": 1, "blocks": 0, "steals": 0, **changes}
            return HistoricalAppearance(**values)
        history = [appearance("older"), appearance("other", player="other", points=20), appearance("synthetic-event"),
                   appearance("same-day", event_start=utc("2026-01-10T01:00:00Z"), outcome_available_at=utc("2026-01-10T04:00:00Z")),
                   appearance("late", outcome_available_at=utc("2026-01-10T00:00:00.000001Z"))]
        baseline = evaluation.empirical_baselines(history, forecast(), "PTS")
        self.assertEqual(baseline["EARLIER_PLAYER_EMPIRICAL"]["sample_count"], 1)
        self.assertEqual(baseline["EARLIER_LEAGUE_EMPIRICAL"]["sample_count"], 2)
        self.assertEqual(baseline["EARLIER_PLAYER_EMPIRICAL"]["pmf"], [{"value": 10, "probability": 1}])
        self.assertEqual(evaluation.empirical_baselines([], forecast(), "PTS")["EARLIER_PLAYER_EMPIRICAL"]["status"], "NO_ELIGIBLE_EARLIER_HISTORY")

    def test_paired_and_unpaired_models_stay_separate_with_no_first_six_claim(self):
        rows = [comparison("R0"), comparison("K0"), comparison("R0", event="g2")]
        report = evaluation.summarize(rows)
        self.assertEqual(report["paired_model_comparisons"], 1)
        self.assertEqual(report["unpaired_model_rows"], 1)
        self.assertEqual(set(report["coverage"]), set(MARKETS))
        self.assertEqual(report["coverage"]["PTS"], 3)
        self.assertEqual(report["coverage"]["REB"], 0)
        self.assertEqual({row["n"] for row in report["paired_groups"]}, {1})
        self.assertTrue(all(row["status"] == "INSUFFICIENT_INDEPENDENT_GAMES" for row in report["paired_uncertainty"]))
        self.assertIsNone(report["first_six"]["OVER"]["confirmed_wins"])
        canonical(report)

    def test_one_undefined_peer_uses_common_binary_denominators_and_keeps_adverse_losses(self):
        rows = []
        def pair(event, actual, r0_pmf, k0_pmf):
            for model, pmf in (("R0", r0_pmf), ("K0", k0_pmf)):
                row = comparison(model, event=event, observed=actual)
                row["score"] = evaluation.score_threshold(pmf, "1", actual)
                rows.append(row)
        # If model-specific binary denominators were compared, K0's extra
        # perfectly predicted row would hide its worse common-sample Brier.
        pair("undefined-peer", 2, [{"value": 1, "probability": 1}], [{"value": 2, "probability": 1}])
        pair("both-valid", 0, [{"value": 0, "probability": .7}, {"value": 2, "probability": .3}],
             [{"value": 0, "probability": .6}, {"value": 2, "probability": .4}])
        pair("actual-equality", 1, [{"value": 1, "probability": 1}],
             [{"value": 0, "probability": .5}, {"value": 2, "probability": .5}])
        original = canonical(rows)
        report = evaluation.summarize(rows)
        self.assertEqual(canonical(rows), original)
        self.assertEqual(report["paired_model_comparisons"], 3)
        self.assertEqual(report["paired_binary_comparisons"], {"OVER": 1, "UNDER": 1})
        wide = {group["model"]: group for group in report["groups"]}
        paired = {group["model"]: group for group in report["paired_groups"]}
        for side in ("OVER", "UNDER"):
            self.assertAlmostEqual(wide["R0"]["sides"][side]["brier"], .09)
            self.assertAlmostEqual(wide["K0"]["sides"][side]["brier"], .08)
            a, b = paired["R0"]["sides"][side], paired["K0"]["sides"][side]
            self.assertEqual((a["decisive_n"], b["decisive_n"]), (1, 1))
            self.assertEqual((a["model_valid_decisive_n"], b["model_valid_decisive_n"]), (1, 2))
            self.assertEqual((a["peer_unavailable_decisive_n"], b["peer_unavailable_decisive_n"]), (0, 1))
            self.assertEqual((a["zero_decisive_support_n"], b["zero_decisive_support_n"]), (1, 0))
            self.assertEqual((a["undefined_n"], b["undefined_n"]), (1, 0))
            self.assertEqual((a["tie_n"], b["tie_n"]), (1, 1))
            self.assertAlmostEqual(a["brier"], .09)
            self.assertAlmostEqual(b["brier"], .16)
            self.assertEqual((a["neutral_brier"], b["neutral_brier"]), (.25, .25))
            self.assertEqual(sum(item["n"] for item in a["reliability_bins"]), 1)
            self.assertEqual(sum(item["n"] for item in b["reliability_bins"]), 1)
        # Undefined decisive probability never removes numerical or three-way
        # evidence, including the infinite loss on the unsupported outcome.
        self.assertEqual({group["numerical_n"] for group in paired.values()}, {3})
        self.assertEqual({group["scored_n"] for group in paired.values()}, {3})
        self.assertEqual({group["three_way_infinite_log_loss_n"] for group in paired.values()}, {1})
        self.assertTrue(all(group["three_way_log_loss"] is None for group in paired.values()))
        canonical(report)

    def test_no_common_decisive_support_withholds_both_models_binary_and_neutral_scores(self):
        a, b = comparison("R0", observed=2), comparison("K0", observed=2)
        a["score"] = evaluation.score_threshold([{"value": 1, "probability": 1}], "1", 2)
        b["score"] = evaluation.score_threshold([{"value": 2, "probability": 1}], "1", 2)
        report = evaluation.summarize([a, b])
        for group in report["paired_groups"]:
            self.assertEqual(group["scored_n"], 1)
            for side in group["sides"].values():
                self.assertEqual(side["common_valid_decisive_n"], 0)
                self.assertEqual(side["decisive_n"], 0)
                self.assertIsNone(side["brier"])
                self.assertIsNone(side["neutral_brier"])
                self.assertIsNone(side["neutral_log_loss"])
                self.assertEqual(sum(item["n"] for item in side["reliability_bins"]), 0)

    def test_multiple_books_do_not_double_count_numerical_forecast_accuracy(self):
        first = comparison("R0")
        second = dict(first, line_id="another-book-line")
        report = evaluation.summarize([first, second])
        group = report["groups"][0]
        self.assertEqual(group["n"], 2)
        self.assertEqual(group["unique_line_observations"], 2)
        self.assertEqual(group["numerical_n"], 1)
        self.assertEqual(group["unique_games"], 1)

    def test_same_original_cannot_change_its_final_subject_or_numerical_score_across_books(self):
        first = comparison("R0", line_id="book-a", observed=11)
        contrary_final = comparison("R0", line_id="book-b", observed=9)
        with self.assertRaisesRegex(IntegrityError, "Conflicting scientific identity"):
            evaluation.summarize([first, contrary_final])
        for field, changed in (("outcome_id", "another-final"), ("event_id", "another-game"),
                               ("player_id", "another-player"), ("cycle_id", "another-cycle"),
                               ("model_version", "another-version"), ("cutoff_at", "2026-01-10T18:29:00.000000Z")):
            second = deepcopy(first); second["line_id"] = "book-b"; second[field] = changed
            with self.subTest(field=field), self.assertRaisesRegex(IntegrityError, "Conflicting scientific identity"):
                evaluation.summarize([first, second])
        second = deepcopy(first); second["line_id"] = "book-b"
        second["score"]["numerical"]["mean_absolute_error"] += 1
        with self.assertRaisesRegex(IntegrityError, "Conflicting scientific identity"):
            evaluation.summarize([first, second])
        second = deepcopy(first); second["line_id"] = "book-b"
        second["score"] = evaluation.score_threshold(PMF, "10.5", status="DNP")
        with self.assertRaisesRegex(IntegrityError, "Conflicting scientific identity"):
            evaluation.summarize([first, second])

    def test_different_book_thresholds_can_change_side_classification_but_not_original_final(self):
        first = comparison("R0", line_id="book-a", observed=10)
        second = deepcopy(first); second["line_id"] = "book-b"
        second["score"] = evaluation.score_threshold(PMF, "9.5", 10)
        before = canonical([first, second])
        report = evaluation.summarize([first, second])
        self.assertEqual(canonical([first, second]), before)
        self.assertEqual((first["score"]["classification"], second["score"]["classification"]), ("below", "above"))
        self.assertEqual(report["groups"][0]["scored_n"], 2)
        self.assertEqual(report["groups"][0]["numerical_n"], 1)

    def test_duplicate_score_and_changed_paired_outcome_fail_closed(self):
        with self.assertRaises(IntegrityError):
            evaluation.summarize([comparison(), comparison()])
        other = comparison("K0"); other["outcome_id"] = "different-final"
        with self.assertRaises(IntegrityError):
            evaluation.summarize([comparison(), other])

    def test_fixed_reliability_and_auc_keep_ties_and_single_class_unavailable(self):
        rows = [comparison(observed=11), comparison(event="g2", observed=9)]
        result = evaluation.summarize(rows)["groups"][0]["sides"]["OVER"]
        self.assertEqual(result["ranking_auc"], .5)
        self.assertEqual(sum(row["n"] for row in result["reliability_bins"]), 2)
        self.assertIsNone(evaluation.summarize([comparison()])["groups"][0]["sides"]["OVER"]["ranking_auc"])

    def test_thirty_game_uncertainty_uses_fixed_paired_game_and_calendar_blocks(self):
        rows = []
        k0 = [{"value": 9, "probability": .1}, {"value": 10, "probability": .2}, {"value": 11, "probability": .7}]
        for index in range(30):
            date = stamp(utc(START)+timedelta(days=index))
            outcome = 9 if index % 3 == 0 else 11
            rows.extend([comparison("R0", event=str(index), date=date, observed=outcome),
                         comparison("K0", event=str(index), date=date, observed=outcome, pmf=k0)])
        report = evaluation.summarize(rows)
        actual = report["paired_uncertainty"][0]
        self.assertEqual(actual["independent_games"], 30)
        self.assertEqual(actual["status"], "DESCRIPTIVE_FIXED_BOOTSTRAP_NOT_CONFIRMATION")
        for metric in actual["metrics"].values():
            self.assertEqual(metric["game_cluster"]["replicates"], 2000)
            self.assertEqual(metric["game_cluster"]["seed"], 20261210)
            self.assertGreaterEqual(metric["seven_day_calendar_block"]["clusters"], 4)
            self.assertLessEqual(metric["game_cluster"]["interval95"][0], metric["game_cluster"]["interval95"][1])
            self.assertTrue(0 <= metric["holm_adjusted_p"] <= 1)
        self.assertEqual(actual["advancement"], "UNAVAILABLE")
        canonical(report)
        # Thirty numerical/three-way game pairs do not fund a binary interval
        # when a missing conditional probability leaves only29common games.
        rows[0]["score"] = evaluation.score_threshold([{"value": 1, "probability": 1}], "1", rows[0]["score"]["observed"])
        rows[1]["score"] = evaluation.score_threshold(PMF, "1", rows[1]["score"]["observed"])
        narrowed = evaluation.summarize(rows)["paired_uncertainty"][0]
        self.assertEqual(narrowed["metrics"]["three_way_brier"]["independent_games"], 30)
        for side in ("OVER", "UNDER"):
            conditional = narrowed["metrics"][side+"_decisive_brier"]
            self.assertEqual(conditional["status"], "INSUFFICIENT_COMMON_DECISIVE_GAMES")
            self.assertEqual(conditional["independent_games"], 29)

    def test_changed_registration_rejects_instead_of_silently_reusing_the_study(self):
        self.assertEqual(evaluation.protocol_fingerprint(), evaluation.PROTOCOL_SHA256)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"changed.md"; path.write_text("changed after scoring")
            with self.assertRaises(IntegrityError):
                evaluation.protocol_fingerprint(path)

    def test_existing_development_publication_cannot_become_genuine_comparison(self):
        import test_sdv_production_publication as fixtures
        now, records = fixtures.synthetic_publication()
        before = canonical(records)
        result = evaluation.evaluate_production_records(records, [], generated_at=stamp(now))
        self.assertEqual(result["rows"], [])
        self.assertEqual(len(result["exclusions"]), 2)
        self.assertEqual(canonical(records), before)

    def test_synthetic_full_record_adapter_preserves_originals_and_uses_exact_final(self):
        import test_sdv_production_store as fixtures
        from test_nba_direction_evidence import original
        from multisport_lab import sdv_production_common as common
        from multisport_lab.sdv_production_publication import PUBLIC_SCHEMAS, project_original
        case = fixtures.ProductionStoreTests()
        case.setUp(); self.addCleanup(case.doCleanups)
        refs, bodies = case.persisted_pair()
        case.fixture.now = case.start+timedelta(hours=5)
        outcome_ref, outcome = case.append_outcome(refs)
        projection = [project_original(ref, body, case.store.admission(ref) if body["schema_version"] == common.FORECAST_SCHEMA else None)
                      for ref, body in case.store.records() if body["schema_version"] in PUBLIC_SCHEMAS]
        selected = line(strict=True, quote="10.5")
        selected["identity"]["event_start"] = bodies[0]["event_starts_at"]
        selected["clocks"].update(source_observed_at=stamp(case.cutoff-timedelta(minutes=10)),
                                  mirror_scraped_at=stamp(case.cutoff-timedelta(minutes=11)),
                                  repository_existence_bound_at=stamp(case.cutoff-timedelta(minutes=9)),
                                  retrieved_at=stamp(case.cutoff-timedelta(minutes=8)),
                                  imported_at=stamp(case.cutoff-timedelta(minutes=7)))
        selected = reseal(selected)
        body = bodies[0]
        identity = {"league": "NBA", "event_namespace": "espn", "event_id": body["event_id"],
                    "player_namespace": "espn", "player_id": body["player_id"], "team_namespace": "espn",
                    "team_id": body["team_id"], "opponent_id": body["opponent_id"], "event_start": body["event_starts_at"]}
        resolved = binding(selected, identity=identity)
        before = canonical(projection)
        report = evaluation.evaluate_production_records(projection, [selected], generated_at=stamp(case.fixture.now),
                                                        bindings={selected["line_id"]: resolved})
        self.assertEqual(canonical(projection), before)
        self.assertEqual(report["paired_model_comparisons"], 1)
        self.assertEqual(len(report["rows"]), 2)
        self.assertEqual({row["outcome_id"] for row in report["rows"]}, {outcome["outcome_id"]})
        self.assertEqual({row["score"]["observed"] for row in report["rows"]}, {12})
        self.assertTrue(all(row["lane"] == evaluation.STRICT for row in report["rows"]))
        self.assertTrue(all(row["prospective_line_capture"] is False for row in report["rows"]))
        self.assertTrue(all(row["market_benchmark"]["status"] == "VERIFIED_MATCHING_TWO_SIDED_PRICES_NOT_SUPPLIED" for row in report["rows"]))
        self.assertEqual(report["financial_return"], "UNAVAILABLE")
        canonical(report)
        quoted, reviews, sources = [], {}, []
        for book, over, under in (("book-a", "-125", "+105"), ("book-b", "+125", "-145")):
            price_line = deepcopy(selected)
            price_line["source"].update(platform=book, product="synthetic-sportsbook")
            price_line["prices"] = [
                {"direction": "OVER", "format": "AMERICAN", "value": over, "source_key": "over"},
                {"direction": "UNDER", "format": "AMERICAN", "value": under, "source_key": "under"},
            ]
            price_line["price_status"] = "OBSERVED"
            distinct, source = original(reseal(price_line), identity=identity, side_changes={
                "OVER": {"payout_value": over}, "UNDER": {"payout_value": under}})
            quoted.append(distinct)
            sources.append(source)
            reviews[(book, "synthetic-sportsbook")] = {"sportsbook": book, "review_sha256": digest(book)}
        report = evaluation.evaluate_production_records(
            projection, quoted, generated_at=stamp(case.fixture.now),
            bindings={item["line_id"]: binding(item, identity=identity) for item in quoted},
            sportsbook_products=reviews, direction_sources=tuple(sources))
        self.assertEqual(report["sportsbook_benchmark"]["scored_samples"], 1)
        self.assertEqual(len(report["sportsbook_benchmark"]["samples"][0]["books"]), 2)
        self.assertEqual(canonical(projection), before)


if __name__ == "__main__":
    unittest.main()
