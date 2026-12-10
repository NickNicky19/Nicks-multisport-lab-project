"""Independent game research outcomes using already captured publisher sources."""

import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from io import StringIO
from pathlib import Path

from .integrity import IntegrityError, read_receipt, stamp, write_receipt
from .nba_game_research import Game, authenticate_packet, require, utc
from .sdv_production_common import check_seal, seal
from .sdv_production_forecasts import _bool, _count
from .sdv_production_runner import recover_source_pack, retained_lock, validate_attempt, validate_registry

FINAL_SCHEMA = 'nba-zero-fit-game-final-v1'
GRADE_SCHEMA = 'nba-zero-fit-game-grade-v1'
CORRECTION_DAYS = 7
MAX_GAME_VERSIONS = 8
RECEIPT_BYTES = 128 * 1024


def exact_rows(raw, maximum):
    require(type(raw) is bytes and 0 < len(raw) <= maximum, 'Game grading source bound exceeded')
    reader = csv.DictReader(StringIO(raw.decode('utf-8-sig'), newline=''))
    require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames), 'Ambiguous game grading CSV header')
    for row in reader:
        require(None not in row and all(value is not None for value in row.values()), 'Incomplete game source row')
        yield row


def final_for_event(entry, schedule_rows, box_rows):
    """Reconcile declared final score with participant points on both sides."""
    own = [row for row in schedule_rows if row['game_id'] == entry['event_id']]
    require(len(own) <= 1, 'Duplicate game final event identity')
    if not own:
        return {'status': 'MISSING', 'reason': 'EXACT_EVENT_NOT_IN_FINAL_SCHEDULE'}
    game = Game.from_schedule(own[0])
    require((game.home_id, game.away_id, game.season, game.season_type) ==
            (entry['home_id'], entry['away_id'], entry['season'], entry['season_type']), 'Final game teams, sides or season differ')
    if game.status == 'STATUS_POSTPONED':
        return {'status': 'POSTPONED', 'reason': 'PUBLISHER_POSTPONED'}
    if game.status in {'STATUS_CANCELLED', 'STATUS_CANCELED'}:
        return {'status': 'CANCELLED', 'reason': 'PUBLISHER_CANCELLED'}
    if not game.is_final:
        return {'status': 'NONFINAL', 'reason': game.status}
    if game.starts_at != utc(entry['scheduled_start']):
        return {'status': 'UNRESOLVED', 'reason': 'FINAL_START_DIFFERS_FROM_FROZEN_PREGAME_START'}
    scores = {game.home_id: game.home_score, game.away_id: game.away_score}
    seen, totals = set(), {key: 0 for key in scores}
    seen_teams = set()
    for row in box_rows:
        if row['game_id'] != game.event_id:
            continue
        athlete, team, opponent = (row[key] for key in ('athlete_id', 'team_id', 'opponent_team_id'))
        require(athlete.isdecimal() and int(athlete) > 0 and athlete not in seen and {team, opponent} == set(scores),
                'Duplicate or mismatched final athlete/team identity')
        side = 'home' if team == game.home_id else 'away'
        seen.add(athlete)
        seen_teams.add(team)
        require(row['home_away'] == side and row['season'] == game.season and row['season_type'] == game.season_type
                and utc(row['game_date_time']) == game.starts_at and _count(row['team_score']) == scores[team]
                and _count(row['opponent_team_score']) == scores[opponent], 'Final player boxscore game identity or score differs')
        points, dnp = _count(row['points']), _bool(row['did_not_play'])
        if dnp is None or (points is None and not dnp):
            return {'status': 'UNRESOLVED', 'reason': 'INCOMPLETE_PLAYER_PARTICIPATION_OR_POINTS'}
        if dnp:
            require(points in {0, None}, 'Game final DNP contradicts points')
            continue
        totals[team] += points
    if seen_teams != set(scores):
        return {'status': 'MISSING', 'reason': 'BOTH_FINAL_PLAYER_BOXSCORES_REQUIRED'}
    require(totals == scores, 'Final scores do not reconcile to both player point totals')
    return {'status': 'FINAL', 'home_score': game.home_score, 'away_score': game.away_score,
            'overtime_periods': game.overtime_periods}


