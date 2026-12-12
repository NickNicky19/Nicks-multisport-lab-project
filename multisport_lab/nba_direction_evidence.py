"""Replay independently reviewed, direction-level JSON fields from exact source bytes.

Projection labels and owner-reported observations confer no direction eligibility.
This offline contract enables research comparison only.
"""
from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
from datetime import timedelta
from decimal import Decimal, InvalidOperation
import hashlib
import json

from .historical_line_import import MAX_BYTES, MAX_ROWS, _decimal, _json, validate_line
from .integrity import IntegrityError, canonical, digest, utc

SCHEMA = "nba-direction-evidence-v1"
SIDES = ("OVER", "UNDER")
AVAILABILITY = {"AVAILABLE", "UNAVAILABLE", "SUSPENDED", "REMOVED", "UNKNOWN"}
CLASSIFICATIONS = {"STANDARD", "GOBLIN", "DEMON", "PROMOTIONAL", "OTHER", "UNKNOWN"}
OFFER_STATES = {"ACTIVE", "SUSPENDED", "REMOVED", "UNKNOWN"}
PHASES = {"PREGAME", "LIVE", "UNKNOWN"}
PAYOUT_FORMATS = {"AMERICAN", "DECIMAL", "ENTRY_MULTIPLIER"}
# The field map is reviewed against this specific product, source and schema.
# Paths are relative to the retained original row; absent terms stay absent.
PROJECTION_FIELDS = {"projection_id", "parent_projection_id", "alternate_projection_ids",
                     "phase", "offer_status", "observed_at", "threshold", "category", "period", "overtime",
                     "variant", "player_id", "team_id", "opponent_id", "event_id", "event_start"}
CONTRACT_FIELDS = ("threshold", "category", "period", "overtime", "variant", "player_id",
                   "team_id", "opponent_id", "event_id", "event_start")
SIDE_FIELDS = {"direction", "projection_id", "selection_id", "availability", "classification",
               "verified_at", "payout_format", "payout_value", "participation_rules", "action_rules"}
PROFILE_FIELDS = {"platform", "product", "source_use_review_sha256", "profile_review_sha256",
                  "price_format_review_sha256", "selection_review_sha256", "records_path",
                  "projection_paths", "side_paths", "pagination_paths", "provider_complete_path"}
REVIEW_FIELDS = ("profile_review_sha256", "selection_review_sha256", "price_format_review_sha256")


def _need(ok, message):
    if not ok:
        raise IntegrityError(message)


def _text(value, maximum=2048):
    return type(value) is str and 0 < len(value) <= maximum and value.strip() == value


def _sha(value):
    return type(value) is str and len(value) == 64 and all(ch in "0123456789abcdef" for ch in value)


def _clock(value):
    _need(_text(value, 40) and value.endswith("Z"), "Explicit UTC direction clock required")
    try:
        return utc(value)
    except (TypeError, ValueError) as exc:
        raise IntegrityError("Invalid direction clock") from exc


