"""Lossless private market evidence batches independent of forecasts and settlement."""
from __future__ import annotations

import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import os

from .integrity import IntegrityError, canonical, digest, utc

SCHEMA = "multisport-market-archive-v1"
MAX_ROWS = 8192
MAX_DECODED = 16 * 1024 * 1024
MAX_ENCODED = 4 * 1024 * 1024
FIELDS = {"sport", "league", "provider", "product", "event_namespace", "event_id", "subject_namespace",
          "subject_id", "category", "period", "variant", "threshold", "side", "price", "availability",
          "phase", "source_observed_at", "first_seen_at", "retrieved_at", "issued_at", "scheduled_at",
          "actual_start_at", "source_body_sha256", "source_revision", "rules_revision", "source_row_key",
          "source_fields", "import_scope"}
PRICE_UNITS = {"AMERICAN", "DECIMAL", "ENTRY_MULTIPLIER", "UNKNOWN"}


def _need(condition, message):
    if not condition:
        raise IntegrityError(message)


def _known(value):
    return type(value) is str and bool(value.strip())


def validate_observation(row):
    _need(type(row) is dict and set(row) == FIELDS, "Incomplete market archive observation")
    required = ("sport", "league", "provider", "product", "event_namespace", "event_id", "subject_namespace",
                "subject_id", "category", "period", "variant", "source_revision", "source_row_key")
    _need(all(_known(row[key]) for key in required), "Market archive identity is missing")
    _need(row["import_scope"] in {"PRIVATE_REPLAY", "PUBLIC_DATA_WITH_VERIFIED_RIGHTS"}, "Market retention scope missing")
    _need(row["side"] in {"OVER", "UNDER", "YES", "NO", "UNKNOWN"}, "Unknown market side")
    _need(row["availability"] in {"UNKNOWN", "AVAILABLE", "UNAVAILABLE", "SUSPENDED", "REMOVED"},
          "Unknown market availability")
    _need(row["phase"] in {"UNKNOWN", "PREGAME", "LIVE", "FINAL"}, "Unknown market phase")
    _need(row["price"] is None or (type(row["price"]) is dict and set(row["price"]) == {"unit", "value"}
          and row["price"]["unit"] in PRICE_UNITS and _known(row["price"]["value"])),
          "Market price must retain source unit and value")
    _need(row["threshold"] is None or _known(row["threshold"]), "Market threshold must preserve its exact representation")
    _need(type(row["source_fields"]) is dict, "Missing original source fields")
    body = row["source_body_sha256"]
    _need(type(body) is str and len(body) == 64 and all(x in "0123456789abcdef" for x in body),
          "Market original source hash is missing")
    for key in ("source_observed_at", "first_seen_at", "retrieved_at", "issued_at", "scheduled_at", "actual_start_at"):
        if row[key] is not None:
            _need(_known(row[key]), "Invalid market clock")
            utc(row[key])
    if row["source_observed_at"] is not None and row["retrieved_at"] is not None:
        _need(utc(row["source_observed_at"]) <= utc(row["retrieved_at"]), "Market source clock follows retrieval")
    return row


def _encode_rows(rows):
    _need(type(rows) is list and 0 < len(rows) <= MAX_ROWS, "Market archive exceeds row budget")
    indexed = []
    for row in rows:
        validate_observation(row)
        identity = {key: row[key] for key in ("provider", "product", "source_revision",
                    "source_body_sha256", "source_row_key", "side")}
        indexed.append((digest(identity), row))
    indexed.sort(key=lambda pair: pair[0])
    ids = [identifier for identifier, _ in indexed]
    _need(len(set(ids)) == len(ids), "Duplicate market archive revision row")
    return canonical({"schema_version": SCHEMA, "row_index": ids, "rows": [row for _, row in indexed]})


def make_partition(rows):
    """One bounded private batch. Keep every revision and exact source-row identity."""
    raw = _encode_rows(rows)
    _need(len(raw) <= MAX_DECODED, "Market archive exceeds decoded byte budget")
    wire = gzip.compress(raw, compresslevel=6, mtime=0)
    _need(len(wire) <= MAX_ENCODED, "Market archive exceeds encoded byte budget")
    reference = {"schema_version": SCHEMA, "bytes": len(wire), "sha256": sha256(wire).hexdigest(),
                 "decoded_bytes": len(raw), "decoded_sha256": sha256(raw).hexdigest(), "row_count": len(rows)}
    return reference, wire


def recover_partition(reference, wire):
    """Cold readback validates both byte representations and the exact row index."""
    _need(type(wire) is bytes and 0 < len(wire) <= MAX_ENCODED and type(reference) is dict
          and reference.get("bytes") == len(wire) and reference.get("sha256") == sha256(wire).hexdigest(),
          "Market archive encoded bytes differ")
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(wire)) as original:
            raw = original.read(MAX_DECODED + 1)
        _need(0 < len(raw) <= MAX_DECODED and reference.get("decoded_bytes") == len(raw)
              and reference.get("decoded_sha256") == sha256(raw).hexdigest(), "Market archive decoded bytes differ")
        body = json.loads(raw)
        _need(type(body) is dict and set(body) == {"schema_version", "rows", "row_index"}, "Invalid market archive")
        _need(set(reference) == {"schema_version", "bytes", "sha256", "decoded_bytes", "decoded_sha256", "row_count"}
              and reference["schema_version"] == SCHEMA and type(reference["row_count"]) is int
              and reference["row_count"] == len(body["rows"]) and _encode_rows(body["rows"]) == raw,
              "Market archive typed row index differs")
    except (OSError, EOFError, ValueError) as error:
        if isinstance(error, IntegrityError):
            raise
        raise IntegrityError("Unreadable market archive partition") from error
    return body


def retain_partition(root, rows):
    """Content-addressed, append-only local storage. A separate durable mirror is required for operation."""
    reference, wire = make_partition(rows)
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    destination = root / (reference["sha256"] + ".json.gz")
    if not destination.exists():
        descriptor, temporary = tempfile.mkstemp(prefix=".market-write-", dir=root)
        try:
            with os.fdopen(descriptor, "wb") as output:
                output.write(wire)
                output.flush()
                os.fsync(output.fileno())
            try:
                os.link(temporary, destination)
            except FileExistsError:  # An exact concurrent retry can win this link.
                pass
            directory = os.open(root, os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        finally:
            Path(temporary).unlink(missing_ok=True)
    with destination.open("rb") as original:
        recovered = original.read(MAX_ENCODED + 1)
    recover_partition(reference, recovered)
    return reference
