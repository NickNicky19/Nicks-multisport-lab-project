from datetime import date
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest

from multisport_lab.integrity import IntegrityError
from multisport_lab.nba_game_research import (Game, average_scores, count, efficiency, game_predictions,
    lined_history, paired_possessions, run_slate, schedule_population, source_rows, utc)


def game(event='101', time='2026-12-09T00:30:00Z', *, pts=(110, 100), status='STATUS_FINAL',
         team_ids=('1', '2'), periods='4.0', season='2027', **changes):
    home, away = team_ids
    final = status == 'STATUS_FINAL'
    row = {'id': event, 'game_id': event, 'date': time, 'start_date': time, 'game_date_time': time,
           'season': season, 'season_type': '2', 'home_id': home, 'away_id': away,
           'home_display_name': f'Team {home}', 'away_display_name': f'Team {away}',
           'status_type_name': status, 'status_type_state': 'post' if final else 'pre',
           'status_type_completed': str(final).lower(), 'time_valid': 'true',
           'status_period': periods, 'format_regulation_periods': '4',
           'home_score': str(pts[0]), 'away_score': str(pts[1]),
           'home_winner': str(pts[0] > pts[1]).lower(), 'away_winner': str(pts[0] < pts[1]).lower()}
    return {**row, **changes}


def team_box(event, side, team, opp, pts, opp_pts, **changes):
    row = {'game_id': event, 'team_home_away': side, 'team_id': team, 'opponent_team_id': opp,
           'season': '2027', 'season_type': '2', 'game_date_time': '2026-12-09T00:30:00Z',
           'team_score': str(pts), 'opponent_team_score': str(opp_pts),
           'field_goals_attempted': '80', 'free_throws_attempted': '25', 'offensive_rebounds': '7',
           'total_turnovers': '16'}
    return {**row, **changes}


