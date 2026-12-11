from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from multisport_lab.integrity import IntegrityError, canonical, digest
from multisport_lab.nba_game_research import Game, VERSION, authenticate_packet, score_forecast, utc
from multisport_lab.nba_game_research_grading import append_game_result, final_for_event, game_market_results, grade_method
from test_nba_game_research import game


PILOT = 'NBA-TEST-ONLY'
SPEC = 'a' * 64
PRIOR = '2026-12-08T20:00:00.000000Z'
START = '2026-12-09T00:30:00.000000Z'
PACK_COMPLETED = '2026-12-08T23:59:59.000000Z'
READBACK = '2026-12-08 23:59:59 UTC'
FINAL = '2026-12-09T04:00:00.000000Z'
CORRECTION = '2026-12-09T06:00:00.000000Z'


def fixture_packet():
    event = Game.from_schedule(game(status='STATUS_SCHEDULED'))
    methods = [score_forecast(event, code, (111, 101), home_games=20, away_games=20) for code in ('G0', 'G1', 'G2')]
    methods += [{'method': 'G3', 'status': 'UNAVAILABLE', 'reason': 'NO_MARKET'},
                {'method': 'HOME', 'status': 'WINNER_REFERENCE', 'predicted_winner': '1'},
                {'method': 'PRIOR_WIN_PCT', 'status': 'WINNER_REFERENCE', 'predicted_winner': None}]
    packet = {'schema_version': 'nba-game-research-private-packet-v1', 'pilot_id': PILOT, 'formula_version': VERSION,
              'evidence_lane': 'ONE_TIME_PROSPECTIVE_RESEARCH_PENDING_INDEPENDENT_PACKET_WITNESS',
              'production_eligibility': False, 'specification_sha256': SPEC,
              'specification_witness': {'hash': SPEC, 'id': 'original-spec', 'witnessed_at': PRIOR,
                                         'readback_observed_at': PRIOR},
              'central_date': '2026-12-08', 'cutoff': PRIOR, 'generation_started_at': PRIOR,
              'generation_completed_at': PACK_COMPLETED, 'coverage': {'games_expected': 1},
              'forecasts': [{**event.target(), 'status': 'GENERATED_PENDING_INDEPENDENT_WITNESS', 'methods': methods}]}
    packet['packet_id'] = digest(packet)
    raw = canonical(packet)
    witness = {'hash': sha256(raw).hexdigest(), 'bytes': len(raw), 'scope': 'personal', 'id': 'other-storage-receipt',
               'witnessed_at': PACK_COMPLETED, 'readback_observed_at': READBACK, 'block_hashes': ['f' * 64]}
    return packet, raw, witness


def box_row(athlete, team, opponent, side, points, *, team_score, opponent_score, dnp=False):
    return {'athlete_id': athlete, 'team_id': team, 'opponent_team_id': opponent, 'home_away': side,
            'game_id': '101', 'season': '2027', 'season_type': '2', 'game_date_time': START, 'points': str(points),
            'team_score': str(team_score), 'opponent_team_score': str(opponent_score), 'did_not_play': str(dnp).lower()}


def attach_source(final, *, observed=FINAL):
    return {**final, 'source_attempt_id': observed, 'source_pack_ref': {'sha256': 'a' * 64},
            'source_observed_at': observed, 'source_captured_at': observed}


