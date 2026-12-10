"""Fixed zero-fit NBA game references with causal input and identity checks."""

from collections import defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from pathlib import Path
from zoneinfo import ZoneInfo

from multisport_lab.integrity import IntegrityError, stamp


VERSION = 'nba-game-zero-fit-v1'
CENTRAL = ZoneInfo('America/Chicago')
MAX_SCHEDULE_BYTES = 8 * 1024 * 1024
MAX_TEAM_BOX_BYTES = 512 * 1024
POINT_MODELS = ('G0', 'G1', 'G2')
CONTROL_MODELS = ('HOME', 'PRIOR_WIN_PCT')


def require(condition, message):
    if not condition:
        raise IntegrityError(message)


def utc(value):
    try:
        parsed = datetime.fromisoformat(value)
    except (ValueError, TypeError) as error:
        raise IntegrityError('Malformed NBA event clock') from error
    require(parsed.tzinfo is not None, 'NBA event clock requires a UTC offset')
    return parsed.astimezone(timezone.utc)


def count(value, name, *, maximum=300):
    try:
        number = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as error:
        raise IntegrityError(f'Malformed NBA count {name}') from error
    require(number.is_finite() and 0 <= number <= maximum and number == number.to_integral_value(),
            f'Invalid NBA count {name}')
    return int(number)


def source_rows(path, *, max_bytes, sha):
    with Path(path).open('rb') as handle:
        raw = handle.read(max_bytes + 1)
    require(0 < len(raw) <= max_bytes and sha256(raw).hexdigest() == sha,
            'NBA game source bytes differ from the frozen asset')
    reader = csv.DictReader(StringIO(raw.decode('utf-8-sig'), newline=''))
    require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames), 'Ambiguous NBA source fields')
    for row in reader:
        require(None not in row and all(value is not None for value in row.values()), 'Incomplete NBA source row')
        yield row


@dataclass(frozen=True)
class Game:
    event_id: str
    starts_at: datetime
    season: str
    season_type: str
    home_id: str
    away_id: str
    home_name: str
    away_name: str
    status: str
    is_final: bool
    home_score: int | None
    away_score: int | None
    overtime_periods: int | None

    @classmethod
    def from_schedule(cls, row):
        starts = utc(row['date'])
        event_id, home_id, away_id = (row[field] for field in ('game_id', 'home_id', 'away_id'))
        require(starts == utc(row['start_date']) == utc(row['game_date_time']), 'Conflicting schedule clocks')
        require(event_id == row['id'] and all(value.isdecimal() and int(value) > 0
                for value in (event_id, home_id, away_id)) and home_id != away_id, 'Conflicting NBA game or team identity')
        require(row['home_display_name'] and row['away_display_name'], 'Missing NBA team display identity')
        status = row['status_type_name']
        final = status == 'STATUS_FINAL'
        require(final == (row['status_type_completed'] == 'true'), 'Conflicting NBA final status')
        if final:
            require(row['status_type_state'] == 'post', 'Completed NBA final must be postgame')
            periods = count(row['status_period'], 'periods', maximum=40)
            regular_periods = count(row['format_regulation_periods'], 'regulation periods', maximum=4)
            require(regular_periods == 4 and periods >= regular_periods, 'Unknown NBA game duration')
            scores = [count(row[f'{side}_score'], f'{side} score') for side in ('home', 'away')]
            require(scores[0] != scores[1] and min(scores) > 0, 'Invalid NBA final score')
            require((row['home_winner'], row['away_winner']) == (('true', 'false') if scores[0] > scores[1]
                    else ('false', 'true')), 'NBA final score and winning team disagree')
        else:
            scores, periods, regular_periods = (None, None), None, None
        return cls(event_id, starts, row['season'], row['season_type'], home_id, away_id,
                   row['home_display_name'], row['away_display_name'], status, final,
                   scores[0], scores[1], periods - regular_periods if final else None)

    def target(self):
        return {'event_id': self.event_id, 'season': self.season, 'season_type': self.season_type,
                'scheduled_start': stamp(self.starts_at), 'central_start': self.starts_at.astimezone(CENTRAL).isoformat(),
                'home_id': self.home_id, 'away_id': self.away_id, 'home_name': self.home_name,
                'away_name': self.away_name, 'schedule_status': self.status}


