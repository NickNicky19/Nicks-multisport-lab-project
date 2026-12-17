"""Synthetic wire replay and regression from the owner's six reported labels."""
from copy import deepcopy
import hashlib
import unittest

from multisport_lab.actual_line_evaluation import _market_benchmark, line_eligibility, score_threshold, select_lines
from multisport_lab.historical_line_import import import_prizepicks
from multisport_lab.integrity import IntegrityError, canonical, digest
from multisport_lab.nba_direction_evidence import DirectionSource, PROJECTION_FIELDS, SIDE_FIELDS, at_cutoff, summarize_direction_history
from test_actual_line_evaluation import CUTOFF, START, PMF, binding, forecast, line, reseal

OBSERVED = "2026-01-10T18:10:00.000000Z"


def original(record=None, *, side_changes=None, projection_changes=None, complete=True, next_page=None,
             price_review=True, side_maps=None, identity=None, **line_args):
    selected = line(strict=True, **line_args) if record is None else deepcopy(record)
    selected["identity"].update(identity or {"event_namespace": "espn", "event_id": "synthetic-event",
                                             "player_namespace": "espn", "player_id": "synthetic-player", "team_namespace": "espn",
                                             "team_id": "synthetic-team", "opponent_id": "synthetic-opponent", "event_start": START})
    projection = {key: selected["identity"][key] for key in ("player_id", "team_id", "opponent_id", "event_id", "event_start")}
    projection.update(projection_id="main-1", parent_projection_id=None, alternate_projection_ids=["alternate-1"],
                      phase="PREGAME", offer_status="ACTIVE", observed_at=selected["clocks"]["source_observed_at"],
                      threshold=selected["threshold"], category=selected["category"], period=selected["period"]["code"],
                      overtime=selected["period"]["overtime"], variant=selected["variant"]["code"])
    if projection_changes:
        projection.update(projection_changes)
    row = {**projection, **{side: {"direction": side, "projection_id": projection["projection_id"], "selection_id": side + "-1",
                                   "availability": "AVAILABLE", "classification": "STANDARD", "verified_at": projection["observed_at"],
                                   "payout_format": "AMERICAN", "payout_value": value,
                                   "participation_rules": "SYNTHETIC_APPEARANCE", "action_rules": "SYNTHETIC_PUSH"}
                            for side, value in (("OVER", "-125"), ("UNDER", "+105"))}}
    for side, changes in (side_changes or {}).items():
        row[side].update(changes)
    raw = canonical({"quotes": [row], "complete": complete, "next": next_page})
    selected["source"].update(row_index=0, row_key="0", body_sha256=hashlib.sha256(raw).hexdigest(), row_sha256=digest(row))
    selected["available_directions"] = [side for side in ("OVER", "UNDER") if row[side]["availability"] == "AVAILABLE"]
    selected["prices"] = [price for price in selected["prices"] if price["direction"] in selected["available_directions"]]
    selected["price_status"] = "OBSERVED" if selected["prices"] else "PRICE_UNAVAILABLE"
    review_docs = {field: canonical(label) for field, label in (("profile_review_sha256", "synthetic profile review"),
                   ("selection_review_sha256", "synthetic direction review"), ("price_format_review_sha256", "synthetic price review"))
                   if price_review or field != "price_format_review_sha256"}
    reviews = {hashlib.sha256(raw_review).hexdigest(): raw_review for raw_review in review_docs.values()}
    profile = {"platform": selected["source"]["platform"], "product": selected["source"]["product"],
               "records_path": "/quotes", "source_use_review_sha256": selected["source_use"]["review_sha256"],
               **{field: hashlib.sha256(review).hexdigest() for field, review in review_docs.items()},
               "projection_paths": {key: "/" + key for key in PROJECTION_FIELDS},
               "side_paths": {side: {key: "/" + side + "/" + key for key in SIDE_FIELDS} for side in ("OVER", "UNDER")},
               "pagination_paths": ["/next"], "provider_complete_path": "/complete"}
    profile.setdefault("price_format_review_sha256", None)
    if side_maps is not None:
        for side in side_maps:
            profile["side_paths"][side] = None
    return reseal(selected), DirectionSource(raw, profile, reviews=reviews)


def at(line_and_source, *, cutoff=CUTOFF):
    selected, source = line_and_source
    return at_cutoff(selected, source.bind(selected), cutoff, event_start=START)