class GameResearchGradingTests(unittest.TestCase):
    def test_packet_identity_and_on_time_independent_witness(self):
        _, raw, witness = fixture_packet()
        args = {'expected_specification_sha256': SPEC, 'expected_packet_sha256': witness['hash']}
        self.assertEqual(set(authenticate_packet(raw, witness, **args)[1]), {'101'})
        with self.assertRaisesRegex(IntegrityError, 'byte/witness mismatch'):
            authenticate_packet(raw + b' ', witness, **args)
        with self.assertRaisesRegex(IntegrityError, 'pregame witness'):
            authenticate_packet(raw, {**witness, 'readback_observed_at': START}, **args)
        with self.assertRaisesRegex(IntegrityError, 'pregame witness'):
            authenticate_packet(raw, witness, verified_actual_starts={'101': PACK_COMPLETED}, **args)
        with self.assertRaisesRegex(IntegrityError, 'pregame witness'):
            authenticate_packet(raw, {**witness, 'readback_observed_at': START},
                                verified_actual_starts={'101': '2026-12-09T00:35:00Z'}, **args)
        with self.assertRaisesRegex(IntegrityError, 'clocks conflict'):
            authenticate_packet(raw, {**witness, 'witnessed_at': PRIOR}, **args)
        with self.assertRaisesRegex(IntegrityError, 'clocks conflict'):
            authenticate_packet(raw, witness, **args, readback_at=utc(PRIOR))

    def test_exact_final_and_pending_reconciliation(self):
        packet, _, _ = fixture_packet()
        entry = packet['forecasts'][0]
        schedule = game(pts=(110, 100), periods='5.0')
        home = box_row('1011', '1', '2', 'home', 110, team_score=110, opponent_score=100)
        away = box_row('1012', '2', '1', 'away', 100, team_score=100, opponent_score=110)
        dnp = box_row('1013', '1', '2', 'home', 0, team_score=110, opponent_score=100, dnp=True)
        self.assertEqual(final_for_event(entry, [schedule], [home, dnp, away]),
                         {'status': 'FINAL', 'home_score': 110, 'away_score': 100, 'overtime_periods': 1})
        self.assertEqual(final_for_event(entry, [schedule], [home])['status'], 'MISSING')
        self.assertEqual(final_for_event(entry, [game(status='STATUS_IN_PROGRESS')], [home])['status'], 'NONFINAL')
        self.assertEqual(final_for_event(entry, [game(status='STATUS_POSTPONED')], [])['status'], 'POSTPONED')
        self.assertEqual(final_for_event(entry, [game(status='STATUS_CANCELLED')], [])['status'], 'CANCELLED')
        self.assertEqual(final_for_event(entry, [game('101', '2026-12-09T01:00Z')], [])['status'], 'UNRESOLVED')
        with self.assertRaisesRegex(IntegrityError, 'both player point totals'):
            final_for_event(entry, [schedule], [home, {**away, 'points': '90'}])
        with self.assertRaisesRegex(IntegrityError, 'DNP contradicts points'):
            final_for_event(entry, [schedule], [home, {**dnp, 'points': '1'}, away])
        with self.assertRaisesRegex(IntegrityError, 'identity or score'):
            final_for_event(entry, [schedule], [{**home, 'home_away': 'away'}, away])
        with self.assertRaisesRegex(IntegrityError, 'teams, sides or season'):
            final_for_event(entry, [game(team_ids=('2', '1'))], [home, away])

    def test_error_signs_winner_and_no_control_scoring_error(self):
        packet, _, _ = fixture_packet()
        entry = packet['forecasts'][0]
        final = {'home_score': 98, 'away_score': 105, 'home_id': '1', 'away_id': '2'}
        self.assertEqual(grade_method(entry['methods'][0], final)['signed_errors'],
                         {'home': 13.0, 'away': -4.0, 'home_margin': 17.0, 'total_points': 9.0})
        self.assertEqual(grade_method(entry['methods'][0], final)['winner_result'], 'LOSS')
        self.assertEqual(grade_method(entry['methods'][-1], final)['winner_result'], 'ABSTAIN')
        self.assertNotIn('signed_errors', grade_method(entry['methods'][-1], final))

    def test_game_market_signed_home_spread_push_exact_total_and_original_clock(self):
        identity = dict(event_id='101', home_id='1', away_id='2', scheduled_start=START)
        market = {**identity, 'period': 'FULL_GAME', 'overtime': 'INCLUDED', 'observed_at': PRIOR,
                  'cutoff': PRIOR, 'home_spread': '-10', 'game_total': '210.00'}
        final = {**identity, 'home_score': 110, 'away_score': 100}
        self.assertEqual(game_market_results(market, final),
                         dict(home_spread='PUSH', away_spread='PUSH', total_over='PUSH', total_under='PUSH'))
        self.assertEqual(game_market_results({**market, 'home_spread': '-10.5', 'game_total': '209.5'}, final),
                         dict(home_spread='LOSS', away_spread='WIN', total_over='WIN', total_under='LOSS'))
        self.assertEqual(game_market_results({**market, 'home_spread': None, 'game_total': None}, final), {})
        with self.assertRaisesRegex(IntegrityError, 'outside its decision clock'):
            game_market_results({**market, 'observed_at': PACK_COMPLETED}, final)
        with self.assertRaisesRegex(IntegrityError, 'period or overtime'):
            game_market_results({**market, 'overtime': 'EXCLUDED'}, final)

    def test_pending_duplicate_interrupted_grade_and_traceable_correction(self):
        packet, raw, witness = fixture_packet()
        initial = attach_source({'status': 'FINAL', 'home_score': 110, 'away_score': 100, 'overtime_periods': 0})
        revision = attach_source({'status': 'FINAL', 'home_score': 98, 'away_score': 100, 'overtime_periods': 1},
                                 observed=CORRECTION)
        pending = attach_source({'status': 'NONFINAL', 'reason': 'publisher pre'})
        with tempfile.TemporaryDirectory() as root, \
             patch('multisport_lab.nba_game_research_grading._registered_attempt', return_value={}), \
             patch('multisport_lab.nba_game_research_grading.capture_result',
                   side_effect=[pending, initial, initial, initial, revision, initial,
                                {**initial, 'source_attempt_id': 'different-stale'}, revision]) as source:
            kwargs = dict(root=root, raw=raw, witness=witness, packet_sha256=witness['hash'], specification_sha256=SPEC,
                          event_id='101', archive=object(), source_attempt_id='x', registered_snapshot={})
            self.assertEqual(append_game_result(**kwargs)['status'], 'NONFINAL')
            self.assertEqual(list(Path(root).iterdir()), [])
            directory = Path(root) / packet['packet_id'] / '101'
            with patch('multisport_lab.nba_game_research_grading._grade_receipt', side_effect=OSError('interrupt')):
                with self.assertRaises(OSError):
                    append_game_result(**kwargs)
            first_final_bytes = (directory / 'final-001.json').read_bytes()
            restart = append_game_result(**kwargs)
            self.assertEqual((restart['new_outcomes'], restart['new_grades']), (0, 1))
            repeat = append_game_result(**kwargs)
            self.assertEqual((repeat['new_outcomes'], repeat['new_grades']), (0, 0))
            first_grade_bytes = (directory / 'grade-001.json').read_bytes()
            corrected = append_game_result(**kwargs)
            self.assertEqual((corrected['new_outcomes'], corrected['new_grades']), (1, 1))
            self.assertEqual(corrected['final']['previous_final_id'], restart['final']['final_id'])
            self.assertEqual(corrected['grade']['previous_grade_id'], restart['grade']['grade_id'])
            self.assertEqual((directory / 'final-001.json').read_bytes(), first_final_bytes)
            self.assertEqual((directory / 'grade-001.json').read_bytes(), first_grade_bytes)
            self.assertEqual(append_game_result(**kwargs)['final']['final_id'], restart['final']['final_id'])
            with self.assertRaisesRegex(IntegrityError, 'stale game correction'):
                append_game_result(**kwargs)
            self.assertEqual(append_game_result(**kwargs)['new_grades'], 0)
            self.assertEqual(source.call_count, 8)