def schedule_population(rows, *, central_date, cutoff, season='2027', season_type='2'):
    eligible, earlier, unique = {}, {}, set()
    for row in rows:
        if (row['season'], row['season_type']) != (season, season_type):
            continue
        game = Game.from_schedule(row)
        require(game.event_id not in unique, 'Duplicate regular-season NBA event')
        unique.add(game.event_id)
        day = game.starts_at.astimezone(CENTRAL).date()
        if day == central_date:
            require(row['time_valid'] == 'true', 'NBA slate event has invalid scheduled time')
            if game.status == 'STATUS_SCHEDULED':
                require(row['status_type_state'] == 'pre', 'NBA slate event has conflicting pregame state')
            eligible[game.event_id] = game
        elif day < central_date and game.starts_at < cutoff and game.is_final:
            earlier[game.event_id] = game
    return eligible, earlier


def paired_possessions(rows, earlier):
    by_event = defaultdict(dict)
    for row in rows:
        event_id = row['game_id']
        if event_id not in earlier:
            continue
        game = earlier[event_id]
        side = row['team_home_away']
        require(side in {'home', 'away'}, f'Unknown team-box side for {event_id}')
        opponent = 'away' if side == 'home' else 'home'
        require(row['team_id'] == getattr(game, f'{side}_id')
                and row['opponent_team_id'] == getattr(game, f'{opponent}_id')
                and row['season'] == game.season and row['season_type'] == game.season_type
                and utc(row['game_date_time']) == game.starts_at,
                f'Team-box identity disagreement for {event_id}')
        require(count(row['team_score'], 'team score') == getattr(game, f'{side}_score')
                and count(row['opponent_team_score'], 'opponent score') == getattr(game, f'{opponent}_score'),
                f'Team-box score disagreement for {event_id}')
        require(side not in by_event[event_id], f'Duplicate team-box side for {event_id}')
        by_event[event_id][side] = (count(row['field_goals_attempted'], 'FGA')
                                   + Fraction(11, 25) * count(row['free_throws_attempted'], 'FTA')
                                   - count(row['offensive_rebounds'], 'OREB')
                                   + count(row['total_turnovers'], 'total turnovers'))
    matched, exclusions = {}, {}
    for event_id in earlier:
        pair = by_event[event_id]
        if len(pair) != 2:
            exclusions[event_id] = 'MISSING_TEAM_BOX_SIDE'
            continue
        home, away = pair['home'], pair['away']
        if not (40 <= home <= 180 and 40 <= away <= 180 and abs(home - away) <= 12):
            exclusions[event_id] = 'POSSESSION_ESTIMATES_DISAGREE_OR_OUT_OF_RANGE'
            continue
        matched[event_id] = (home + away) / 2
    return matched, exclusions


def lined_history(earlier):
    teams = defaultdict(list)
    for game in sorted(earlier.values(), key=lambda game: (game.starts_at, game.event_id)):
        teams[game.home_id].append((game, game.home_score, game.away_score))
        teams[game.away_id].append((game, game.away_score, game.home_score))
    return teams


def mean(values):
    return sum(values) / len(values)


def average_scores(home, away):
    home_points = (mean([Fraction(scores) for _, scores, _ in home])
                   + mean([Fraction(allowed) for _, _, allowed in away])) / 2
    away_points = (mean([Fraction(scores) for _, scores, _ in away])
                   + mean([Fraction(allowed) for _, _, allowed in home])) / 2
    return home_points, away_points


def efficiency(history, possessions):
    valid = [(game, scored, allowed) for game, scored, allowed in history if game.event_id in possessions]
    if not valid:
        return None
    played = sum(possessions[game.event_id] for game, _, _ in valid)
    pace = mean([possessions[game.event_id] * Fraction(48, 48 + 5 * game.overtime_periods) for game, _, _ in valid])
    offense = 100 * sum(scored for _, scored, _ in valid) / played
    defense = 100 * sum(allowed for _, _, allowed in valid) / played
    return offense, defense, pace, len(valid)


def score_forecast(game, method, points=None, *, home_games, away_games, reason=None, extra=None):
    if points is None:
        return {'method': method, 'status': 'UNAVAILABLE', 'reason': reason}
    home, away = points
    winner = game.home_id if home > away else game.away_id if away > home else None
    return {'method': method, 'status': 'POINT_FORECAST', 'home_points': float(home), 'away_points': float(away),
            'home_margin': float(home - away), 'total_points': float(home + away), 'predicted_winner': winner,
            'winner_abstention': winner is None, 'home_win_probability': None, 'blowout_probability': None,
            'probability_reason': 'POINT_MODEL_HAS_NO_REGISTERED_PREDICTIVE_DISTRIBUTION',
            'home_history_games': home_games, 'away_history_games': away_games, **(extra or {})}