class NBAOfferDirectionTests(unittest.TestCase):
    def test_explicit_opposite_direction_payout_classification_stays_independent(self):
        result = at(original(side_changes={"OVER": {"classification": "GOBLIN", "payout_format": "ENTRY_MULTIPLIER", "payout_value": "0.6"},
                                                        "UNDER": {"classification": "DEMON", "payout_format": "ENTRY_MULTIPLIER", "payout_value": "2.2"}}))
        self.assertEqual(result["available_sides"], ["OVER", "UNDER"])
        self.assertEqual(result["standard_sides"], [])
        self.assertIsNone(result["two_sided_price_pair"])
        self.assertEqual([side["classification"] for side in result["sides"].values()], ["GOBLIN", "DEMON"])
        self.assertEqual(result["evidence"]["projection"]["alternate_projection_ids"], ["alternate-1"])
        alternate = line(strict=True)
        alternate["variant"]["code"] = "ALTERNATE"
        self.assertEqual(at(original(reseal(alternate), projection_changes={"projection_id": "alternate-1", "parent_projection_id": "main-1", "alternate_projection_ids": []}))["evidence"]["projection"]["parent_projection_id"], "main-1")

    def test_december_12_shape_needs_explicit_timely_side_even_at_standard_threshold(self):
        def nonstandard(tier):
            return {"classification": tier, "payout_format": None, "payout_value": None}

        def unavailable():
            return {**nonstandard("UNKNOWN"), "availability": "UNAVAILABLE"}

        two_demon_more_only = [original(side_changes={"OVER": nonstandard("DEMON"), "UNDER": unavailable()})
                               for _ in range(2)]
        four_goblins = [original(side_changes={side: nonstandard("GOBLIN")}, side_maps=[
            "UNDER" if side == "OVER" else "OVER"]) for side in ("OVER", "OVER", "OVER", "UNDER")]
        bane_opposite_sides = original(side_changes={"OVER": nonstandard("DEMON"), "UNDER": nonstandard("GOBLIN")})
        for synthetic_case in (*two_demon_more_only, *four_goblins, bane_opposite_sides):
            result = at(synthetic_case)
            self.assertEqual(result["standard_sides"], [])
            self.assertIsNone(result["two_sided_price_pair"])

        # A line-only public mirror does not acquire an opposite side. The
        # named positive control passes only with independent explicit terms.
        for threshold in ("26.5", "6.5", "2.5"):
            result = at(original(quote=threshold, side_maps=["UNDER"]))
            self.assertEqual(result["standard_sides"], ["OVER"])
            self.assertEqual(result["sides"]["UNDER"]["availability"], "UNKNOWN")

    def test_missing_sides_are_not_filled_from_opposite_side_or_projection(self):
        for absent, expected in (("OVER", "UNDER"), ("UNDER", "OVER")):
            result = at(original(side_maps=[absent]))
            self.assertEqual(result["available_sides"], [expected])
            self.assertEqual(result["standard_sides"], [expected])
            self.assertEqual(result["sides"][absent]["availability"], "UNKNOWN")
            self.assertEqual(result["sides"][absent]["classification"], "UNKNOWN")
            self.assertIsNone(result["two_sided_price_pair"])

    def test_missing_action_rules_and_partial_board_keep_unrelated_statuses(self):
        result = at(original(next_page="opaque-next-page", side_changes={"UNDER": {"action_rules": None}}))
        self.assertEqual(result["board_coverage"], "INCOMPLETE_PAGINATION")
        self.assertEqual(result["available_sides"], ["OVER", "UNDER"])
        self.assertEqual(result["standard_sides"], ["OVER"])
        self.assertIsNone(result["sides"]["UNDER"]["action_rules"])
        self.assertTrue(result["two_sided_price_pair"])

    def test_clock_freshness_live_and_live_label_conflict(self):
        cases = (original(observed="2026-01-10T17:29:59.000000Z"),
                 original(projection_changes={"observed_at": None}),
                 original(projection_changes={"phase": "LIVE"}),
                 original(side_changes={"OVER": {"verified_at": None}, "UNDER": {"verified_at": None}}))
        self.assertTrue(all(not at(item)["available_sides"] for item in cases))
        selected = line(strict=True)
        selected["source_claims"]["status"] = "live"
        selected = reseal(selected)
        self.assertIn("ORIGINAL_PROJECTION_IS_LIVE", line_eligibility(selected, forecast(), binding=binding(selected))["strict_reasons"])
        with self.assertRaisesRegex(IntegrityError, "pregame/live"):
            at(original(selected))

    def test_bad_identity_threshold_period_or_original_bytes_fail_closed(self):
        for changes in ({"player_id": "somebody-else"}, {"team_id": "wrong-team"}, {"threshold": "16.5"},
                        {"period": "FIRST_HALF"}, {"overtime": "EXCLUDED"}, {"event_id": "different-event"}):
            with self.assertRaisesRegex(IntegrityError, "conflicts with original"):
                at(original(projection_changes=changes))
        selected, source = original()
        selected["source"]["row_sha256"] = "a"*64
        with self.assertRaisesRegex(IntegrityError, "row hash mismatch"):
            at((reseal(selected), source))
        with self.assertRaisesRegex(IntegrityError, "not explicitly linked"):
            at(original(side_changes={"OVER": {"projection_id": "different-projection"}}))

    def test_equal_time_conflicts_in_price_tier_status_direction_are_quarantined(self):
        first, first_source = original()
        variants = [original(side_changes={"UNDER": changes}) for changes in (
            {"classification": "GOBLIN"}, {"availability": "UNAVAILABLE"}, {"payout_value": "+120"})]
        variants.append(original(projection_changes={"offer_status": "REMOVED"},
                                 side_changes={side: {"availability": "REMOVED"} for side in ("OVER", "UNDER")}))
        for second, second_source in variants:
            output = select_lines([first, second], forecast(), direction_sources=(first_source, second_source))
            self.assertEqual(output["selected"], [])
            self.assertEqual({entry["reasons"][0] for entry in output["excluded"]},
                             {"CONFLICTING_LATEST_STANDARD_SNAPSHOT"})

    def test_same_logical_source_mirror_duplicate_counts_once(self):
        first, source = original()
        second = deepcopy(first)
        second["source"]["revision"] = "c"*40
        second["timing_evidence"]["witness_revision"] = "c"*40
        output = select_lines([first, reseal(second)], forecast(), direction_sources=(source,))
        self.assertEqual(len(output["selected"]), 1)
        self.assertEqual(output["excluded"][0]["reasons"], ["DUPLICATE_TERMS_AT_SELECTED_SNAPSHOT"])
        with self.assertRaisesRegex(IntegrityError, "duplicate field maps"):
            select_lines([first], forecast(), direction_sources=(source, source))

    def test_identical_mirror_keeps_price_pair_in_either_order(self):
        first, source = original()
        mirror = deepcopy(first)
        mirror["source"]["revision"] = "c"*40
        mirror["timing_evidence"]["witness_revision"] = "c"*40
        mirror = reseal(mirror)
        expected = at((first, source))["two_sided_price_pair"]
        self.assertEqual([p["value"] for p in expected], ["-125", "105"])
        for rows in ([first, mirror], [mirror, first]):
            result = select_lines(rows, forecast(), direction_sources=(source,))
            self.assertEqual(len(result["selected"]), 1)
            self.assertEqual(result["selected"][0]["direction_review"]["two_sided_price_pair"], expected)

    def test_bound_live_projection_cannot_enter_pregame_statistics(self):
        record, source = original(projection_changes={"phase": "LIVE"})
        self.assertNotIn("status", record["source_claims"])
        result = select_lines([record], forecast(), direction_sources=(source,))
        self.assertEqual(result["selected"], [])
        self.assertIn("ORIGINAL_PROJECTION_IS_LIVE", result["excluded"][0]["reasons"])

    def test_later_suspension_blocks_older_availability_and_earlier_cutoff_survives(self):
        first, first_source = original()
        closed = line(strict=True, observed="2026-01-10T18:20:00.000000Z")
        closed["eligibility"].update(statistical_threshold_comparison=False, strict_actual_line=False)
        second, second_source = original(reseal(closed), side_changes={"UNDER": {"availability": "SUSPENDED"}})
        sources = (first_source, second_source)
        future = select_lines([first, second], forecast(), direction_sources=sources)["selected"][0]
        self.assertEqual(future["direction_review"]["available_sides"], ["OVER"])
        self.assertEqual(future["direction_review"]["sides"]["UNDER"]["status"], "SUPERSEDED_BY_ORIGINAL_OBSERVATION")
        self.assertIsNone(future["direction_review"]["two_sided_price_pair"])
        past = select_lines([first, second], forecast(cutoff_at="2026-01-10T18:19:00.000000Z"), direction_sources=sources)["selected"][0]
        self.assertEqual(past["direction_review"]["available_sides"], ["OVER", "UNDER"])
        later, later_source = original(observed="2026-01-10T18:24:00.000000Z", side_changes={"UNDER": {"classification": "GOBLIN"}})
        restored = select_lines([first, second, later], forecast(), direction_sources=(*sources, later_source))["selected"][0]
        self.assertEqual(restored["direction_review"]["standard_sides"], ["OVER"])
        self.assertEqual(restored["direction_review"]["available_sides"], ["OVER", "UNDER"])

    def test_benchmark_requires_both_source_prices_and_both_reviewed_field_bindings(self):
        for price_review in (True, False):
            selected, source = original(price_review=price_review)
            reviewed = at((selected, source))
            score = score_threshold(PMF, "10", 11)
            actual = _market_benchmark(selected, score, selected["identity"], reviewed)
            if price_review:
                self.assertEqual(actual["status"], "MATCHING_SAME_OBSERVATION_TWO_SIDED_PRICES")
                self.assertEqual(actual["direction_evidence"]["source_body_sha256"], source.body_sha256)
                self.assertEqual([side["value"] for side in actual["original_prices"]], ["-125", "105"])
            else:
                self.assertNotIn("probabilities", actual)

    def test_later_side_payout_suppresses_older_selection_without_refreshing_its_price(self):
        first, first_source = original()
        newer = line(strict=True, observed="2026-01-10T18:20:00Z")
        newer["eligibility"].update(statistical_threshold_comparison=False, strict_actual_line=False)
        second, second_source = original(reseal(newer), side_changes={"OVER": {"payout_value": "-120"}})
        review = select_lines([first, second], forecast(), direction_sources=(first_source, second_source))[
            "selected"][0]["direction_review"]
        self.assertEqual(review["available_sides"], ["UNDER"])
        self.assertEqual(review["standard_sides"], ["UNDER"])
        self.assertIsNone(review["two_sided_price_pair"])
        self.assertEqual(review["sides"]["OVER"]["payout"]["value"], "-125")
        self.assertEqual(review["sides"]["OVER"]["status"], "SUPERSEDED_BY_ORIGINAL_OBSERVATION")

    def test_missing_exact_review_bytes_rejected(self):
        first, source = original()
        with self.assertRaisesRegex(IntegrityError, "Exact retained direction review"):
            DirectionSource(b"{}", source.profile, reviews={})
        self.assertEqual(source.bind(first)["line_id"], first["line_id"])

    def test_line_movement_and_suspension_are_only_actual_observed_revisions(self):
        first, source = original()
        second, second_source = original(observed="2026-01-10T18:13:00Z", quote="10.5",
                                         side_changes={"UNDER": {"classification": "GOBLIN"}})
        third, third_source = original(observed="2026-01-10T18:16:00Z", quote="10.5",
                                       side_changes={"UNDER": {"availability": "SUSPENDED"}})
        result = summarize_direction_history([third, first, line(), second], sources=(source, second_source, third_source))
        timeline = result["series"][0]["observations"]
        self.assertEqual(len(result["unresolved_observations"]), 1)
        self.assertEqual(result["missing"], "UNOBSERVED_AVAILABILITY_UNKNOWN")
        self.assertEqual(timeline[0]["changes_from_previous_observed"], None)
        self.assertEqual(timeline[1]["changes_from_previous_observed"], ["threshold", "UNDER.classification"])
        self.assertEqual(timeline[2]["sides"]["UNDER"]["availability"], "SUSPENDED")

    def test_six_owner_cases_keep_numerical_lines_and_zero_qualifying_directions(self):
        examples = [("Tre Johnson", "3-PT Made", "1.5", "UNAVAILABLE"), ("Matas Buzelis", "Rebounds", "5.5", "UNAVAILABLE"),
                    ("Donovan Mitchell", "Rebounds", "4.5", "GOBLIN"), ("Austin Reaves", "Rebounds", "4.5", "GOBLIN"),
                    ("Jalen Suggs", "Assists", "4.5", "UNCONFIRMED"), ("VJ Edgecombe", "Points", "12.5", "UNCONFIRMED")]
        existing = line()
        raw = canonical({"sport": "NBA", "source": "PrizePicks API", "totalProps": 6,
                         "props": [{"sport": "NBA", "player": player, "stat": label, "line": amount,
                                    "oddsType": "standard", "status": "pre_game", "startTimeIso": START}
                                   for player, label, amount, _ in examples]})
        owner_notes = [{"player": player, "direction": "UNDER" if report != "UNCONFIRMED" else "OVER",
                        "reported": report, "observed_at": None, "evidence_scope": "OWNER_REPORT_UNVERIFIED"}
                       for player, _, _, report in examples]
        records = import_prizepicks(raw, existing["source"], retrieved_at="2026-01-10T18:21:00Z",
                                    imported_at="2026-01-10T18:22:00Z", source_use=existing["source_use"])["records"]
        results = [at_cutoff(item, None, CUTOFF, event_start=START) for item in records]
        self.assertEqual([item["threshold"] for item in records], [amount for _, _, amount, _ in examples])
        self.assertEqual(sum(len(item["standard_sides"]) for item in results), 0)
        self.assertEqual([note["reported"] for note in owner_notes].count("UNAVAILABLE"), 2)
        self.assertEqual([note["reported"] for note in owner_notes].count("GOBLIN"), 2)
        self.assertEqual([note["reported"] for note in owner_notes].count("UNCONFIRMED"), 2)
        self.assertTrue(all(note["observed_at"] is None for note in owner_notes))
        self.assertTrue(all(side["availability"] == "UNKNOWN" for item in results for side in item["sides"].values()))