def grade_method(original, final):
    actual = (final['home_score'], final['away_score'])
    winner = final['home_id'] if actual[0] > actual[1] else final['away_id']
    pick = original['predicted_winner']
    result = {'method': original['method'], 'predicted_winner': pick, 'actual_winner': winner,
              'winner_result': 'ABSTAIN' if pick is None else 'WIN' if pick == winner else 'LOSS'}
    if original['status'] == 'POINT_FORECAST':
        result['signed_errors'] = {'home': original['home_points'] - actual[0], 'away': original['away_points'] - actual[1],
                                   'home_margin': original['home_margin'] - (actual[0] - actual[1]),
                                   'total_points': original['total_points'] - sum(actual)}
    return result


def game_market_results(market, final):
    """Score exact already-admitted lines with actual full-game settlement terms.

    A market reference is supported only when both selection terms and the
    applicable final-score convention were independently reviewed. Producer
    output currently has no admitted market, so this scorer is offline only.
    """
    require(market['period'] == 'FULL_GAME' and market['overtime'] == 'INCLUDED',
            'Game market period or overtime does not match the final')
    require((market['event_id'], market['home_id'], market['away_id']) ==
            (final['event_id'], final['home_id'], final['away_id']), 'Game market identity differs')
    require(utc(market['observed_at']) <= utc(market['cutoff']) < utc(market['scheduled_start']),
            'Game market snapshot is outside its decision clock')
    require(utc(market['scheduled_start']) == utc(final['scheduled_start']), 'Game market start differs from original')

    def term(value):
        require(type(value) is str, 'Game line requires exact authored decimal text')
        try:
            result = Decimal(value)
        except InvalidOperation as error:
            raise IntegrityError('Invalid game line number') from error
        require(result.is_finite(), 'Non-finite game line')
        return result

    def grade(difference):
        return 'WIN' if difference > 0 else 'LOSS' if difference < 0 else 'PUSH'

    spread = market.get('home_spread')
    total = market.get('game_total')
    results = {}
    if spread is not None:
        adjusted_home = final['home_score'] - final['away_score'] + term(spread)
        results.update(home_spread=grade(adjusted_home), away_spread=grade(-adjusted_home))
    if total is not None:
        threshold = term(total)
        require(threshold > 0, 'Game total must be positive')
        difference = final['home_score'] + final['away_score'] - threshold
        results.update(total_over=grade(difference), total_under=grade(-difference))
    return results


def capture_result(entry, *, archive, source_attempt):
    validate_attempt(source_attempt)
    require(source_attempt['phase'] == 'FINAL' and source_attempt['status'] == 'CAPTURED',
            'Game research grading requires an already captured authorized native final pack')
    ref = source_attempt['source_pack_ref']
    pack, items = recover_source_pack(ref, archive)
    require(set(items) == {'schedule', 'boxscore'} and source_attempt['used_gets'] == len(pack['requests'])
            and source_attempt['started_at'] <= pack['requests'][0]['retrieval_started_at'],
            'Final request receipts disagree with the registered native source attempt')
    starts = utc(entry['scheduled_start'])
    metadata = {role: data[1] for role, data in items.items()}
    source_clock = max(utc(item['retrieved_at']) for item in metadata.values())
    deadline = starts + timedelta(days=CORRECTION_DAYS)
    require(starts <= source_clock <= utc(pack['captured_at']) <= deadline
            and all(utc(item['retrieved_at']) <= deadline for item in metadata.values()), 'Game final outside source timing limit')
    result = final_for_event(entry, exact_rows(items['schedule'][0], 8 * 1024 * 1024),
                            exact_rows(items['boxscore'][0], 64 * 1024 * 1024))
    if result['status'] == 'FINAL':
        require(all(starts <= utc(item['publisher_updated_at']) <= utc(item['retrieved_at']) for item in metadata.values()),
                'Publisher final asset predates original scheduled start')
    return {**result, 'source_attempt_id': source_attempt['attempt_id'], 'source_pack_ref': ref,
            'source_observed_at': stamp(source_clock), 'source_captured_at': pack['captured_at']}


