from dataclasses import replace
from unittest import TestCase

from multisport_lab.baseline import ForecastTarget, HistoricalAppearance
from multisport_lab.integrity import IntegrityError, utc
from multisport_lab.nba_p0_probability_support import candidate_support, league_prevalence


class JointSupportCandidateTests(TestCase):
    target = ForecastTarget("5", "101", utc("2026-12-12T22:00:00Z"))

    def appearance(self, event="1", player="101", *, game="2026-12-10T21:00:00Z",
                   available="2026-12-11T01:00:00Z", rebounds=2, assists=1):
        return HistoricalAppearance(event, player, "10", "20", utc(game), utc(available),
                                    30, 2, 3, 1, rebounds, assists, 0, 0, 0)

    def test_fixed_mixture_keeps_whole_coherent_atoms_and_earlier_only_cutoff(self):
        personal = self.appearance()
        other = self.appearance("2", "202", rebounds=12, assists=11)
        late = self.appearance("3", "202", available="2026-12-12T01:00:00Z")
        excluded = replace(personal, event_id=self.target.event_id)
        support = candidate_support([excluded, late, other, personal], self.target)
        self.assertEqual([(x.source_event_id, x.source_player_id) for x in support], [("1", "101"), ("2", "202")])
        self.assertAlmostEqual(support[0].weight, .975)
        self.assertAlmostEqual(support[1].weight, .025)
        market = support[1].line.market_values()
        self.assertEqual((market["PTS"], market["PRA"], market["TD"], market["DD"]), (14, 37, 1, 1))
        self.assertEqual(league_prevalence([personal, other]), {"DD": .5, "TD": .5})

    def test_duplicate_history_and_unforecastable_member_fail(self):
        personal = self.appearance()
        with self.assertRaisesRegex(IntegrityError, "repeats"):
            candidate_support([personal, personal], self.target)
        with self.assertRaisesRegex(IntegrityError, "no earlier personal"):
            candidate_support([self.appearance(player="202")], self.target)
