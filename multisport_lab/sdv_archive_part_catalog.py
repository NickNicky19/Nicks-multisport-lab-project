"""Bounded offline inventory for versioned exact-wire archive recovery."""

from collections.abc import Mapping

from .integrity import IntegrityError, canonical
from . import sdv_production_common as common

PART_SCHEMA = "nba-sdv-archive-part-index-prototype-v1"
CATALOG_SCHEMA = "nba-sdv-archive-catalog-prototype-v1"
MAX_PARTS = 128
MAX_OBJECTS_PER_PART = 1_000
MAX_DECODED_BYTES = 1024 * 1024
MAX_GLOBAL_BYTES = common.make_policy()["archive_total_bytes"]
MAX_MONTH_BYTES = common.make_policy()["archive_month_bytes"]
TAG_FIELDS = {"tag", "page_id", "objects", "bytes"}


def _require(ok, detail):
    if not ok:
        raise IntegrityError(detail)


def _summary(page):
    return {"tag": page["tag"], "page_id": page["page_id"], "objects": len(page["refs"]),
            "bytes": sum(ref["bytes"] for ref in page["refs"])}


def validate_part(page):
    common.exact(page, {"schema_version", "tag", "refs", "page_id"}, "archive part page")
    refs = page["refs"]
    _require(page["schema_version"] == PART_SCHEMA and common.archive_month_tag(page["tag"]) is not None
             and type(refs) is list and 0 < len(refs) <= MAX_OBJECTS_PER_PART, "Invalid archive part page")
    keys = []
    for ref in refs:
        common.archive_ref(ref)
        _require(ref["tag"] == page["tag"], "Archive page contains an object from another part")
        keys.append(ref["sha256"])
    _require(sorted(set(keys)) == keys and len(canonical(page)) <= MAX_DECODED_BYTES,
             "Archive part is duplicated, unordered or oversized")
    common.check_seal(page, "page_id")
    return page


def create_part(tag, refs):
    entries = []
    for ref in refs:
        _require(len(entries) < MAX_OBJECTS_PER_PART, "Archive part exceeds object limit")
        entries.append(common.archive_ref(ref))
    rows = sorted(entries, key=lambda ref: ref["sha256"])
    return validate_part(common.seal({"schema_version": PART_SCHEMA, "tag": tag, "refs": rows}, "page_id"))


def validate_catalog(body, *, verified_frontier):
    common.exact(body, {"schema_version", "frontier", "predecessor_id", "parts", "catalog_id"}, "archive catalog")
    _require(body["schema_version"] == CATALOG_SCHEMA and common.sha(body["frontier"]) == common.sha(verified_frontier),
             "Catalog is not tied to the independently recovered frontier")
    if body["predecessor_id"] is not None:
        common.sha(body["predecessor_id"])
    parts = body["parts"]
    _require(type(parts) is list and len(parts) <= MAX_PARTS, "Archive catalog exceeds part limit")
    tags = []
    month_bytes = {}
    for part in parts:
        common.exact(part, TAG_FIELDS, "archive catalog entry")
        _require(common.archive_month_tag(part["tag"]) is not None
                 and type(part["objects"]) is int and 0 < part["objects"] <= MAX_OBJECTS_PER_PART
                 and type(part["bytes"]) is int and part["objects"] <= part["bytes"] <= MAX_GLOBAL_BYTES,
                 "Invalid archive catalog counts or part")
        common.sha(part["page_id"])
        tags.append(part["tag"])
        month = common.archive_month_tag(part["tag"])
        month_bytes[month] = month_bytes.get(month, 0) + part["bytes"]
    _require(tags == sorted(set(tags)) and sum(part["objects"] for part in parts) <= 100_000
             and all(value <= MAX_MONTH_BYTES for value in month_bytes.values())
             and sum(part["bytes"] for part in parts) <= MAX_GLOBAL_BYTES
             and len(canonical(body)) <= MAX_DECODED_BYTES, "Archive catalog count, order or byte ceiling failed")
    common.check_seal(body, "catalog_id")
    return body


def create_catalog(pages, *, frontier, predecessor=None):
    if predecessor is not None:
        validate_catalog(predecessor, verified_frontier=predecessor["frontier"])
    entries = []
    for page in pages:
        _require(len(entries) < MAX_PARTS, "Archive catalog exceeds part limit")
        entries.append(_summary(validate_part(page)))
    parts = sorted(entries, key=lambda part: part["tag"])
    catalog = common.seal({"schema_version": CATALOG_SCHEMA, "frontier": frontier, "parts": parts,
                           "predecessor_id": predecessor["catalog_id"] if predecessor else None}, "catalog_id")
    return validate_catalog(catalog, verified_frontier=frontier)


def recover_scope(catalog, *, verified_frontier, references, pages: Mapping):
    """Validate only the touched release partitions and bind every requested member."""
    # The frontier and catalog must independently come from the same declared
    # canonical checkpoint. This prototype never issues from a caller's plan.
    parts = {part["tag"]: part for part in validate_catalog(catalog, verified_frontier=verified_frontier)["parts"]}
    scoped = {}
    for ref in references:
        common.archive_ref(ref)
        tag = ref["tag"]
        if tag not in scoped:
            _require(tag in parts and tag in pages, "Archive partition is absent")
            page = validate_part(pages[tag])
            _require(_summary(page) == parts[tag], "Archive partition differs from canonical catalog")
            scoped[tag] = {member["sha256"]: member for member in page["refs"]}
        _require(scoped[tag].get(ref["sha256"]) == ref, "Original object is absent or its reference differs")
    return {"partition_pages_read": len(scoped), "frontier": verified_frontier, "catalog_id": catalog["catalog_id"]}


def verify_append(previous_catalog, next_catalog, previous_pages, next_pages, *, verified_frontier):
    """Reconcile an append-only catalog transition without dropping any original."""
    old = validate_catalog(previous_catalog, verified_frontier=previous_catalog["frontier"])
    new = validate_catalog(next_catalog, verified_frontier=verified_frontier)
    _require(new["predecessor_id"] == old["catalog_id"], "Archive catalog predecessor differs")
    old_parts = {part["tag"]: part for part in old["parts"]}
    new_parts = {part["tag"]: part for part in new["parts"]}
    _require(old_parts.keys() <= new_parts.keys(), "Archive successor dropped a prior release part")
    for tag in new_parts.keys() - old_parts.keys():
        _require(tag in next_pages and _summary(validate_part(next_pages[tag])) == new_parts[tag],
                 "New archive partition does not reproduce its index")
    for tag, summary in old_parts.items():
        if new_parts[tag] == summary:
            continue
        _require(tag in previous_pages and tag in next_pages, "Archive catalog transition lacks a changed part")
        earlier = validate_part(previous_pages[tag])
        later = validate_part(next_pages[tag])
        _require(_summary(earlier) == summary and _summary(later) == new_parts[tag],
                 "Archive transition partition does not reproduce its index")
        newer = {ref["sha256"]: ref for ref in later["refs"]}
        _require(all(newer.get(ref["sha256"]) == ref for ref in earlier["refs"]),
                 "Archive successor dropped or rewrote an original")
    return new