def _registered_attempt(registry, attempt_id, archive, attempt_chapter_ref=None):
    validate_registry(registry)
    matches = [attempt for attempt in registry['attempts'] if attempt['attempt_id'] == attempt_id]
    if not matches and attempt_chapter_ref is not None:
        require(attempt_chapter_ref in registry['archived_attempts'], 'Final attempt chapter has no native registry link')
        chapter = archive.get_json(attempt_chapter_ref)
        require(type(chapter) is dict and set(chapter) == {'schema_version', 'attempts'}
                and chapter['schema_version'] == 'nba-sdv-production-attempt-archive-v1'
                and type(chapter['attempts']) is list and len(chapter['attempts']) <= 512,
                'Invalid original final capture archive chapter')
        matches.extend(validate_attempt(attempt) for attempt in chapter['attempts'] if attempt['attempt_id'] == attempt_id)
    require(len(matches) == 1, 'Exact final attempt absent from the supplied native registry snapshot')
    return matches[0]


def _read_revisions(directory, entry, packet_id):
    results = []
    for candidate in sorted(directory.glob('final-*.json')):
        previous = results[-1] if results else None
        result = read_receipt(candidate, max_bytes=RECEIPT_BYTES)
        require(result['schema_version'] == FINAL_SCHEMA and result['packet_id'] == packet_id
                and result['event_id'] == entry['event_id'] and result['home_id'] == entry['home_id']
                and result['away_id'] == entry['away_id'] and result['status'] == 'FINAL'
                and result['revision'] == len(results) + 1 and candidate.name == f'final-{len(results)+1:03}.json'
                and result['previous_final_id'] == (previous['final_id'] if previous else None)
                and type(result['home_score']) is int and type(result['away_score']) is int
                and 0 < min(result['home_score'], result['away_score']) and result['home_score'] != result['away_score']
                and type(result['overtime_periods']) is int and 0 <= result['overtime_periods'] <= 36
                and utc(entry['scheduled_start']) <= utc(result['source_observed_at']) <= utc(result['source_captured_at'])
                <= utc(result['normalized_at']) <= datetime.now(timezone.utc), 'Invalid retained game final chain')
        check_seal(result, 'final_id')
        require(previous is None or utc(result['source_observed_at']) > utc(previous['source_observed_at']),
                'Game correction requires a later original publisher capture')
        results.append(result)
    require(len(results) <= MAX_GAME_VERSIONS, 'Private research revision budget exceeded')
    return results


def _grade_receipt(directory, final, entry, previous_grade=None):
    grade_path = directory / f"grade-{final['revision']:03}.json"
    grade = seal({'schema_version': GRADE_SCHEMA, 'event_id': final['event_id'], 'packet_id': final['packet_id'],
                  'final_id': final['final_id'], 'previous_grade_id': previous_grade['grade_id'] if previous_grade else None,
                  'revision': final['revision'], 'graded_at': stamp(datetime.now(timezone.utc)),
                  'status': 'SCORED', 'methods': [grade_method(method, final) for method in entry['methods']
                                                 if method['status'] != 'UNAVAILABLE'],
                  'financial_settlement': 'NOT_EVALUATED', 'qualification': 'UNAVAILABLE'}, 'grade_id')
    if grade_path.exists():
        kept = read_receipt(grade_path, max_bytes=RECEIPT_BYTES)
        check_seal(kept, 'grade_id')
        require(utc(final['normalized_at']) <= utc(kept['graded_at']) <= utc(grade['graded_at'])
                and all(kept[key] == grade[key] for key in grade if key not in {'graded_at', 'grade_id'}),
                'Stored game grade disagrees with original forecast/final')
        return kept, False
    return grade, write_receipt(grade_path, grade, max_bytes=RECEIPT_BYTES)