def game_predictions(game, *, history, possessions, league_efficiency):
    home, away = history[game.home_id], history[game.away_id]
    counts = {'home_games': len(home), 'away_games': len(away)}
    g0 = average_scores(home, away) if home and away else None
    g2 = None
    if len(home) >= 10 and len(away) >= 10:
        recent = average_scores(home[-10:], away[-10:])
        g2 = tuple((season + last_ten) / 2 for season, last_ten in zip(g0, recent))
    home_eff, away_eff = efficiency(home, possessions), efficiency(away, possessions)
    if home_eff and away_eff and league_efficiency:
        expected_possessions = (home_eff[2] + away_eff[2]) / 2
        g1 = (expected_possessions * home_eff[0] * away_eff[1] / (100 * league_efficiency),
              expected_possessions * away_eff[0] * home_eff[1] / (100 * league_efficiency))
        g1_card = score_forecast(game, 'G1', g1, home_games=home_eff[3], away_games=away_eff[3],
                                 extra={'expected_possessions': float(expected_possessions),
                                        'league_points_per_100_possessions': float(league_efficiency)})
    else:
        g1_card = score_forecast(game, 'G1', **counts, reason='MISSING_VALID_POSSESSION_HISTORY')
    win_rates = [Fraction(sum(scored > allowed for _, scored, allowed in games), len(games)) if games else None
                 for games in (home, away)]
    win_pick = None
    if None not in win_rates and win_rates[0] != win_rates[1]:
        win_pick = game.home_id if win_rates[0] > win_rates[1] else game.away_id
    return [score_forecast(game, 'G0', g0, **counts, reason='MISSING_EARLIER_TEAM_HISTORY'),
            g1_card,
            score_forecast(game, 'G2', g2, **counts, reason='FEWER_THAN_TEN_EARLIER_GAMES',
                           extra={'recent_history_games_per_team': 10}),
            {'method': 'G3', 'status': 'UNAVAILABLE', 'reason': 'NO_ADMITTED_CONTEMPORANEOUS_MARKET'},
            {'method': 'HOME', 'status': 'WINNER_REFERENCE', 'predicted_winner': game.home_id},
            {'method': 'PRIOR_WIN_PCT', 'status': ('WINNER_REFERENCE' if None not in win_rates else 'UNAVAILABLE'),
             'predicted_winner': win_pick, 'winner_abstention': win_pick is None,
             'earlier_win_rate_home': float(win_rates[0]) if win_rates[0] is not None else None,
             'earlier_win_rate_away': float(win_rates[1]) if win_rates[1] is not None else None}]


def run_slate(events, earlier, possessions, *, expected_events, cutoff, verify_at):
    require(cutoff <= verify_at and set(events) == set(expected_events), 'Frozen NBA event inventory differs from source')
    history = lined_history(earlier)
    league = (100 * sum(earlier[event].home_score + earlier[event].away_score for event in possessions)
              / (2 * sum(possessions.values()))) if possessions else None
    results = []
    for game in sorted(events.values(), key=lambda game: (game.starts_at, game.event_id)):
        require(game.target() == expected_events[game.event_id], 'Frozen NBA matchup or start changed')
        if game.status != 'STATUS_SCHEDULED' or verify_at >= game.starts_at:
            results.append({**game.target(), 'status': 'EXCLUDED', 'reason': 'STATUS_NOT_PREGAME_OR_PAST_SCHEDULED_START',
                            'methods': []})
            continue
        results.append({**game.target(), 'status': 'GENERATED_PENDING_INDEPENDENT_WITNESS',
                        'methods': game_predictions(game, history=history, possessions=possessions,
                                                    league_efficiency=league)})
    return results


