"""Offline comparison of original forecasts against simultaneous sportsbook pairs."""

from collections import defaultdict
from datetime import timedelta
import math

from .actual_line_evaluation import MAX_RECORDS, STRICT, _binary, _clock, _sha, no_vig_prices, require, threshold
from .integrity import digest, stamp


SCHEMA = "nba-sportsbook-benchmark-v1"
SIDES = ("OVER", "UNDER")
MODELS = ("R0", "K0")
PAIR_STATUS = "MATCHING_SAME_OBSERVATION_TWO_SIDED_PRICES"
SUBJECT = ("protocol_id", "plan_id", "cycle_id", "input_id", "event_snapshot_id",
           "event_id", "player_id", "team_id", "opponent_id", "event_starts_at", "cutoff_at", "conditioning",
           "season_type", "category", "period", "overtime")


def _sample_key(row):
    terms = row["line_terms"]
    observed = _clock(terms["clocks"]["source_observed_at"])
    cutoff, start = _clock(row["cutoff_at"]), _clock(row["event_starts_at"])
    require(observed <= cutoff < start and cutoff - observed <= timedelta(minutes=60)
            and observed <= _clock(terms["clocks"]["repository_existence_bound_at"]) <= cutoff,
            "Sportsbook sample lacks a timely independently evidenced observation")
    require(terms["period"] == {"code": "FULL_GAME", "overtime": "INCLUDED", "basis": "SOURCE_EXPLICIT"}
            and (row["period"], row["overtime"]) == ("FULL_GAME", "INCLUDED")
            and terms["variant"] == {"code": "STANDARD", "basis": "SOURCE_EXPLICIT"},
            "Sportsbook sample has incompatible period, overtime or variant")
    require(threshold(row["score"]["threshold"]) == threshold(terms["threshold"]),
            "Sportsbook and scored thresholds differ")
    return (*(row[key] for key in SUBJECT), threshold(terms["threshold"]), stamp(observed))


def _book(row, operator, review_sha, key):
    benchmark = row["market_benchmark"]
    prices = benchmark["original_prices"]
    require(len(prices) == 2 and {price["direction"] for price in prices} == set(SIDES),
            "Sportsbook observation lacks exactly two original prices")
    contract = {field: row[field] for field in ("platform", "product", "event_id", "player_id",
                                               "team_id", "opponent_id", "category", "period", "overtime")}
    evidence = benchmark.get("direction_evidence")
    from .nba_direction_evidence import SCHEMA as DIRECTION_SCHEMA
    require(type(evidence) is dict and evidence.get("schema_version") == DIRECTION_SCHEMA
            and evidence.get("evidence_id") == digest({name: item for name, item in evidence.items() if name != "evidence_id"})
            and all(evidence.get(field) == row[field] for field in (
                "line_id", "platform", "product", "source_body_sha256", "source_row_sha256", "source_revision",
                "source_use_review_sha256"))
            and benchmark.get("source_bound_available_sides") == list(SIDES),
            "Benchmark lacks exact source-bound selection evidence")
    for field in ("price_format_review_sha256", "selection_review_sha256", "profile_review_sha256"):
        _sha(evidence[field])
    projection = evidence["projection"]
    require(projection["phase"] == "PREGAME" and projection["offer_status"] == "ACTIVE"
            and _clock(projection["observed_at"]) == _clock(key[-1]), "Price observation or original offer status disagrees")
    require(threshold(str(projection["threshold"])) == key[-2]
            and all(projection[field] == contract[field] for field in ("category", "period", "overtime"))
            and projection["variant"] == "STANDARD", "Price projection terms disagree with comparison")
    for price in prices:
        terms = evidence["sides"][price["direction"]]
        require(terms["availability"] == "AVAILABLE" and _clock(terms["verified_at"]) == _clock(key[-1])
                and terms["payout"] == {field: price[field] for field in ("format", "value")}
                and terms["source_fields"]["payout_value"] == price["source_key"],
                "Price has no simultaneous source-bound selection or format")
    contract.update(threshold=key[-2], variant="STANDARD", observed_at=key[-1],
                    source_snapshot_sha256=row["source_body_sha256"], selection_verified=True,
                    price_format_verified=True)
    by_side = {price["direction"]: {**contract, **{field: price[field] for field in ("direction", "format", "value")}}
               for price in prices}
    fair = no_vig_prices(*(by_side[side] for side in SIDES))
    require(fair == benchmark["probabilities"], "No-vig probability differs from original prices")
    return {"sportsbook": operator, "platform": row["platform"], "product": row["product"],
            "product_review_sha256": review_sha, "line_id": _sha(row["line_id"]),
            "source_revision": row["source_revision"], "source_body_sha256": contract["source_snapshot_sha256"],
            "source_row_sha256": _sha(row["source_row_sha256"]),
            "source_use_review_sha256": _sha(row["source_use_review_sha256"]),
            "timing_evidence": dict(row["timing_evidence"]),
            "clocks": dict(row["line_terms"]["clocks"]),
            "direction_evidence_id": evidence["evidence_id"],
            "selection_review_sha256": evidence["selection_review_sha256"],
            "price_format_review_sha256": evidence["price_format_review_sha256"],
            "original_prices": [dict(price) for price in prices], "no_vig": fair}