def append_game_result(root, *, raw, witness, packet_sha256, specification_sha256, event_id, archive,
                       source_attempt_id, registered_snapshot, attempt_chapter_ref=None, verified_actual_starts=None):
    """Replay retained authorized source bytes and append with historical predecessor IDs.

    This is an offline, separate pilot writer. It neither fetches basketball data
    nor changes production receipts. No automatic recurring task is installed.
    """
    packet, entries = authenticate_packet(raw, witness, expected_specification_sha256=specification_sha256,
                                          expected_packet_sha256=packet_sha256, verified_actual_starts=verified_actual_starts)
    require(event_id in entries and entries[event_id]['methods'], 'No qualifying original game forecast')
    entry = entries[event_id]
    source_attempt = _registered_attempt(registered_snapshot, source_attempt_id, archive, attempt_chapter_ref)
    observed = capture_result(entry, archive=archive, source_attempt=source_attempt)
    if observed['status'] != 'FINAL':
        return {'status': observed['status'], 'new_outcomes': 0, 'new_grades': 0, 'observation': observed}
    require(event_id.isdecimal() and int(event_id) > 0, 'Invalid research event directory identifier')
    directory = Path(root) / packet['packet_id'] / event_id
    with retained_lock(directory):
        history = _read_revisions(directory, entry, packet['packet_id'])
        grades, previous_grade, new_grades = {}, None, 0
        for final in history:
            previous_grade, created = _grade_receipt(directory, final, entry, previous_grade)
            grades[final['final_id']] = previous_grade
            new_grades += created
        previous = history[-1] if history else None
        equivalent = ('home_score', 'away_score', 'overtime_periods')
        same_source = next((final for final in history if final['source_attempt_id'] == observed['source_attempt_id']), None)
        if same_source is not None:
            require(all(same_source[key] == observed[key] for key in (*equivalent, 'source_pack_ref', 'source_observed_at')),
                    'Previously graded final attempt conflicts with its original receipt')
            return {'status': 'UNCHANGED', 'new_outcomes': 0, 'new_grades': new_grades,
                    'final': same_source, 'grade': grades[same_source['final_id']]}
        if previous and all(previous[key] == observed[key] for key in equivalent):
            return {'status': 'UNCHANGED', 'new_outcomes': 0, 'new_grades': new_grades,
                    'final': previous, 'grade': previous_grade}
        if previous:
            require(utc(previous['source_observed_at']) < utc(observed['source_observed_at']),
                    'Conflicting same-time or stale game correction')
        revision = len(history) + 1
        require(revision <= MAX_GAME_VERSIONS, 'Private research revision budget exhausted')
        final = seal({'schema_version': FINAL_SCHEMA, **observed, 'revision': revision,
                      'normalized_at': stamp(datetime.now(timezone.utc)), 'packet_id': packet['packet_id'],
                      'event_id': event_id, 'home_id': entry['home_id'], 'away_id': entry['away_id'],
                      'reason': 'FIRST_VERIFIED_FINAL' if previous is None else 'PUBLISHER_FINAL_SCORE_OR_PERIOD_REVISION',
                      'previous_final_id': previous['final_id'] if previous else None}, 'final_id')
        require(utc(final['source_observed_at']) <= utc(final['normalized_at']), 'Game final observation is future-dated')
        written = write_receipt(directory / f'final-{revision:03}.json', final, max_bytes=RECEIPT_BYTES)
        grade, created = _grade_receipt(directory, final, entry, previous_grade)
        return {'status': 'APPENDED', 'new_outcomes': int(written), 'new_grades': new_grades + created,
                'final': final, 'grade': grade}
