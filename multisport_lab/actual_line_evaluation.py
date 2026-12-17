"""Offline actual-threshold research; no capture, issuance or venue settlement.

Inputs remain immutable. Original production records use their existing strict
publication validators. A line's rights, identity and availability evidence must
be admitted separately; this module cannot confer those rights by hashing it.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import timedelta
from decimal import Decimal, InvalidOperation
import hashlib
import math
from pathlib import Path
import random
import re

from .baseline import HistoricalAppearance, MARKETS, discrete_crps
from .integrity import IntegrityError, canonical, digest, utc


SCHEMA = "nba-actual-line-evaluation-v1"
PROTOCOL_SHA256 = "21b94ac2a441dd1b2ddbc841d89f4afafafbba53e7addc5d768ac9921ac667fc"
PROTOCOL_PATH = Path(__file__).resolve().parents[1] / "docs/NBA_ACTUAL_LINE_VALIDATION_001.md"
STRICT = "HISTORICAL_ACTUAL_LINE_COMPARISON"
WEAK = "RETROSPECTIVE_WEAK_EVIDENCE_DIAGNOSTIC"
MAX_LINES = 100_000
MAX_RECORDS = 100_000
IDENTITY_FIELDS = ("league", "event_namespace", "event_id", "player_namespace",
                   "player_id", "team_namespace", "team_id", "opponent_id", "event_start")
PERIODS = {"FULL_GAME", "FIRST_HALF", "FIRST_QUARTER"}
UNSCORED = {"DNP", "MISSING", "POSTPONED", "CANCELLED", "NONFINAL", "UNRESOLVED"}


def require(ok, message):
    if not ok:
        raise IntegrityError(message)


def _sha(value):
    require(type(value) is str and re.fullmatch(r"[a-f0-9]{64}", value) is not None,
            "Expected an exact SHA-256 evidence reference")
    return value


def _clock(value):
    require(type(value) is str and value.endswith("Z"), "Expected an explicit UTC evidence clock")
    try:
        return utc(value)
    except (TypeError, ValueError) as exc:
        raise IntegrityError("Invalid actual-line evidence clock") from exc


def threshold(value):
    """Keep decimal threshold meaning; never round through binary floating point."""
    require(type(value) in (str, Decimal, int) and type(value) is not bool,
            "Threshold requires exact decimal text, Decimal or an integer")
    require(0 < len(str(value)) <= 64, "Threshold exceeds the exact-value input bound")
    try:
        answer = Decimal(value)
    except (InvalidOperation, ValueError) as exc:
        raise IntegrityError("Invalid exact threshold") from exc
    require(answer.is_finite() and answer >= 0, "Threshold must be finite and nonnegative")
    return answer


def validate_pmf(pmf):
    require(type(pmf) is list and 1 <= len(pmf) <= 1025, "Unsupported count PMF size")
    answer = {}
    previous = -1
    for atom in pmf:
        require(type(atom) is dict and set(atom) == {"value", "probability"}, "Invalid PMF atom")
        value, raw = atom["value"], atom["probability"]
        require(type(value) is int and previous < value <= 1024, "PMF support must be sorted unique counts")
        require(type(raw) in (int, float, str) and type(raw) is not bool, "Invalid PMF probability")
        try:
            probability = float(raw)
        except (TypeError, ValueError, OverflowError) as exc:
            raise IntegrityError("Invalid PMF probability") from exc
        require(math.isfinite(probability) and 0 < probability <= 1, "Invalid PMF probability")
        answer[value] = probability
        previous = value
    require(math.isclose(math.fsum(answer.values()), 1, rel_tol=0, abs_tol=1e-12),
            "Original PMF mass must sum to one; never renormalized")
    return answer


def threshold_probabilities(pmf, line):
    values = validate_pmf(pmf)
    line = threshold(line)
    return {"below": math.fsum(p for value, p in values.items() if Decimal(value) < line),
            "equal": math.fsum(p for value, p in values.items() if Decimal(value) == line),
            "above": math.fsum(p for value, p in values.items() if Decimal(value) > line)}


def _log_score(probability):
    return {"log_loss": -math.log(probability) if probability > 0 else None,
            "log_loss_status": "FINITE" if probability > 0 else "ZERO_SUPPORT_INFINITE_LOSS"}


def _binary(probability, target):
    require(type(target) is int and target in (0, 1), "Binary target must be zero or one")
    require(type(probability) in (int, float) and math.isfinite(probability) and 0 <= probability <= 1,
            "Invalid binary probability")
    mass = probability if target else 1 - probability
    return {"probability": probability, "target": target, "brier": (probability-target)**2,
            **_log_score(mass)}


def score_threshold(pmf, line, observed=None, *, status="APPEARED", offered_directions=()):
    """Score exact original probabilities; mathematical sides need not be offers."""
    require(status == "APPEARED" or status in UNSCORED, "Unsupported outcome state")
    require(type(offered_directions) in (tuple, list) and all(type(side) is str for side in offered_directions)
            and len(set(offered_directions)) == len(offered_directions)
            and set(offered_directions) <= {"OVER", "UNDER"}, "Invalid offered directions")
    values = validate_pmf(pmf)
    line = threshold(line)
    probabilities = threshold_probabilities(pmf, line)
    mean = math.fsum(value*p for value, p in values.items())
    result = {"threshold": str(line), "probabilities": probabilities,
              "mean": mean, "status": status, "observed": observed,
              "numerical": None, "three_way": None, "sides": {},
              "financial_settlement": "UNAVAILABLE", "selection_qualification": "UNAVAILABLE"}
    if status != "APPEARED":
        require(observed is None, "DNP/missing/nonfinal must not be converted to zero")
        result["score_status"] = "DNP_NOT_SCORED" if status == "DNP" else "PENDING_OR_UNRESOLVED"
        return result
    require(type(observed) is int and observed >= 0, "Appeared outcome must be an actual nonnegative count")
    classification = "below" if Decimal(observed) < line else "above" if Decimal(observed) > line else "equal"
    result.update(score_status="SCORED", classification=classification)
    result["numerical"] = {"mean_absolute_error": abs(mean-observed),
                           "discrete_crps": discrete_crps(values, observed),
                           "observed_probability": values.get(observed, 0),
                           **_log_score(values.get(observed, 0))}
    result["three_way"] = {"brier": math.fsum((p-int(label == classification))**2
                                              for label, p in probabilities.items()),
                           "brier_definition": "SUM_SQUARED_ERRORS_BELOW_EQUAL_ABOVE",
                           **_log_score(probabilities[classification])}
    decisive_mass = probabilities["below"] + probabilities["above"]
    for side, winning_label in (("OVER", "above"), ("UNDER", "below")):
        win = probabilities[winning_label]
        lose = probabilities["below" if side == "OVER" else "above"]
        decisive = None
        if classification != "equal" and decisive_mass > 0:
            decisive = _binary(win/decisive_mass, int(classification == winning_label))
        result["sides"][side] = {"offered_direction_evidenced": side in offered_directions,
                                  "p_win": win, "p_equality": probabilities["equal"], "p_loss": lose,
                                  "decisive": decisive,
                                  "decisive_status": "TIE_EXCLUDED" if classification == "equal" else
                                      "ZERO_DECISIVE_SUPPORT" if decisive_mass == 0 else "SCORED",
                                  "neutral_decisive": None if classification == "equal" else
                                      _binary(.5, int(classification == winning_label))}
    return result


def no_vig_prices(over, under):
    """Require simultaneous matching side prices; this never supplies settlement."""
    identity = {"platform", "product", "event_id", "player_id", "team_id", "opponent_id",
                "category", "period", "overtime", "threshold", "variant", "observed_at",
                "source_snapshot_sha256"}
    for record, side in ((over, "OVER"), (under, "UNDER")):
        require(type(record) is dict and identity <= set(record), "Price lacks exact contract identity")
        require(record.get("direction") == side and record.get("selection_verified") is True
                and record.get("price_format_verified") is True, "Price-to-selection or format is unverified")
        require(type(record.get("format")) is str and record["format"] in {"AMERICAN", "DECIMAL"},
                "Unsupported price format; multipliers are not odds")
        require(all(type(record[key]) is str and record[key] and record[key] != "UNKNOWN"
                    for key in identity-{"threshold"}), "Price has an unresolved contract identity")
        require(record["category"] in MARKETS and record["period"] in PERIODS
                and record["overtime"] in {"INCLUDED", "EXCLUDED"}
                and record["variant"] in {"STANDARD", "ALTERNATE"}, "Price has an unresolved statistical scope")
        _clock(record["observed_at"]); _sha(record["source_snapshot_sha256"])
    require(all(over[key] == under[key] for key in identity if key != "threshold")
            and threshold(over["threshold"]) == threshold(under["threshold"]),
            "Two-sided prices are from different observations/contracts")
    def implied(record):
        raw = record.get("value")
        require(type(raw) in (str, int, float) and type(raw) is not bool, "Invalid supplied price")
        try:
            price = Decimal(str(raw))
        except (InvalidOperation, ValueError) as exc:
            raise IntegrityError("Invalid supplied price") from exc
        require(price.is_finite(), "Invalid supplied price")
        if record["format"] == "DECIMAL":
            require(price > 1, "Decimal odds must exceed one")
            return float(1/price)
        require(abs(price) >= 100, "American odds require magnitude of at least 100")
        return float(100/(price+100) if price > 0 else -price/(-price+100))
    a, b = implied(over), implied(under)
    require(0 < a < 1 and 0 < b < 1 and math.isfinite(a+b), "Supplied odds cannot be represented as genuine finite probabilities")
    return {"OVER": a/(a+b), "UNDER": b/(a+b), "overround": a+b-1,
            "conditioning": "CONDITIONAL_ON_DECISIVE_RESULT", "financial_settlement": "UNAVAILABLE"}


def empirical_baselines(history, forecast, category):
    """Unweighted earlier-only references, explicitly reconstructed availability."""
    require(category in MARKETS and type(history) in (list, tuple), "Invalid baseline history/category")
    require(all(isinstance(row, HistoricalAppearance) for row in history), "Expected validated historical appearances")
    freeze = _clock(forecast["history_freeze"])
    target_start = _clock(forecast["event_starts_at"])
    require(freeze <= _clock(forecast["cutoff_at"]) < target_start, "Invalid baseline forecast cutoff")
    eligible = [row for row in history if row.event_id != forecast["event_id"]
                and row.event_start < freeze and row.outcome_available_at <= freeze
                and row.id_namespace == "espn"]
    answer = {}
    for name, rows in (("EARLIER_PLAYER_EMPIRICAL", [row for row in eligible if row.player_id == forecast["player_id"]]),
                       ("EARLIER_LEAGUE_EMPIRICAL", eligible)):
        counts = Counter(row.primitive_line().market_values()[category] for row in rows)
        answer[name] = {"status": "AVAILABLE" if rows else "NO_ELIGIBLE_EARLIER_HISTORY",
                        "sample_count": len(rows), "history_freeze": forecast["history_freeze"],
                        "availability": "RECONSTRUCTED_HISTORY_REFERENCE",
                        "pmf": [{"value": value, "probability": count/len(rows)}
                                for value, count in sorted(counts.items())],
                        "last_outcome_available_at": max((row.outcome_available_at.isoformat() for row in rows), default=None)}
    return answer


def protocol_fingerprint(path=PROTOCOL_PATH):
    raw = Path(path).read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    require(actual == PROTOCOL_SHA256, "Registered actual-line protocol changed; append a new analysis identity")
    return actual


def make_identity_binding(line, identity, evidence, *, reason):
    """A reviewed crosswalk is separate evidence, never a fabricated source ID."""
    from .historical_line_import import validate_line
    validate_line(line)
    require(type(identity) is dict and set(identity) == set(IDENTITY_FIELDS), "Incomplete canonical identity")
    require(identity["league"] == "NBA" and identity["team_id"] != identity["opponent_id"], "Invalid NBA subject identity")
    for key, value in identity.items():
        require(type(value) is str and value and value.strip() == value, "Unresolved canonical identity")
    _clock(identity["event_start"])
    require(type(reason) is str and reason and type(evidence) is list and 1 <= len(evidence) <= 16,
            "Crosswalk requires a reviewed explanation and original evidence")
    for reference in evidence:
        require(type(reference) is dict and set(reference) == {"sha256", "url", "description"}, "Invalid identity evidence reference")
        _sha(reference["sha256"])
        require(all(type(reference[key]) is str and reference[key] for key in ("url", "description")), "Missing identity evidence")
    original = line["identity"]
    for namespace, key in (("event_namespace", "event_id"), ("player_namespace", "player_id"),
                           ("team_namespace", "team_id"), ("team_namespace", "opponent_id")):
        if original.get(namespace) == identity[namespace] and original.get(key) is not None:
            require(original[key] == identity[key], "Crosswalk contradicts an original same-namespace identity")
    body = {"schema_version": "nba-actual-line-identity-binding-v1", "line_id": line["line_id"],
            "identity": dict(identity), "evidence": [dict(item) for item in evidence], "reason": reason,
            "basis": "REVIEWED_EXTERNAL_CROSSWALK_NOT_NATIVE_PROVIDER_ID"}
    return {**body, "binding_id": digest(body)}


def _identity(line, binding=None):
    if binding is not None:
        require(type(binding) is dict and set(binding) == {"schema_version", "line_id", "identity", "evidence",
                                                          "reason", "basis", "binding_id"}
                and binding.get("schema_version") == "nba-actual-line-identity-binding-v1"
                and binding.get("line_id") == line["line_id"], "Identity binding belongs to another line")
        expected = make_identity_binding(line, binding["identity"], binding["evidence"], reason=binding["reason"])
        require(binding == expected, "Identity binding content/hash differs")
        return binding["identity"]
    identity = line["identity"]
    if any(type(identity.get(key)) is not str or not identity[key] for key in IDENTITY_FIELDS):
        return None
    return {key: identity[key] for key in IDENTITY_FIELDS}


def make_scope_assumption(line, *, period, overtime, reason, protocol_sha=PROTOCOL_SHA256):
    """Explicit weak-lane interpretation, retained separately from source terms."""
    from .historical_line_import import validate_line
    validate_line(line)
    require(protocol_sha == PROTOCOL_SHA256 and type(period) is str and period in PERIODS
            and type(overtime) is str and overtime in {"INCLUDED", "EXCLUDED"}
            and type(reason) is str and reason, "Invalid registered weak-scope assumption")
    source = line["period"]
    require(source["code"] in {"UNKNOWN", period} and source["overtime"] in {"UNKNOWN", overtime},
            "A weak assumption cannot overwrite conflicting explicit source terms")
    body = {"schema_version": "nba-actual-line-scope-assumption-v1", "line_id": line["line_id"],
            "period": period, "overtime": overtime, "reason": reason,
            "registered_protocol_sha256": protocol_sha, "basis": "REGISTERED_WEAK_SCOPE_ASSUMPTION"}
    return {**body, "scope_binding_id": digest(body)}


def _period(line, scope_binding=None):
    if scope_binding is None:
        return dict(line["period"])
    require(type(scope_binding) is dict and set(scope_binding) == {"schema_version", "line_id", "period", "overtime",
                                                                "reason", "registered_protocol_sha256", "basis", "scope_binding_id"},
            "Invalid independent scope-assumption fields")
    expected = make_scope_assumption(line, period=scope_binding["period"], overtime=scope_binding["overtime"],
                                     reason=scope_binding["reason"], protocol_sha=scope_binding["registered_protocol_sha256"])
    require(scope_binding == expected, "Scope assumption content/hash differs")
    return {"code": scope_binding["period"], "overtime": scope_binding["overtime"],
            "basis": "INFERRED_STANDARD_FULL_GAME"}


def line_eligibility(line, forecast, *, binding=None, scope_binding=None):
    """A strict historical comparison is distinct from a new prospective issue."""
    from .historical_line_import import validate_line
    validate_line(line)
    reasons = []
    if str(line["source_claims"].get("status", "")).strip().casefold() == "live":
        reasons.append("ORIGINAL_PROJECTION_IS_LIVE")
    canonical_identity = _identity(line, binding)
    if canonical_identity is None:
        reasons.append("UNRESOLVED_CANONICAL_IDENTITY")
    else:
        target = {"league": "NBA", "event_namespace": "espn", "event_id": forecast["event_id"],
                  "player_namespace": "espn", "player_id": forecast["player_id"],
                  "team_namespace": "espn", "team_id": forecast["team_id"],
                  "opponent_id": forecast["opponent_id"], "event_start": forecast["event_starts_at"]}
        if canonical_identity != target:
            reasons.append("EVENT_PLAYER_TEAM_OR_START_CONFLICT")
    rights = line["source_use"]
    if rights.get("private_research") is not True or rights.get("private_inspection") is not True:
        reasons.append("PRIVATE_RESEARCH_SOURCE_USE_NOT_ADMITTED")
    if line.get("category") not in MARKETS:
        reasons.append("UNSUPPORTED_CATEGORY")
    period = _period(line, scope_binding)
    if period.get("code") != "FULL_GAME" or period.get("overtime") != "INCLUDED":
        reasons.append("PERIOD_OR_OVERTIME_UNRESOLVED_OR_INCOMPATIBLE")
    if not line["eligibility"].get("statistical_threshold_comparison"):
        reasons.append("THRESHOLD_COMPARISON_NOT_ADMITTED")
    hard = list(reasons)
    if line["period"].get("basis") != "SOURCE_EXPLICIT" or scope_binding is not None:
        reasons.append("PERIOD_INFERRED_OR_UNVERIFIED")
    if rights.get("underlying_rights") is not True:
        reasons.append("UNDERLYING_RESEARCH_RIGHTS_NOT_VERIFIED")
    if line["variant"].get("code") != "STANDARD" or line["variant"].get("basis") != "SOURCE_EXPLICIT":
        reasons.append("STANDARD_LINE_NOT_VERIFIED")
    if line["eligibility"].get("strict_actual_line") is not True:
        reasons.append("STRICT_ACTUAL_LINE_EVIDENCE_NOT_ADMITTED")
    clocks = line["clocks"]
    cutoff, start = _clock(forecast["cutoff_at"]), _clock(forecast["event_starts_at"])
    observed, witnessed = clocks.get("source_observed_at"), clocks.get("repository_existence_bound_at")
    if observed is None:
        reasons.append("AUTHENTIC_SOURCE_OBSERVATION_TIME_UNKNOWN")
    else:
        observation = _clock(observed)
        if observation > cutoff or observation >= start:
            reasons.append("OBSERVATION_AFTER_REGISTERED_CUTOFF")
        elif cutoff-observation > timedelta(minutes=60):
            reasons.append("QUOTE_OLDER_THAN_REGISTERED_60_MINUTES")
    if witnessed is None or _clock(witnessed) > cutoff:
        reasons.append("NO_INDEPENDENT_EXISTENCE_BOUND_BY_CUTOFF")
    if observed is not None and witnessed is not None and _clock(observed) > _clock(witnessed):
        reasons.append("SOURCE_OBSERVATION_AFTER_ITS_EXISTENCE_WITNESS")
        hard.append("SOURCE_OBSERVATION_AFTER_ITS_EXISTENCE_WITNESS")
    if line["timing_evidence"].get("kind") != "EXTERNAL_EXISTENCE_WITNESS":
        reasons.append("INDEPENDENT_WITNESS_REFERENCE_UNVERIFIED")
    if "original_provider_observation_unverified" in line["eligibility"]["gaps"]:
        reasons.append("ORIGINAL_PROVIDER_OBSERVATION_UNVERIFIED")
    if witnessed is not None and _clock(witnessed) >= start:
        hard.append("NO_PRESTART_EXISTENCE_WITNESS")
    # Mirror clocks and later retrieval never refresh or authenticate a quote.
    return {"strict": not reasons, "weak_diagnostic": not hard,
            "strict_reasons": sorted(set(reasons)), "unusable_reasons": sorted(set(hard)),
            "canonical_identity": canonical_identity,
            "effective_period": period,
            "scope_binding_id": scope_binding.get("scope_binding_id") if scope_binding else None,
            "identity_binding_id": binding.get("binding_id") if binding else None}


def _observation_key(line):
    return (line["source"]["platform"], line["source"]["product"], line["category"],
            line["period"]["code"], line["period"]["overtime"], line["variant"]["code"])


def _market_benchmark(line, score, identity, direction_review=None):
    pairs = direction_review["two_sided_price_pair"] if direction_review is not None else None
    if pairs is None:
        return {"status": "SOURCE_BOUND_PRICE_OR_SELECTION_EVIDENCE_REQUIRED" if line["price_status"] == "OBSERVED"
                else "VERIFIED_MATCHING_TWO_SIDED_PRICES_NOT_SUPPLIED"}
    if line["clocks"]["source_observed_at"] is None:
        return {"status": "SIMULTANEOUS_PRICE_OBSERVATION_TIME_UNKNOWN"}
    if line["period"]["basis"] != "SOURCE_EXPLICIT" or line["period"]["code"] != "FULL_GAME" \
            or line["period"]["overtime"] != "INCLUDED" or line["variant"]["basis"] != "SOURCE_EXPLICIT":
        return {"status": "EXACT_PRICE_PERIOD_OVERTIME_OR_VARIANT_UNVERIFIED"}
    contract = {"platform": line["source"]["platform"], "product": line["source"]["product"],
                **{key: identity[key] for key in ("event_id", "player_id", "team_id", "opponent_id")},
                "category": line["category"], "period": line["period"]["code"],
                "overtime": line["period"]["overtime"], "threshold": line["threshold"],
                "variant": line["variant"]["code"], "observed_at": line["clocks"]["source_observed_at"],
                "source_snapshot_sha256": line["source"]["body_sha256"],
                "selection_verified": True, "price_format_verified": True}
    over, under = ({**contract, **price} for price in pairs)
    probabilities = no_vig_prices(over, under)
    return {"status": "MATCHING_SAME_OBSERVATION_TWO_SIDED_PRICES", "probabilities": probabilities,
            "original_prices": [dict(price) for price in pairs],
            "direction_evidence": direction_review["evidence"],
            "source_bound_available_sides": list(direction_review["available_sides"]),
            "sides": {side: None if score["score_status"] != "SCORED" or score.get("classification") == "equal" else
                      _binary(probabilities[side], int(score["classification"] == ("above" if side == "OVER" else "below")))
                      for side in ("OVER", "UNDER")},
            "native_settlement": "UNAVAILABLE"}


def select_lines(lines, forecast, *, bindings=None, scope_bindings=None, direction_sources=()):
    """Latest admissible quote per venue/product/category, never most favorable."""
    from .nba_direction_evidence import replay_direction_sources
    require(type(lines) is list and len(lines) <= MAX_LINES, "Line inventory exceeds the bounded evaluator")
    return _select_lines(lines, forecast, bindings=bindings, scope_bindings=scope_bindings,
                         direction_evidence=replay_direction_sources(lines, direction_sources))


def _select_lines(lines, forecast, *, bindings, scope_bindings, direction_evidence):
    from .nba_direction_evidence import at_cutoff, authenticated_observation, offer_signature, superseded_sides
    bindings = {} if bindings is None else bindings
    scope_bindings = {} if scope_bindings is None else scope_bindings
    require(type(bindings) is dict and type(scope_bindings) is dict, "Evidence bindings must be explicit mappings")
    groups, excluded, exact_history, witnessed = defaultdict(list), [], defaultdict(list), defaultdict(list)
    cutoff = forecast["cutoff_at"]
    cutoff_time = _clock(cutoff)
    for line in lines:
        from .historical_line_import import validate_line
        validate_line(line)
        eligibility = line_eligibility(line, forecast, binding=bindings.get(line["line_id"]),
                                       scope_binding=scope_bindings.get(line["line_id"]))
        evidence = direction_evidence.get(line["line_id"])
        if not set(eligibility["unusable_reasons"]) & {"UNRESOLVED_CANONICAL_IDENTITY", "EVENT_PLAYER_TEAM_OR_START_CONFLICT"}:
            observed = authenticated_observation(line, evidence, cutoff_time)
            if observed is not None:
                witnessed[(_observation_key(line), observed)].append((line, evidence))
                key = (*_observation_key(line), evidence["projection"]["projection_id"])
                exact_history[key].append((observed, line, evidence))
        # Preserve live observations for supersession, but keep them out of
        # the pregame comparison even if the mirror omitted its own status.
        if evidence is not None and evidence["projection"]["phase"] == "LIVE":
            reasons = sorted(set(eligibility["strict_reasons"]) | {"ORIGINAL_PROJECTION_IS_LIVE"})
            excluded.append({"line_id": line["line_id"], "reasons": reasons})
            continue
        lane = STRICT if eligibility["strict"] else WEAK if eligibility["weak_diagnostic"] else None
        if lane is None:
            excluded.append({"line_id": line["line_id"], "reasons": eligibility["strict_reasons"]})
            continue
        clocks = line["clocks"]
        stamp = clocks.get("source_observed_at") if lane == STRICT else (
            clocks.get("repository_existence_bound_at") or clocks.get("mirror_scraped_at"))
        if stamp is None or _clock(stamp) > cutoff_time:
            excluded.append({"line_id": line["line_id"], "reasons": ["NO_USABLE_SNAPSHOT_BY_CUTOFF"]})
            continue
        groups[(lane, *_observation_key(line))].append((stamp, line, eligibility))
    selected = []
    for group in groups.values():
        latest = max(_clock(item[0]) for item in group)
        candidates = [item for item in group if _clock(item[0]) == latest]
        distinct = {
            (threshold(line["threshold"]), tuple(sorted(line["available_directions"])),
             tuple(sorted((price["direction"], price["format"], Decimal(price["value"]))
                          for price in line["prices"])), offer_signature(direction_evidence.get(line["line_id"])))
            for _, line, _ in candidates
        }
        witnessed_terms = witnessed.get((_observation_key(candidates[0][1]), latest), [])
        side_conflict = len({(threshold(line["threshold"]), offer_signature(evidence))
                             for line, evidence in witnessed_terms}) > 1
        if len(distinct) != 1 or side_conflict:
            excluded.extend({"line_id": item[1]["line_id"], "reasons": ["CONFLICTING_LATEST_STANDARD_SNAPSHOT"]}
                            for item in candidates)
            chosen = None
        else:
            chosen = min(candidates, key=lambda item: item[1]["line_id"])
            line, eligibility = chosen[1:]
            evidence = direction_evidence.get(line["line_id"])
            direction_review = at_cutoff(line, evidence, cutoff, event_start=forecast["event_starts_at"])
            if evidence is not None:
                newer = exact_history.get((*_observation_key(line), evidence["projection"]["projection_id"]), [])
                for observed, current, proof in sorted(newer, key=lambda row: (row[0], row[1]["line_id"])):
                    # Same-time conflicts were quarantined above. A duplicate
                    # of the selected observation cannot revoke its price pair.
                    if observed <= _clock(chosen[0]) or current["line_id"] == line["line_id"]:
                        continue
                    # A newer observation cannot refresh this older price pair.
                    direction_review["two_sided_price_pair"] = None
                    for side in superseded_sides(line, evidence, current, proof):
                        direction_review["sides"][side].update(status="SUPERSEDED_BY_ORIGINAL_OBSERVATION",
                                                               superseding_evidence_id=proof["evidence_id"])
                        for key in ("standard_sides", "available_sides"):
                            if side in direction_review[key]:
                                direction_review[key].remove(side)
            selected.append({"line": line, "lane": STRICT if eligibility["strict"] else WEAK,
                             "eligibility": eligibility, "direction_review": direction_review})
        for item in group:
            if chosen is not None and item is chosen:
                continue
            if item in candidates and chosen is None:
                continue
            excluded.append({"line_id": item[1]["line_id"], "reasons": [
                "DUPLICATE_TERMS_AT_SELECTED_SNAPSHOT" if item in candidates else "EARLIER_SNAPSHOT_NOT_SELECTED"]})
    return {"selected": selected, "excluded": excluded}


def evaluate_production_records(records, lines, *, generated_at, bindings=None, scope_bindings=None, history_root=None,
                                protocol_path=PROTOCOL_PATH, sportsbook_products=None, direction_sources=()):
    """Join independently recovered originals. This writes no ledger or website."""
    from . import sdv_production_common as common
    from .sdv_production_publication import original_record, validate_records
    require(type(records) is list and len(records) <= MAX_RECORDS, "Production inventory exceeds evaluator bound")
    protocol_sha = protocol_fingerprint(protocol_path)
    validate_records(records, generated_at=generated_at, allow_development=True)
    history = None
    history_reference = None
    if history_root is not None:
        from .sdv_daily_producer import retained_history
        reference, history, provenance = retained_history(history_root)
        history_reference = {"reference": reference.to_record(), "provenance": provenance}
    bodies = [(row, original_record(row)) for row in records]
    forecasts = [(row, body) for row, body in bodies if body["schema_version"] == common.FORECAST_SCHEMA]
    outcomes = [body for _, body in bodies if body["schema_version"] == common.OUTCOME_SCHEMA]
    predecessors = {body["previous_outcome_id"] for body in outcomes if body["previous_outcome_id"] is not None}
    active = {}
    subject_fields = ("plan_id", "cycle_id", "event_id", "event_snapshot_id", "player_id", "team_id", "opponent_id")
    for outcome in outcomes:
        if outcome["outcome_id"] in predecessors:
            continue
        key = tuple(outcome[field] for field in subject_fields)
        require(key not in active, "Multiple uncorrected final outcomes for one original subject")
        active[key] = outcome
    results, exclusions, line_index = [], [], defaultdict(list)
    baseline_cache, baseline_catalog = {}, {}
    require(type(lines) is list and len(lines) <= MAX_LINES, "Line inventory exceeds the bounded evaluator")
    from .historical_line_import import validate_line
    from .nba_direction_evidence import replay_direction_sources
    bindings = {} if bindings is None else bindings
    require(type(bindings) is dict and (scope_bindings is None or type(scope_bindings) is dict),
            "Evidence bindings must be explicit mappings")
    line_ids = set()
    for line in lines:
        validate_line(line)
        require(line["line_id"] not in line_ids, "Duplicate normalized line identity")
        line_ids.add(line["line_id"])
        identity = _identity(line, bindings.get(line["line_id"]))
        if identity is None:
            exclusions.append({"line_id": line["line_id"], "reason": "UNRESOLVED_CANONICAL_IDENTITY"})
        else:
            line_index[tuple(identity[key] for key in IDENTITY_FIELDS)].append(line)
    direction_evidence = replay_direction_sources(lines, direction_sources)
    matched_lines = set()
    for original, forecast in forecasts:
        admission = original["admission"]
        if not admission["eligible"] or forecast["mode"] != "PROSPECTIVE_RESEARCH":
            exclusions.append({"forecast_id": forecast["forecast_id"], "reason": "ORIGINAL_NOT_ADMITTED_PROSPECTIVE"})
            continue
        target = {"league": "NBA", "event_namespace": "espn", "event_id": forecast["event_id"],
                  "player_namespace": "espn", "player_id": forecast["player_id"], "team_namespace": "espn",
                  "team_id": forecast["team_id"], "opponent_id": forecast["opponent_id"],
                  "event_start": forecast["event_starts_at"]}
        candidate_lines = line_index.get(tuple(target[key] for key in IDENTITY_FIELDS), [])
        matched_lines.update(line["line_id"] for line in candidate_lines)
        chosen = _select_lines(candidate_lines, forecast, bindings=bindings, scope_bindings=scope_bindings,
                               direction_evidence=direction_evidence)
        exclusions.extend({"forecast_id": forecast["forecast_id"], **item} for item in chosen["excluded"])
        outcome = active.get(tuple(forecast[field] for field in subject_fields))
        by_category = {row["code"]: row for row in forecast["categories"]}
        observed_categories = {} if outcome is None else {row["code"]: row["observed"] for row in outcome["categories"]}
        for item in chosen["selected"]:
            line, category = item["line"], item["line"]["category"]
            state = "MISSING" if outcome is None else outcome["status"]
            score = score_threshold(by_category[category]["pmf"], line["threshold"],
                                    observed_categories.get(category), status=state,
                                    offered_directions=item["direction_review"]["available_sides"] if item["lane"] == STRICT else ())
            row = {"forecast_id": forecast["forecast_id"], "original_reference": original["reference"],
                   "protocol_id": forecast["protocol_id"], "cycle_id": forecast["cycle_id"],
                   "plan_id": forecast["plan_id"], "input_id": forecast["input_id"],
                   "event_snapshot_id": forecast["event_snapshot_id"],
                   "model": forecast["model_key"], "model_version": forecast["model_version"],
                   "event_id": forecast["event_id"], "player_id": forecast["player_id"],
                   "team_id": forecast["team_id"], "opponent_id": forecast["opponent_id"],
                   "event_starts_at": forecast["event_starts_at"], "cutoff_at": forecast["cutoff_at"],
                   "issued_at": forecast["issued_at"], "conditioning": forecast["conditioning"],
                   "category": category, "period": "FULL_GAME", "overtime": "INCLUDED",
                   "season_type": None if outcome is None else outcome["season_type"],
                   "line_id": line["line_id"], "source_revision": line["source"]["revision"],
                   "source_body_sha256": line["source"]["body_sha256"],
                   "source_row_sha256": line["source"]["row_sha256"],
                   "source_use_review_sha256": line["source_use"]["review_sha256"],
                   "timing_evidence": dict(line["timing_evidence"]),
                   "platform": line["source"]["platform"], "product": line["source"]["product"],
                   "line_terms": {"threshold": line["threshold"], "period": dict(line["period"]),
                                  "variant": dict(line["variant"]), "available_directions": list(line["available_directions"]),
                                  "clocks": dict(line["clocks"])},
                   "lane": item["lane"], "line_evidence_gaps": item["eligibility"]["strict_reasons"],
                   "identity_binding_id": item["eligibility"]["identity_binding_id"],
                   "scope_binding_id": item["eligibility"]["scope_binding_id"],
                   "direction_review": item["direction_review"],
                   "analysis_period": item["eligibility"]["effective_period"],
                   "outcome_id": None if outcome is None else outcome["outcome_id"],
                   "prospective_line_capture": item["lane"] == STRICT and line["eligibility"].get("prospective") is True
                       and _clock(line["clocks"]["retrieved_at"]) <= _clock(forecast["cutoff_at"]),
                   "score": score, "empirical_baselines": {"status": "HISTORY_NOT_SUPPLIED"},
                   "market_benchmark": (
                       _market_benchmark(line, score, item["eligibility"]["canonical_identity"], item["direction_review"])
                       if item["lane"] == STRICT else {"status": "STRICT_ACTUAL_LINE_EVIDENCE_REQUIRED"}
                   )}
            if history is not None:
                cache_key = (forecast["history_freeze"], forecast["event_id"], forecast["player_id"], category)
                if cache_key not in baseline_cache:
                    baseline_cache[cache_key] = empirical_baselines(history, forecast, category)
                row["empirical_baselines"] = {}
                for name, baseline in baseline_cache[cache_key].items():
                    baseline_body = {"definition": name, "category": category, **baseline}
                    baseline_id = digest(baseline_body)
                    baseline_catalog.setdefault(baseline_id, baseline_body)
                    projection = {key: value for key, value in baseline.items() if key != "pmf"}
                    projection["baseline_id"] = baseline_id
                    if baseline["status"] == "AVAILABLE":
                        projection["score"] = score_threshold(baseline["pmf"], line["threshold"],
                                                               observed_categories.get(category), status=state)
                    row["empirical_baselines"][name] = projection
            results.append(row)
    exclusions.extend({"line_id": line["line_id"], "reason": "NO_MATCHING_ORIGINAL_CANONICAL_SUBJECT"}
                      for group in line_index.values() for line in group if line["line_id"] not in matched_lines)
    report = summarize(results, exclusions, protocol_sha=protocol_sha)
    report["baseline_catalog"] = baseline_catalog
    report["authenticated_history"] = history_reference
    if sportsbook_products is not None:
        from .nba_sportsbook_benchmark import compare
        report["sportsbook_benchmark"] = compare(results, sportsbook_products=sportsbook_products)
    return report


def summarize(rows, exclusions=(), *, protocol_sha=PROTOCOL_SHA256):
    """Separate models, categories, periods and evidence lanes; never qualify picks."""
    _sha(protocol_sha)
    require(type(rows) is list and len(rows) <= MAX_RECORDS*14, "Evaluation result exceeds declared bound")
    keys, groups, original_science = set(), defaultdict(list), {}
    for row in rows:
        key = (row["forecast_id"], row["line_id"], row["category"])
        require(key not in keys, "Duplicate forecast-line score would inflate evaluation")
        keys.add(key)
        require(row["category"] in MARKETS and row["model"] in {"R0", "K0"}
                and row["period"] in PERIODS and row["lane"] in {STRICT, WEAK}, "Unknown evaluation grouping")
        # Multiple books/thresholds may refer to one original forecast. Its
        # scientific subject, final and numerical score cannot change between
        # those exposures. Check BEFORE the numerical deduplication below.
        scientific_key = (row["forecast_id"], row["category"])
        scientific_identity = canonical({
            "original": {field: row.get(field) for field in (
                "original_reference", "protocol_id", "plan_id", "cycle_id", "input_id", "event_snapshot_id",
                "event_id", "player_id", "team_id", "opponent_id", "event_starts_at", "cutoff_at", "issued_at",
                "conditioning", "model", "model_version", "period", "overtime", "season_type", "outcome_id")},
            "score": {field: row["score"].get(field) for field in ("status", "score_status", "observed", "mean", "numerical")}})
        require(scientific_key not in original_science or original_science[scientific_key] == scientific_identity,
                "Conflicting scientific identity, outcome or numerical score for one original forecast/category")
        original_science[scientific_key] = scientific_identity
        groups[(row["lane"], row["category"], row["period"], row["season_type"], row["model"], row["model_version"])].append(row)
    pairing = defaultdict(dict)
    for row in rows:
        key = _pair_key(row)
        require(row["model"] not in pairing[key], "Multiple original versions for one model comparison")
        pairing[key][row["model"]] = row
    common_pairs = [value for value in pairing.values() if set(value) == {"R0", "K0"}]
    common_decisive = {side: {_pair_key(pair["R0"]) for pair in common_pairs if _both_decisive(pair, side)}
                       for side in ("OVER", "UNDER")}
    summaries = _group_summaries(groups)
    paired_groups = defaultdict(list)
    for pair in common_pairs:
        for row in pair.values():
            paired_groups[(row["lane"], row["category"], row["period"], row["season_type"],
                           row["model"], row["model_version"])].append(row)
    return {"schema_version": SCHEMA, "registered_protocol_sha256": protocol_sha,
            "scope": "OFFLINE_RESEARCH_NOT_ISSUANCE_OR_SETTLEMENT", "rows": rows,
            "groups": summaries,
            "paired_groups": _group_summaries(paired_groups, common_decisive_keys=common_decisive),
            "paired_uncertainty": paired_uncertainty(common_pairs), "exclusions": list(exclusions),
            "coverage": {category: sum(row["category"] == category for row in rows) for category in MARKETS},
            "paired_model_comparisons": len(common_pairs),
            "paired_binary_comparisons": {side: len(keys) for side, keys in common_decisive.items()},
            "paired_player_game_stat_outcomes": len({(pair["R0"]["event_id"], pair["R0"]["player_id"],
                                                       pair["R0"]["category"]) for pair in common_pairs}),
            "unpaired_model_rows": sum(len(value) for value in pairing.values() if set(value) != {"R0", "K0"}),
            "first_six": {side: {"status": "UNAVAILABLE_NO_ORIGINAL_SELECTION_SLATE", "requested": 6,
                                  "confirmed_wins": None, "unfilled_slots": None} for side in ("OVER", "UNDER")},
            "qualification": "UNAVAILABLE", "financial_return": "UNAVAILABLE"}


def _pair_key(row):
    return (row["cycle_id"], row["event_id"], row["player_id"], row["line_id"],
            row["category"], row["period"], row["lane"])


def _both_decisive(pair, side):
    """Undefined conditional probabilities are excluded from BOTH model scores."""
    return all(row["score"]["score_status"] == "SCORED"
               and row["score"]["sides"][side]["decisive"] is not None for row in pair.values())


def _group_summaries(groups, *, common_decisive_keys=None):
    summaries = []
    for key, members in sorted(groups.items(), key=lambda item: repr(item[0])):
        scored = [row for row in members if row["score"]["score_status"] == "SCORED"]
        games = {row["event_id"] for row in scored}
        numerical = {row["forecast_id"]: row["score"]["numerical"] for row in scored}
        sides = {}
        for side in ("OVER", "UNDER"):
            model_valid = [row for row in scored if row["score"]["sides"][side]["decisive"] is not None]
            selected_rows = (model_valid if common_decisive_keys is None else
                             [row for row in model_valid if _pair_key(row) in common_decisive_keys[side]])
            decisive = [row["score"]["sides"][side]["decisive"] for row in selected_rows]
            ties = sum(row["score"]["classification"] == "equal" for row in scored)
            undefined = [row for row in scored if row["score"]["classification"] != "equal"
                         and row["score"]["sides"][side]["decisive"] is None]
            no_support = sum(row["score"]["sides"][side]["decisive_status"] == "ZERO_DECISIVE_SUPPORT"
                             for row in undefined)
            bins = []
            for index in range(10):
                selected = [value for value in decisive if min(9, int(value["probability"]*10)) == index]
                bins.append({"lower": index/10, "upper": (index+1)/10, "n": len(selected),
                             "mean_probability": _mean(value["probability"] for value in selected),
                             "observed_rate": _mean(value["target"] for value in selected)})
            infinite = sum(value["log_loss_status"] != "FINITE" for value in decisive)
            sides[side] = {"decisive_n": len(decisive), "brier": _mean(value["brier"] for value in decisive),
                           "model_valid_decisive_n": len(model_valid),
                           "common_valid_decisive_n": None if common_decisive_keys is None else len(decisive),
                           "peer_unavailable_decisive_n": 0 if common_decisive_keys is None else len(model_valid)-len(decisive),
                           "undefined_n": len(undefined), "zero_decisive_support_n": no_support,
                           "unscored_n": len(members)-len(scored),
                           "coverage_basis": "WIDER_MODEL_SPECIFIC_VALID_DECISIVE" if common_decisive_keys is None else
                               "COMMON_BOTH_MODEL_VALID_DECISIVE_ORIGINAL_PAIRS",
                           "log_loss": None if infinite else _mean(value["log_loss"] for value in decisive),
                           "infinite_log_loss_n": infinite, "reliability_bins": bins,
                           "neutral_brier": .25 if decisive else None,
                           "neutral_log_loss": math.log(2) if decisive else None,
                           "ranking_auc": _auc(decisive),
                           "ranking_scope": "DESCRIPTIVE_SIDE_DISCRIMINATION_NOT_ISSUED_SELECTION_RANKING",
                           "tie_n": ties,
                           "selection_performance": "UNAVAILABLE_NO_ORIGINAL_SELECTION_SLATE"}
        summaries.append({"lane": key[0], "category": key[1], "period": key[2], "season_type": key[3],
                          "model": key[4], "model_version": key[5], "n": len(members), "scored_n": len(scored),
                          "unique_games": len(games), "unique_players": len({row["player_id"] for row in scored}),
                          "unique_player_game_stat_outcomes": len({(row["event_id"], row["player_id"], row["category"]) for row in scored}),
                          "unique_line_observations": len({row["line_id"] for row in scored}),
                          "numerical_n": len(numerical),
                          "mean_absolute_error": _mean(value["mean_absolute_error"] for value in numerical.values()),
                          "discrete_crps": _mean(value["discrete_crps"] for value in numerical.values()),
                          "three_way_brier": _mean(row["score"]["three_way"]["brier"] for row in scored),
                          "three_way_log_loss": None if any(row["score"]["three_way"]["log_loss_status"] != "FINITE" for row in scored)
                              else _mean(row["score"]["three_way"]["log_loss"] for row in scored),
                          "three_way_infinite_log_loss_n": sum(row["score"]["three_way"]["log_loss_status"] != "FINITE" for row in scored),
                          "status_counts": dict(Counter(row["score"]["status"] for row in members)),
                          "sides": sides, "uncertainty": "INSUFFICIENT_INDEPENDENT_GAMES" if len(games) < 30 else
                              "CLUSTER_INTERVALS_REQUIRED_BEFORE_INFERENCE", "advancement": "UNAVAILABLE"})
    return summaries


def _auc(values):
    """Tie-aware rank discrimination; unavailable when one target class is absent."""
    positives = sum(value["target"] for value in values)
    negatives = len(values)-positives
    if not positives or not negatives:
        return None
    ordered = sorted(values, key=lambda value: value["probability"])
    positive_rank_sum, position = 0.0, 0
    while position < len(ordered):
        stop = position+1
        while stop < len(ordered) and ordered[stop]["probability"] == ordered[position]["probability"]:
            stop += 1
        average_rank = ((position+1)+stop)/2
        positive_rank_sum += average_rank*sum(value["target"] for value in ordered[position:stop])
        position = stop
    return (positive_rank_sum-positives*(positives+1)/2)/(positives*negatives)


def _percentile(values, fraction):
    values = sorted(values)
    location = (len(values)-1)*fraction
    low = int(location); high = min(len(values)-1, low+1)
    return values[low]+(values[high]-values[low])*(location-low)


def _cluster_statistics(clusters, *, seed, replicates=2000):
    rng = random.Random(seed)
    grouped = list(clusters.values())
    observed = _mean(value for cluster in grouped for value in cluster)
    bootstraps, as_extreme = [], 0
    for _ in range(replicates):
        sampled = [grouped[rng.randrange(len(grouped))] for _ in grouped]
        bootstraps.append(_mean(value for cluster in sampled for value in cluster))
        randomized = [(-1 if rng.randrange(2) else 1)*math.fsum(cluster) for cluster in grouped]
        null_statistic = math.fsum(randomized)/sum(len(cluster) for cluster in grouped)
        as_extreme += abs(null_statistic) >= abs(observed)-1e-15
    return {"estimate_k0_minus_r0": observed, "interval95": [_percentile(bootstraps, .025), _percentile(bootstraps, .975)],
            "clusters": len(grouped), "replicates": replicates, "seed": seed,
            "sign_randomization_p": (as_extreme+1)/(replicates+1),
            "p_assumption": "PAIRED_CLUSTER_SYMMETRY_UNDER_NULL"}


def paired_uncertainty(pairs):
    """Fixed paired game/calendar-block uncertainty; no category advancement."""
    grouped = defaultdict(list)
    for pair in pairs:
        a, b = pair["R0"], pair["K0"]
        require(a["event_id"] == b["event_id"] and a["player_id"] == b["player_id"]
                and a["outcome_id"] == b["outcome_id"] and a["cutoff_at"] == b["cutoff_at"],
                "Paired models disagree on original subject, outcome or cutoff")
        if a["score"]["score_status"] != "SCORED" or b["score"]["score_status"] != "SCORED":
            continue
        require(a["score"]["observed"] == b["score"]["observed"], "Paired models disagree on actual outcome")
        grouped[(a["lane"], a["category"], a["period"], a["season_type"])].append(pair)
    result, p_values = [], defaultdict(list)
    for key, members in sorted(grouped.items(), key=lambda item: repr(item[0])):
        games = {pair["R0"]["event_id"] for pair in members}
        report = {"lane": key[0], "category": key[1], "period": key[2], "season_type": key[3],
                  "paired_lines": len(members), "independent_games": len(games), "metrics": {},
                  "advancement": "UNAVAILABLE", "primary": key[1] == "PTS"}
        report["binary_coverage"] = {
            side: {"common_valid_decisive_n": sum(_both_decisive(pair, side) for pair in members),
                   "tie_pairs_n": sum(pair["R0"]["score"]["classification"] == "equal" for pair in members),
                   "model_undefined_n": {model: sum(pair[model]["score"]["classification"] != "equal"
                                                   and pair[model]["score"]["sides"][side]["decisive"] is None
                                                   for pair in members) for model in ("R0", "K0")}}
            for side in ("OVER", "UNDER")}
        if len(games) < 30:
            report["status"] = "INSUFFICIENT_INDEPENDENT_GAMES"
            result.append(report)
            continue
        report["status"] = "DESCRIPTIVE_FIXED_BOOTSTRAP_NOT_CONFIRMATION"
        metrics = {"three_way_brier": lambda row: row["score"]["three_way"]["brier"],
                   "discrete_crps": lambda row: row["score"]["numerical"]["discrete_crps"],
                   "mean_absolute_error": lambda row: row["score"]["numerical"]["mean_absolute_error"]}
        metrics.update({side+"_decisive_brier": (lambda row, side=side: row["score"]["sides"][side]["decisive"]["brier"])
                        for side in ("OVER", "UNDER")})
        for metric, accessor in metrics.items():
            side = metric.split("_", 1)[0] if metric.endswith("_decisive_brier") else None
            metric_members = members if side is None else [pair for pair in members if _both_decisive(pair, side)]
            metric_games = {pair["R0"]["event_id"] for pair in metric_members}
            if len(metric_games) < 30:
                report["metrics"][metric] = {"status": "INSUFFICIENT_COMMON_DECISIVE_GAMES",
                                             "paired_lines": len(metric_members), "independent_games": len(metric_games)}
                continue
            game_clusters, calendar_clusters = defaultdict(list), defaultdict(list)
            numerical_seen = set()
            for pair in metric_members:
                a, b = pair["R0"], pair["K0"]
                identity = (a["forecast_id"], b["forecast_id"])
                if metric in {"discrete_crps", "mean_absolute_error"}:
                    if identity in numerical_seen:
                        continue
                    numerical_seen.add(identity)
                delta = accessor(b)-accessor(a)
                game_clusters[a["event_id"]].append(delta)
                day = _clock(a["event_starts_at"]).date()
                block = (day-timedelta(days=day.weekday())).isoformat()
                calendar_clusters[block].append(delta)
            game = _cluster_statistics(game_clusters, seed=20261210)
            calendar = (_cluster_statistics(calendar_clusters, seed=20261210)
                        if len(calendar_clusters) >= 2 else {"status": "INSUFFICIENT_CALENDAR_BLOCKS", "clusters": len(calendar_clusters)})
            report["metrics"][metric] = {"game_cluster": game, "seven_day_calendar_block": calendar,
                                         "paired_lines": len(metric_members), "independent_games": len(metric_games),
                                         "calendar_basis": "NONOVERLAPPING_MONDAY_UTC_SEVEN_DAY_BLOCKS"}
            # A two-sided Monte Carlo p-value is separate from the bootstrap CI.
            # Prefer the more conservative supported clustering for multiplicity.
            p = max(game["sign_randomization_p"], calendar.get("sign_randomization_p", 1))
            p_values[(key[0], key[2], key[3], metric)].append((p, key[1], report["metrics"][metric]))
        result.append(report)
    for family in p_values.values():
        previous = 0.0
        for index, (p, category, metric) in enumerate(sorted(family, key=lambda row: (row[0], row[1]))):
            corrected = min(1.0, max(previous, p*(len(family)-index)))
            metric["holm_adjusted_p"] = corrected
            metric["multiplicity_family"] = len(family)
            metric["category_role"] = "PRIMARY_PTS" if category == "PTS" else "EXPLORATORY"
            previous = corrected
    return result


def _mean(values):
    values = list(values)
    return math.fsum(values)/len(values) if values else None