def authenticate_packet(raw, witness, *, expected_specification_sha256, expected_packet_sha256,
                        readback_at=None, verified_actual_starts=None):
    """Bind original bytes to the independently recovered private timing receipt.

    The caller supplies the verified external receipt. This content verifier
    cannot establish that a local copy of a receipt came from that service.
    Optional actual-start clocks must already be verified by the caller. Their
    sole effect is to reject forecasts whose witness was too late.
    """
    from math import isclose, isfinite
    from .integrity import _decode, digest

    hashed = sha256(raw).hexdigest()
    require(0 < len(raw) <= 512 * 1024 and hashed == expected_packet_sha256 == witness['hash']
            and len(raw) == witness['bytes'] and witness['scope'] == 'personal', 'Game packet byte/witness mismatch')
    packet = _decode(raw)
    require(packet['schema_version'] == 'nba-game-research-private-packet-v1'
            and packet['formula_version'] == VERSION and packet['production_eligibility'] is False
            and packet['evidence_lane'] == 'ONE_TIME_PROSPECTIVE_RESEARCH_PENDING_INDEPENDENT_PACKET_WITNESS'
            and packet['packet_id'] == digest({key: value for key, value in packet.items() if key != 'packet_id'})
            and packet['specification_sha256'] == expected_specification_sha256 == packet['specification_witness']['hash'],
            'Game packet seal, lane or predeclared specification mismatch')
    require(witness['id'] and len(witness['block_hashes']) >= 1 and all(len(value) == 64 for value in witness['block_hashes']),
            'Independent game packet witness identity unavailable')
    require(packet['specification_witness']['id'] != witness['id'], 'Specification and forecast witnesses must be distinct')
    completed = utc(packet['generation_completed_at'])
    observed = utc(witness['readback_observed_at'].replace(' UTC', '+00:00'))
    spec = packet['specification_witness']
    cutoff = utc(packet['cutoff'])
    now = datetime.now(timezone.utc) if readback_at is None else readback_at
    require(utc(spec['witnessed_at']) <= utc(spec['readback_observed_at'].replace(' UTC', '+00:00'))
            <= cutoff <= utc(packet['generation_started_at']) <= completed <= utc(witness['witnessed_at'])
            <= observed <= now, 'Game specification, generation or witness clocks conflict')
    entries = {}
    for event in packet['forecasts']:
        event_id = event['event_id']
        require(event_id not in entries and event['home_id'] != event['away_id'] and event['season_type'] == '2',
                'Duplicated or invalid game forecast identity')
        start = utc(event['scheduled_start'])
        require(start == utc(event['central_start']) and start.astimezone(CENTRAL).date().isoformat() == packet['central_date'],
                'Game forecast Central and UTC dates differ')
        methods = event['methods']
        entries[event_id] = event
        if not methods:
            require(event['status'] == 'EXCLUDED' and event['reason'], 'Missing forecast requires explicit exclusion')
            continue
        actual_start = (verified_actual_starts or {}).get(event_id)
        eligible_through = min(start, utc(actual_start)) if actual_start is not None else start
        require(event['status'] == 'GENERATED_PENDING_INDEPENDENT_WITNESS' and event['schedule_status'] == 'STATUS_SCHEDULED'
                and observed < eligible_through, 'Game score forecast lacked pregame witness readback')
        require(len(methods) == 6 and {row['method'] for row in methods} == {*POINT_MODELS, *CONTROL_MODELS, 'G3'},
                'Wrong game method inventory')
        for method in methods:
            key = method['method']
            status = method['status']
            if status == 'UNAVAILABLE':
                require(key != 'HOME' and ('reason' in method or key == 'PRIOR_WIN_PCT'), 'Unavailable game method lacks reason')
                continue
            pick = method['predicted_winner']
            require(pick in {None, event['home_id'], event['away_id']}, 'Invalid game winner identity')
            if key in POINT_MODELS:
                home, away = method['home_points'], method['away_points']
                require(status == 'POINT_FORECAST' and all(type(value) in {float, int} and isfinite(value) and value > 0
                        for value in (home, away)) and isclose(method['home_margin'], home - away, abs_tol=1e-9)
                        and isclose(method['total_points'], home + away, abs_tol=1e-9)
                        and pick == (event['home_id'] if method['home_margin'] > 0
                                     else event['away_id'] if method['home_margin'] < 0 else None)
                        and method['winner_abstention'] == (pick is None) and method['home_win_probability'] is None
                        and method['blowout_probability'] is None, 'Inconsistent game scores, margin, winner or unsupported probability')
            else:
                require(key in CONTROL_MODELS and status == 'WINNER_REFERENCE', 'Unknown game winner reference')
                if key == 'HOME':
                    require(pick == event['home_id'], 'Always-home winner reference disagrees')
    require(len(entries) == packet['coverage']['games_expected'], 'Game packet population differs')
    return packet, entries