def _metrics(samples, participant):
    result = {}
    for side in SIDES:
        scores = [sample["scores"][participant][side] for sample in samples]
        failures = sum(score["log_loss"] is None for score in scores)
        result[side] = {"n": len(scores), "brier": math.fsum(score["brier"] for score in scores) / len(scores),
                        "log_loss": None if failures else math.fsum(score["log_loss"] for score in scores) / len(scores),
                        "infinite_log_loss_n": failures}
    return result


def _matched_scores(first, controls):
    if first["score"]["score_status"] != "SCORED":
        return first["score"]["status"], None
    if first["score"]["classification"] == "equal":
        return "TIE_EXCLUDED", None
    if any(controls[model]["score"]["sides"][side]["decisive"] is None
           for model in MODELS for side in SIDES):
        return "ZERO_DECISIVE_SUPPORT", None
    return "SCORED", {"OVER": int(first["score"]["classification"] == "above"),
                      "UNDER": int(first["score"]["classification"] == "below")}


def compare(rows, *, sportsbook_products):
    """Consume validated evaluator rows and an explicit reviewed product mapping.

    Mapping keys are (platform, product). Values carry canonical sportsbook
    identity and the SHA-256 of the reviewed product evidence.
    """
    require(type(rows) is list and len(rows) <= MAX_RECORDS * 14, "Oversized sportsbook comparison input")
    require(type(sportsbook_products) is dict, "Sportsbook products need explicit reviewed evidence")
    groups, excluded = defaultdict(list), []
    for row in rows:
        if row["lane"] != STRICT:
            continue
        review = sportsbook_products.get((row["platform"], row["product"]))
        benchmark = row["market_benchmark"]
        if review is None or benchmark["status"] != PAIR_STATUS:
            excluded.append({"forecast_id": row["forecast_id"], "line_id": row["line_id"],
                             "reason": "SPORTSBOOK_PRODUCT_UNREVIEWED" if review is None else benchmark["status"]})
            continue
        require(type(review) is dict and set(review) == {"sportsbook", "review_sha256"},
                "Malformed sportsbook product review")
        operator = review["sportsbook"]
        require(type(operator) is str and operator and operator == operator.strip()
                and operator == operator.casefold() and operator != "unknown", "Invalid canonical sportsbook identity")
        key = _sample_key(row)
        groups[key].append((row, _book(row, operator, _sha(review["review_sha256"]), key)))
    samples, summaries, book_summaries = [], defaultdict(list), defaultdict(list)
    for key, members in sorted(groups.items(), key=lambda item: repr(item[0])):
        sources = defaultdict(dict)
        models_by_line = defaultdict(set)
        controls = {}
        first = members[0][0]
        for row, book in members:
            model = row["model"]
            require(model in MODELS and row["outcome_id"] == first["outcome_id"]
                    and row["score"]["observed"] == first["score"]["observed"]
                    and row["score"]["status"] == first["score"]["status"],
                    "Sportsbook sample disagrees on original outcome or model")
            comparison = controls.setdefault(model, row)
            require(comparison["forecast_id"] == row["forecast_id"]
                    and comparison["model_version"] == row["model_version"]
                    and comparison["score"]["probabilities"] == row["score"]["probabilities"],
                    "Sportsbook sample changed one model's original forecast")
            records = sources[book["sportsbook"]]
            require(records.setdefault(book["line_id"], book) == book, "Sportsbook observation changed between models")
            require(model not in models_by_line[book["line_id"]], "Duplicate model score for the same sportsbook observation")
            models_by_line[book["line_id"]].add(model)
        books = []
        for operator, quotes in sorted(sources.items()):
            if len(quotes) != 1:
                excluded.append({"sportsbook": operator, "line_ids": sorted(quotes),
                                 "reason": "MULTIPLE_QUOTES_FOR_ONE_SPORTSBOOK_AT_SAME_TIME"})
            else:
                books.extend(quotes.values())
        paired_books = [book for book in books if models_by_line[book["line_id"]] == set(MODELS)]
        common_status, target = (_matched_scores(first, controls) if paired_books else ("MISSING_PAIRED_MODEL", None))
        if len(books) < 2:
            status = "FEWER_THAN_TWO_SIMULTANEOUS_SPORTSBOOKS"
        elif len(paired_books) != len(books):
            status = "MISSING_PAIRED_MODEL"
        else:
            status = common_status
        fair = ({side: math.fsum(book["no_vig"][side] for book in books) / len(books) for side in SIDES}
                if len(books) >= 2 else None)
        sample = {"subject": dict(zip(SUBJECT, key)), "threshold": str(key[-2]), "observed_at": key[-1],
                  "outcome_id": first["outcome_id"], "variant": "STANDARD", "status": status, "books": books,
                  "market_consensus": fair, "individual_book_score_status": common_status,
                  "controls": {model: {"forecast_id": row["forecast_id"], "version": row["model_version"],
                                       "probabilities": row["score"]["probabilities"]}
                               for model, row in controls.items()}, "scores": {}}
        if common_status == "SCORED":
            sample["scores"] = {model: {side: controls[model]["score"]["sides"][side]["decisive"] for side in SIDES}
                                for model in MODELS}
            sample["scores"]["NEUTRAL"] = {side: _binary(.5, target[side]) for side in SIDES}
            metric_key = (first["category"], first["period"], first["season_type"],
                          *(controls[model]["model_version"] for model in MODELS))
            for book in paired_books:
                name = "book:" + book["sportsbook"]
                sample["scores"][name] = {
                    side: _binary(book["no_vig"][side], target[side]) for side in SIDES}
                book_summaries[(*metric_key, name)].append(sample)
            if status == "SCORED":
                sample["scores"]["MARKET_CONSENSUS"] = {side: _binary(fair[side], target[side]) for side in SIDES}
                summaries[metric_key].append(sample)
        sample["comparison_id"] = digest({"schema_version": SCHEMA, **sample})
        samples.append(sample)
    metrics = []
    for key, population in sorted(summaries.items()):
        metrics.append({"category": key[0], "period": key[1], "season_type": key[2],
                        "model_versions": dict(zip(MODELS, key[3:])), "scored_samples": len(population),
                        "games": len({sample["subject"]["event_id"] for sample in population}),
                        "participant_scores": {name: _metrics(population, name)
                                               for name in (*MODELS, "NEUTRAL", "MARKET_CONSENSUS")}})
    individual = [{"category": key[0], "period": key[1], "season_type": key[2],
                   "model_versions": dict(zip(MODELS, key[3:5])), "sportsbook": key[5].removeprefix("book:"),
                   "scored_samples": len(population), "games": len({sample["subject"]["event_id"] for sample in population}),
                   "participant_scores": {name: _metrics(population, name) for name in (*MODELS, "NEUTRAL", key[5])}}
                  for key, population in sorted(book_summaries.items())]
    return {"schema_version": SCHEMA, "method": "EQUAL_WEIGHT_SIMULTANEOUS_DISTINCT_SPORTSBOOKS_AFTER_NO_VIG",
            "conditioning": "CONDITIONAL_ON_DECISIVE_RESULT", "samples": samples, "exclusions": excluded,
            "groups": metrics, "individual_book_groups": individual,
            "scored_samples": sum(sample["status"] == "SCORED" for sample in samples)}
