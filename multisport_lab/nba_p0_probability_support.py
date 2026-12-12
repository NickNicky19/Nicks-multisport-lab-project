"""One inactive, unfitted challenger for P0's finite joint support."""

from __future__ import annotations

from collections import Counter
from math import fsum

from .baseline import ForecastTarget, HistoricalAppearance, WeightedOutcome
from .integrity import IntegrityError

VERSION = "nba-p0-joint-support-candidate-v1"
LEAGUE_FRACTION = 0.05


def candidate_support(history: list[HistoricalAppearance], target: ForecastTarget) -> tuple[WeightedOutcome, ...]:
    """Mix the original personal empirical law with a fixed earlier-only league law.

    History is already admitted by the caller. Eligibility is checked again
    using the unchanged original target-date freeze. The caller does not pass
    a configurable mixture weight or the observed target outcome.
    """
    seen = set()
    eligible = []
    for appearance in history:
        if appearance.id_namespace != target.id_namespace or appearance.event_id == target.event_id:
            continue
        if not (appearance.event_start < target.history_freeze
                and appearance.outcome_available_at <= target.history_freeze):
            continue
        key = appearance.event_id, appearance.player_id
        if key in seen:
            raise IntegrityError("Joint-support history repeats a player-game")
        seen.add(key)
        eligible.append(appearance)
    personal_count = sum(row.player_id == target.player_id for row in eligible)
    if not personal_count:
        raise IntegrityError("Original P0 has no earlier personal support")
    personal = (1 - LEAGUE_FRACTION) / personal_count
    league = LEAGUE_FRACTION / len(eligible)
    support = tuple(WeightedOutcome(row.event_id, row.player_id, row.primitive_line(),
                                    league + (personal if row.player_id == target.player_id else 0.0))
                    for row in sorted(eligible, key=lambda row: (row.event_start, row.event_id, row.player_id)))
    if abs(fsum(atom.weight for atom in support) - 1.0) > 1e-12:
        raise IntegrityError("Joint-support weights do not sum to one")
    return support


def league_prevalence(history: list[HistoricalAppearance]) -> dict[str, float]:
    """Score one already admitted earlier panel's DD and TD prevalence."""
    if not history:
        raise IntegrityError("Earlier prevalence requires observed appearances")
    counts = Counter()
    for appearance in history:
        values = appearance.primitive_line().market_values()
        counts.update({key: values[key] for key in ("DD", "TD")})
    return {key: counts[key] / len(history) for key in ("DD", "TD")}