def _at(record, path):
    """Only exact paths from the reviewed mapping can supply values."""
    if path is None:
        return None
    _need(_text(path, 256) and path.startswith("/"), "Invalid directional evidence field path")
    for part in path[1:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if type(record) is list:
            _need(part.isascii() and part.isdecimal() and len(part) <= 9
                  and (part == "0" or not part.startswith("0")) and int(part) < len(record),
                  "Directional evidence array field is absent")
            record = record[int(part)]
        else:
            _need(type(record) is dict and part in record, "Directional evidence field is absent")
            record = record[part]
    return record


def _claim(record, fields, paths):
    _need(type(paths) is dict and fields == set(paths), "Directional field map is incomplete")
    return {field: _at(record, path) for field, path in paths.items()}


def _payout(kind, value):
    _need((kind is None) == (value is None), "Payout format and value must appear together")
    if kind is None:
        return None
    _need(type(kind) is str and kind in PAYOUT_FORMATS and type(value) in (str, int, float)
          and len(str(value)) <= 64, "Unsupported original payout terms")
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise IntegrityError("Invalid original payout value") from exc
    _need(number.is_finite() and (abs(number) >= 100 if kind == "AMERICAN" else
                                  number > 1 if kind == "DECIMAL" else number > 0),
          "Invalid original payout value")
    return {"format": kind, "value": str(number)}


class DirectionSource:
    """Indexed JSON asset and explicit field map from an independent product review."""

    def __init__(self, raw, profile, *, reviews):
        _need(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES,
              "Directional original exceeds the historical source byte bound")
        _need(type(profile) is dict and set(profile) == PROFILE_FIELDS, "Invalid reviewed directional source profile")
        for key in ("platform", "product"):
            _need(_text(profile[key]), "Source profile lacks a specific platform and product")
        for key in ("source_use_review_sha256", "profile_review_sha256", "selection_review_sha256"):
            _need(_sha(profile[key]), "Source profile lacks retained review evidence")
        price_review = profile["price_format_review_sha256"]
        _need(price_review is None or _sha(price_review), "Invalid price format review")
        required_reviews = {profile[field] for field in REVIEW_FIELDS if profile[field] is not None}
        _need(type(reviews) is dict and set(reviews) == required_reviews
              and all(type(body) is bytes and 0 < len(body) <= 256 * 1024 and hashlib.sha256(body).hexdigest() == sha
                      for sha, body in reviews.items()), "Exact retained direction review documents are required")
        _need(type(profile["side_paths"]) is dict and set(profile["side_paths"]) == set(SIDES),
              "Both directions need explicit mapping or null")
        body = _json(raw)
        rows = _at(body, profile["records_path"])
        _need(type(rows) is list and len(rows) <= MAX_ROWS, "Invalid original projection inventory")
        pagination_paths = profile["pagination_paths"]
        _need(type(pagination_paths) is list and len(pagination_paths) <= 8 and all(type(path) is str for path in pagination_paths),
              "Invalid original pagination field map")
        pending_pages = [_at(body, path) for path in pagination_paths]
        # This is a board-coverage assertion checked separately from a row.
        # Each reviewed path must identify the next page or a pending flag.
        _need(all(value is None or value is False or _text(value) or value is True
                  for value in pending_pages), "Unknown pagination meaning")
        complete = _at(body, profile["provider_complete_path"])
        _need(complete is None or type(complete) is bool, "Invalid provider completeness marker")
        self.board_coverage = ("INCOMPLETE_PAGINATION" if any(pending_pages) or complete is False else
                               "SOURCE_ASSERTS_COMPLETE" if complete is True else "UNKNOWN")
        self.pagination = {"pending_fields": dict(zip(pagination_paths, pending_pages)), "complete_claim": complete}
        self.profile = deepcopy(profile)
        self.profile_id = digest(profile)
        self.body_sha256 = hashlib.sha256(raw).hexdigest()
        self.rows = rows

    def bind(self, line):
        """Require exact raw-row replay before a type- and clock-checked attachment."""
        validate_line(line)
        source, clocks, use = line["source"], line["clocks"], line["source_use"]
        profile = self.profile
        _need(source["body_sha256"] == self.body_sha256 and source["row_index"] < len(self.rows),
              "Direction evidence is from a different original body or row")
        row = self.rows[source["row_index"]]
        _need(digest(row) == source["row_sha256"], "Original direction row hash mismatch")
        _need(all(source[key] == profile[key] for key in ("platform", "product"))
              and use["review_sha256"] == profile["source_use_review_sha256"],
              "Reviewed profile does not match original market and source-use evidence")
        projection = _claim(row, PROJECTION_FIELDS, profile["projection_paths"])
        projection_id, parent_id = projection["projection_id"], projection["parent_projection_id"]
        alternatives = projection["alternate_projection_ids"]
        _need(_text(projection_id) and (parent_id is None or _text(parent_id) and parent_id != projection_id),
              "Invalid source projection or parent identifier")
        _need(alternatives is None or (type(alternatives) is list and len(alternatives) <= 128
              and all(_text(item) and item not in (parent_id, projection_id) for item in alternatives)
              and len(set(alternatives)) == len(alternatives)), "Invalid alternate projection identifiers")
        claim_id = line["source_claims"].get("projectionId")
        _need(claim_id is None or claim_id == projection_id, "Direction evidence contradicts exact source projection")
        identity = line["identity"]
        expected = {"threshold": line["threshold"], "category": line["category"],
                    "period": line["period"]["code"], "overtime": line["period"]["overtime"],
                    "variant": line["variant"]["code"],
                    **{key: identity[key] for key in ("player_id", "team_id", "opponent_id", "event_id", "event_start")}}
        expected["player_id"] = expected["player_id"] or line["source_claims"].get("playerId")
        for key in CONTRACT_FIELDS:
            supplied = projection[key]
            if supplied is None:
                continue
            if key == "threshold":
                _need(Decimal(_decimal(supplied)) == Decimal(expected[key]),
                      "Bound direction threshold conflicts with original")
            elif key == "event_start":
                _need(expected[key] is not None and _clock(supplied) == _clock(expected[key]), "Bound direction start conflicts with original")
            else:
                _need(_text(supplied) and supplied == expected[key], "Bound direction " + key + " conflicts with original")
        phase, state = projection["phase"], projection["offer_status"]
        _need(phase is None or type(phase) is str and phase in PHASES, "Invalid pregame/live evidence")
        _need(state is None or type(state) is str and state in OFFER_STATES, "Invalid original offer status")
        if projection["threshold"] is not None:
            projection["threshold"] = expected["threshold"]
        if projection["event_start"] is not None:
            projection["event_start"] = expected["event_start"]
        _need(line["source_claims"].get("status") not in ("live", "pre_game")
              or phase in (None, "UNKNOWN", {"live": "LIVE", "pre_game": "PREGAME"}[line["source_claims"]["status"]]),
              "Directional pregame/live status conflicts with the original projection")
        observed = projection["observed_at"]
        if observed is not None:
            _need(clocks["source_observed_at"] is not None
                  and _clock(observed) == _clock(clocks["source_observed_at"]),
                  "Direction source clock must equal the original line observation")
        _need(phase != "PREGAME" or observed is None or expected["event_start"] is None
              or _clock(observed) < _clock(expected["event_start"]), "Post-start projection marked as pregame")
        sides = {side: self._bind_side(row, side, projection, state) for side in SIDES}
        if line["directions_status"] == "SOURCE_EXPLICIT":
            for side, terms in sides.items():
                original_available = side in line["available_directions"]
                _need(terms["availability"] == "UNKNOWN" or (terms["availability"] == "AVAILABLE") == original_available,
                      "Source-bound direction conflicts with normalized supplied availability")
        selections = [terms["selection_id"] for terms in sides.values() if terms["selection_id"] is not None]
        _need(len(selections) == len(set(selections)), "Conflicting original selection identities")
        body = {"schema_version": SCHEMA, "line_id": line["line_id"],
                "platform": source["platform"], "product": source["product"],
                "source_body_sha256": source["body_sha256"], "source_row_sha256": source["row_sha256"],
                "source_revision": source["revision"], "source_row_index": source["row_index"],
                "source_use_review_sha256": use["review_sha256"], "profile_id": self.profile_id,
                "profile_review_sha256": profile["profile_review_sha256"],
                "price_format_review_sha256": profile["price_format_review_sha256"],
                "selection_review_sha256": profile["selection_review_sha256"],
                "board_coverage": self.board_coverage, "pagination": deepcopy(self.pagination),
                "clocks": dict(clocks), "timing_evidence": dict(line["timing_evidence"]),
                "projection_sources": dict(profile["projection_paths"]), "projection": projection, "sides": sides}
        return {**body, "evidence_id": digest(body)}

    def _bind_side(self, row, side, projection, offer_status):
        profile = self.profile
        paths = profile["side_paths"][side]
        if paths is None:
            return _unknown()
        claim = _claim(row, SIDE_FIELDS, paths)
        _need(claim["direction"] == side and claim["projection_id"] == projection["projection_id"],
              "Side is not explicitly linked to this projection and direction")
        _need(_text(claim["selection_id"]), "Invalid original selection identity")
        availability, classification = claim["availability"], claim["classification"]
        _need(type(availability) is str and availability in AVAILABILITY, "Invalid original side availability")
        _need(type(classification) is str and classification in CLASSIFICATIONS, "Invalid original side classification")
        if offer_status in {"SUSPENDED", "REMOVED"}:
            _need(availability != "AVAILABLE", "Available side conflicts with suspended or removed projection")
        if claim["verified_at"] is not None:
            _need(projection["observed_at"] is not None
                  and _clock(claim["verified_at"]) <= _clock(projection["observed_at"]),
                  "Side verification follows the original observation or lacks a source clock")
        for key in ("participation_rules", "action_rules"):
            _need(claim[key] is None or _text(claim[key]), "Invalid original action or participation rule")
        payout = _payout(claim["payout_format"], claim["payout_value"])
        return {"selection_id": claim["selection_id"], "availability": availability, "classification": classification,
                "verified_at": claim["verified_at"], "payout": payout,
                "participation_rules": claim["participation_rules"], "action_rules": claim["action_rules"],
                "source_fields": dict(paths)}


def _unknown():
    return {"selection_id": None, "availability": "UNKNOWN", "classification": "UNKNOWN", "verified_at": None,
            "payout": None, "participation_rules": None, "action_rules": None, "source_fields": None}


def replay_direction_sources(lines, sources):
    """Index and replay each original once. A caller must supply reviewed sources."""
    _need(type(sources) is tuple and all(isinstance(source, DirectionSource) for source in sources),
          "Direction sources must be replayable reviewed JSON assets")
    indexed = {}
    for source in sources:
        key = (source.body_sha256, source.profile["platform"], source.profile["product"])
        _need(key not in indexed, "Conflicting or duplicate field maps for one original product asset")
        indexed[key] = source
    result = {}
    for line in lines:
        validate_line(line)
        source = line["source"]
        match = indexed.get((source["body_sha256"], source["platform"], source["product"]))
        if match is not None:
            result[line["line_id"]] = match.bind(line)
    return result


def offer_signature(evidence):
    """Compare market meaning rather than fresh hashes or copying source paths."""
    if evidence is None:
        return None
    projection = evidence["projection"]
    semantic = {key: value for key, value in projection.items() if key not in {"observed_at", "threshold", "alternate_projection_ids"}}
    semantic["alternate_projection_ids"] = sorted(projection["alternate_projection_ids"]) if projection["alternate_projection_ids"] is not None else None
    sides = {}
    for side, terms in evidence["sides"].items():
        value = {key: item for key, item in terms.items() if key not in {"verified_at", "source_fields"}}
        if terms["payout"] is not None:
            # Equal decimal amounts with different trailing zeroes are duplicates.
            payout = terms["payout"]
            value["payout"] = (payout["format"], Decimal(payout["value"]))
        value["verified_at"] = _clock(terms["verified_at"]).isoformat() if terms["verified_at"] is not None else None
        sides[side] = tuple(sorted(value.items()))
    return canonical(semantic), tuple(sides.items())


def authenticated_observation(line, evidence, cutoff):
    if evidence is None or any(evidence["projection"][key] is None for key in CONTRACT_FIELDS):
        return None
    observed = evidence["projection"]["observed_at"]
    witnessed = line["clocks"]["repository_existence_bound_at"]
    use = line["source_use"]
    if (observed is not None and witnessed is not None
            and line["timing_evidence"]["kind"] == "EXTERNAL_EXISTENCE_WITNESS"
            and _clock(observed) <= _clock(witnessed) <= cutoff
            and use["private_inspection"] is True and use["private_research"] is True and use["underlying_rights"] is True
            and "original_provider_observation_unverified" not in line["eligibility"]["gaps"]):
        return _clock(observed)
    return None


def at_cutoff(line, evidence, cutoff, *, event_start):
    """Keep the original proof and separately report its decision-time eligibility."""
    cutoff, start = _clock(cutoff), _clock(event_start)
    _need(cutoff < start, "Direction decision cutoff is not pregame")
    if evidence is None:
        return {"status": "NO_SOURCE_BOUND_DIRECTION_EVIDENCE", "board_coverage": "UNKNOWN",
                "standard_sides": [], "available_sides": [], "two_sided_price_pair": None,
                "sides": {side: {**_unknown(), "status": "UNKNOWN"} for side in SIDES}, "evidence": None}
    observed = authenticated_observation(line, evidence, cutoff)
    scope = line["period"]
    eligible_scope = scope["basis"] == "SOURCE_EXPLICIT" and scope["code"] != "UNKNOWN" and scope["overtime"] != "UNKNOWN"
    fresh = observed is not None and cutoff - observed <= timedelta(minutes=60)
    projection = evidence["projection"]
    qualified = fresh and eligible_scope and projection["phase"] == "PREGAME" and projection["offer_status"] == "ACTIVE"
    sides, standard, available, price_pair = {}, [], [], []
    for side, terms in evidence["sides"].items():
        timely_side = (qualified and terms["verified_at"] is not None
                       and _clock(terms["verified_at"]) == observed)
        if timely_side and terms["availability"] == "AVAILABLE":
            available.append(side)
            status = "VERIFIED_AVAILABLE_DIRECTION"
            if (terms["classification"] == "STANDARD" and projection["variant"] == "STANDARD"
                    and terms["action_rules"] and terms["participation_rules"]):
                standard.append(side)
            payout = terms["payout"]
            if payout is not None and payout["format"] in {"AMERICAN", "DECIMAL"} and evidence["price_format_review_sha256"] is not None:
                price_pair.append({"direction": side, **payout, "source_key": terms["source_fields"]["payout_value"]})
        else:
            status = "NOT_VERIFIED_AVAILABLE" if terms["availability"] != "UNKNOWN" else "UNKNOWN"
        sides[side] = {**terms, "status": status}
    return {"status": "TIMELY_ACTIVE_PROJECTION" if qualified else "UNQUALIFIED_DIRECTION_OBSERVATION",
            "board_coverage": evidence["board_coverage"], "sides": sides, "standard_sides": standard,
            "available_sides": available, "two_sided_price_pair": price_pair if len(price_pair) == 2 else None,
            "evidence": evidence}


def superseded_sides(previous_line, previous_evidence, current_line, current_evidence):
    """Identify older selection terms that are no longer current."""
    projection = current_evidence["projection"]
    if (Decimal(previous_line["threshold"]) != Decimal(current_line["threshold"])
            or projection["offer_status"] in {"SUSPENDED", "REMOVED"} or projection["phase"] == "LIVE"):
        return SIDES
    observed = _clock(projection["observed_at"])
    changed = []
    for side in SIDES:
        earlier = previous_evidence["sides"][side]
        later = current_evidence["sides"][side]
        if later["verified_at"] is None or _clock(later["verified_at"]) != observed:
            continue
        fields = ("selection_id", "availability", "classification", "action_rules", "participation_rules")
        first_payout, latest_payout = earlier["payout"], later["payout"]
        payout_changed = (first_payout is None) != (latest_payout is None) or (
            first_payout is not None and latest_payout is not None
            and (first_payout["format"], Decimal(first_payout["value"]))
            != (latest_payout["format"], Decimal(latest_payout["value"])))
        if payout_changed or any(earlier[key] != later[key] for key in fields):
            changed.append(side)
    return changed


def summarize_direction_history(lines, *, sources):
    """Describe actual observed revisions by exact reviewed native projection.

    ``lines`` contains original normalized lines, with matching replayable
    sources supplied separately. Consumers cannot infer absence from missing rows.
    """
    _need(type(lines) is list and len(lines) <= MAX_ROWS, "Directional history exceeds original inventory bound")
    evidence_by_line = replay_direction_sources(lines, sources)
    grouped = defaultdict(list)
    pending = []
    for line in lines:
        proof = evidence_by_line.get(line["line_id"])
        projection = proof["projection"] if proof is not None else None
        observed = projection["observed_at"] if projection is not None else None
        timestamp = authenticated_observation(line, proof, _clock(line["clocks"]["retrieved_at"]))
        if timestamp is None:
            pending.append({"line_id": line["line_id"], "reason": "SOURCE_BOUND_ORIGINAL_CLOCK_UNAVAILABLE",
                            "source_observed_at": observed})
            continue
        subject = (line["source"]["platform"], line["source"]["product"], projection["projection_id"],
                   *(projection[field] for field in ("player_id", "event_id", "team_id", "opponent_id", "event_start",
                                                     "category", "period", "overtime", "variant")))
        grouped[subject].append((timestamp, line, proof))
    report = []
    for subject, rows in sorted(grouped.items()):
        by_time = defaultdict(list)
        for row in rows:
            by_time[row[0]].append(row)
        periods = []
        previous = None
        for time, observed in sorted(by_time.items()):
            signatures = {(Decimal(line["threshold"]), offer_signature(proof)) for _, line, proof in observed}
            if len(signatures) != 1:
                periods.append({"state": "CONFLICT", "observed_at": time.isoformat(),
                                "line_ids": sorted(line["line_id"] for _, line, _ in observed)})
                previous = None
                continue
            _, line, proof = min(observed, key=lambda row: row[1]["line_id"])
            observation = {"state": "OBSERVED", "observed_at": proof["projection"]["observed_at"],
                           "retrieved_at": line["clocks"]["retrieved_at"], "line_id": line["line_id"],
                           "direction_evidence_id": proof["evidence_id"], "threshold": line["threshold"],
                           "offer_status": proof["projection"]["offer_status"], "phase": proof["projection"]["phase"],
                           "board_coverage": proof["board_coverage"], "changes_from_previous_observed": None,
                           "sides": {side: {field: terms[field] for field in ("availability", "classification", "payout")}
                                     for side, terms in proof["sides"].items()}}
            if previous is not None:
                changed = [field for field in ("offer_status", "phase") if previous[field] != observation[field]]
                if Decimal(previous["threshold"]) != Decimal(observation["threshold"]):
                    changed.append("threshold")
                changed.extend(f"{side}.{field}" for side in SIDES for field in ("availability", "classification", "payout")
                               if previous["sides"][side][field] != observation["sides"][side][field])
                observation["changes_from_previous_observed"] = changed
            periods.append(observation)
            previous = observation
        report.append({"identity": list(subject), "observations": periods})
    return {"schema_version": "nba-direction-history-v1", "series": report, "unresolved_observations": pending,
            "source_scope": "RETAINED_SOURCE_BOUND_OBSERVATIONS_ONLY", "missing": "UNOBSERVED_AVAILABILITY_UNKNOWN"}