class TeamResearchTests(unittest.TestCase):
    def test_earlier_central_date_and_true_future_targets(self):
        scheduled = game('200', '2026-12-11T00:00:00Z', status='STATUS_SCHEDULED')
        same_central_date_final = game('214', '2026-12-10T20:00:00Z', pts=(288, 100))
        postponed = game('201', '2026-12-11T01:00:00Z', status='STATUS_POSTPONED')
        earlier = game()
        records, training = schedule_population([scheduled, same_central_date_final, postponed, earlier],
                                                central_date=date(2026, 12, 10), cutoff=utc('2026-12-10T23:17:00Z'))
        self.assertEqual(set(training), {'101'})
        self.assertEqual(set(records), {'200', '201', '214'})
        targets = {row.event_id: row.target() for row in records.values()}
        forecast = run_slate(records, training, {}, expected_events=targets, cutoff=utc('2026-12-10T23:17:00Z'),
                             verify_at=utc('2026-12-10T23:20:00Z'))
        self.assertEqual([row['event_id'] for row in forecast if row['methods']], ['200'])
        at_tip = run_slate(records, training, {}, expected_events=targets, cutoff=utc('2026-12-10T23:17:00Z'),
                           verify_at=utc('2026-12-11T00:00:00Z'))
        self.assertFalse(any(row['methods'] for row in at_tip))

    def test_mismatched_or_late_target_and_invalid_sources_rejected(self):
        with self.assertRaisesRegex(IntegrityError, 'Conflicting NBA'):
            Game.from_schedule(game(home_id='2'))
        with self.assertRaisesRegex(IntegrityError, 'Conflicting schedule'):
            Game.from_schedule(game(start_date='2026-12-09T00:31:00Z'))
        with self.assertRaisesRegex(IntegrityError, 'conflicting|Conflicting'):
            Game.from_schedule(game(status_type_completed='false'))
        with self.assertRaisesRegex(IntegrityError, 'Invalid NBA final'):
            Game.from_schedule(game(pts=(110, 110)))
        with self.assertRaisesRegex(IntegrityError, 'score and winning'):
            Game.from_schedule(game(home_winner='false'))
        with self.assertRaises(IntegrityError):
            count('NaN', 'source points')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'scores.csv'
            path.write_bytes(b'home,home\n1,2\n')
            with self.assertRaisesRegex(IntegrityError, 'differ'):
                list(source_rows(path, max_bytes=100, sha='a' * 64))
            with self.assertRaisesRegex(IntegrityError, 'Ambiguous'):
                list(source_rows(path, max_bytes=100, sha=sha256(path.read_bytes()).hexdigest()))
        target = Game.from_schedule(game('200', '2026-12-11T00:00:00Z', status='STATUS_SCHEDULED'))
        with self.assertRaisesRegex(IntegrityError, 'inventory'):
            run_slate({'200': target}, {}, {}, expected_events={}, cutoff=utc('2026-12-10T23:17:00Z'),
                      verify_at=utc('2026-12-10T23:17:00Z'))
        wrong = target.target()
        wrong['home_id'] = '99'
        with self.assertRaisesRegex(IntegrityError, 'matchup or start'):
            run_slate({'200': target}, {}, {}, expected_events={'200': wrong}, cutoff=utc('2026-12-10T23:17:00Z'),
                      verify_at=utc('2026-12-10T23:17:00Z'))

    def test_exact_possession_pairs_and_overtime(self):
        earlier = {'101': Game.from_schedule(game(periods='5.0'))}
        home = team_box('101', 'home', '1', '2', 110, 100)
        away = team_box('101', 'away', '2', '1', 100, 110, field_goals_attempted='78')
        matched, excluded = paired_possessions([home, away], earlier)
        self.assertEqual(excluded, {})
        self.assertEqual(matched['101'], 99)
        offense, defense, pace, size = efficiency(lined_history(earlier)['1'], matched)
        self.assertEqual((offense, defense, pace, size), (Fraction(11000, 99), Fraction(10000, 99), Fraction(4752, 53), 1))
        self.assertEqual(paired_possessions([home], earlier)[1], {'101': 'MISSING_TEAM_BOX_SIDE'})
        self.assertEqual(paired_possessions([home, {**away, 'field_goals_attempted': '50'}], earlier)[1],
                         {'101': 'POSSESSION_ESTIMATES_DISAGREE_OR_OUT_OF_RANGE'})
        with self.assertRaisesRegex(IntegrityError, 'Duplicate team-box'):
            paired_possessions([home, home, away], earlier)
        with self.assertRaisesRegex(IntegrityError, 'identity disagreement'):
            paired_possessions([home, {**away, 'opponent_team_id': '3'}], earlier)
        with self.assertRaisesRegex(IntegrityError, 'score disagreement'):
            paired_possessions([home, {**away, 'team_score': '99'}], earlier)

    def test_fixed_score_references_margin_sign_tie_abstention_and_unavailable(self):
        target = Game.from_schedule(game('200', '2026-12-11T00:00:00Z', status='STATUS_SCHEDULED'))
        old = Game.from_schedule(game(pts=(108, 101)))
        history = lined_history({'101': old})
        self.assertEqual(average_scores(history['1'], history['2']), (108, 101))
        cards = {row['method']:row for row in game_predictions(target, history=history,
                    possessions={'101': Fraction(100)}, league_efficiency=Fraction(209, 2))}
        self.assertEqual((cards['G0']['home_margin'], cards['G0']['total_points'], cards['G0']['predicted_winner']),
                         (7.0, 209.0, '1'))
        self.assertIsNone(cards['G1']['home_win_probability'])
        self.assertEqual(cards['G2']['reason'], 'FEWER_THAN_TEN_EARLIER_GAMES')
        self.assertEqual(cards['G3']['reason'], 'NO_ADMITTED_CONTEMPORANEOUS_MARKET')
        wins = Game.from_schedule(game('102', pts=(101, 108)))
        balanced = lined_history({'101': old, '102': wins})
        repeated = {key: balanced[key] * 5 for key in balanced}
        tied = {row['method']: row for row in game_predictions(target, history=repeated, possessions={}, league_efficiency=None)}
        self.assertTrue(tied['G0']['winner_abstention'])
        self.assertTrue(tied['G2']['winner_abstention'])
        self.assertTrue(tied['PRIOR_WIN_PCT']['winner_abstention'])
        self.assertEqual(tied['HOME']['predicted_winner'], '1')
