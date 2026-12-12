"""Offline exact-wire checkpoint packing for the NBA archive capacity study.

This format has no operating policy, writer or publication integration.
"""

from base64 import b64decode, b64encode
from dataclasses import dataclass
from hashlib import sha256
from typing import Iterable

from . import sdv_production_common as common
from .integrity import IntegrityError, _decode, canonical
from .sdv_production_archive import (CHUNK, MAX_JSON, PACK_SCHEMA, SNAPSHOT_MAX_WIRE,
                                    SNAPSHOT_SCHEMA, _unpack, _wire)
from .sdv_production_store import validate_snapshot_manifest

SCHEMA = "nba-sdv-production-offline-unchanged-wire-fit-v1"
MAX_MEMBERS = 8


@dataclass(frozen=True)
class PackedCheckpoint:
    reference: dict
    wire: bytes


def _validate_identity(branch, sequence, predecessor):
    common.text(branch, 160)
    common.require(type(sequence) is int and sequence >= 1, "Invalid diagnostic checkpoint sequence")
    if sequence == 1:
        common.require(predecessor is None, "First diagnostic checkpoint has a predecessor")
    else:
        common.sha(predecessor)


def _validate_members(members):
    common.require(2 <= len(members) <= MAX_MEMBERS, "Diagnostic checkpoint member count exceeds bounds")
    refs = set()
    snapshot_members = {}
    for index, (ref, wire) in enumerate(members):
        raw = _unpack(wire, ref, MAX_JSON if index == 0 else CHUNK, False)
        key = (ref["tag"], ref["sha256"])
        common.require(key not in refs, "Diagnostic checkpoint contains a duplicate original reference")
        refs.add(key)
        body = _decode(raw)
        common.require(type(body) is dict, "Invalid typed original checkpoint member")
        expected_schema, seal = (SNAPSHOT_SCHEMA, "archive_snapshot_id") if index == 0 else (PACK_SCHEMA, "pack_id")
        common.require(body.get("schema_version") == expected_schema and body.get("protocol_id") == common.PROTOCOL_ID,
                       "Diagnostic checkpoint has a mismatched member type or protocol")
        common.check_seal(body, seal)
        if index == 0:
            common.exact(body, {"schema_version", "protocol_id", "ledger_snapshot", "objects", "archive_snapshot_id"},
                         "diagnostic original snapshot")
            snapshot = validate_snapshot_manifest(body["ledger_snapshot"])
            receipts = snapshot["entries"] + snapshot["unpublished_entries"]
            common.require(type(body["objects"]) is list and len(body["objects"]) == len(receipts),
                           "Malformed snapshot archive references")
            for entry, item in zip(receipts, body["objects"]):
                common.exact(item, {"path", "archive_ref", "index"}, "diagnostic original object")
                common.require(item["path"] == entry["path"] and type(item["index"]) is int and item["index"] >= 0,
                               "Diagnostic original receipt path or index differs")
                child = common.archive_ref(item["archive_ref"])
                key = (child["tag"], child["sha256"], child["bytes"])
                snapshot_members.setdefault(key, []).append((item["index"], entry))
        else:
            common.exact(body, {"schema_version", "protocol_id", "entries", "pack_id"}, "diagnostic original receipt pack")
            matches = snapshot_members.get((ref["tag"], ref["sha256"], ref["bytes"]))
            common.require(matches is not None, "Receipt pack is unrelated to the original snapshot")
            entries = body["entries"]
            common.require(type(entries) is list and len(entries) == len(matches)
                           and {index for index, _ in matches} == set(range(len(entries))),
                           "Diagnostic original receipt pack coverage differs")
            for offset, entry in matches:
                actual = entries[offset]
                common.exact(actual, {"path", "bytes", "sha256", "raw_base64"}, "diagnostic original receipt")
                common.require(all(actual[name] == value for name, value in entry.items())
                               and type(actual["raw_base64"]) is str, "Diagnostic original receipt metadata differs")
                try:
                    raw = b64decode(actual["raw_base64"], validate=True)
                except ValueError as exc:
                    raise IntegrityError("Invalid diagnostic original receipt bytes") from exc
                common.require(len(raw) == entry["bytes"] and sha256(raw).hexdigest() == entry["sha256"],
                               "Diagnostic original receipt hash differs")


def pack_checkpoint(branch: str, sequence: int, predecessor: str | None, members: Iterable[tuple[dict, bytes]]):
    """Pack one original snapshot and its new original receipt pack wires."""
    _validate_identity(branch, sequence, predecessor)
    originals = []
    for member in members:
        common.require(len(originals) < MAX_MEMBERS, "Diagnostic checkpoint member count exceeds bounds")
        originals.append(member)
    _validate_members(originals)
    body = common.seal({
        "schema_version": SCHEMA, "branch": branch, "checkpoint_sequence": sequence,
        "parent_pointer_id": predecessor,
        "members": [{"ref": ref, "wire_base64": b64encode(wire).decode("ascii")} for ref, wire in originals],
    }, "envelope_id")
    raw = canonical(body)
    common.require(len(raw) <= MAX_JSON, "Diagnostic checkpoint exceeds decoded limit")
    wire, ref = _wire(raw, originals[0][0]["tag"], False)
    common.require(len(wire) <= SNAPSHOT_MAX_WIRE, "Diagnostic checkpoint exceeds encoded limit")
    return PackedCheckpoint(ref, wire)


def unpack_checkpoint(checkpoint: PackedCheckpoint, *, branch: str, sequence: int, predecessor: str | None):
    """Recover the original references and exact compressed wires for readback."""
    _validate_identity(branch, sequence, predecessor)
    common.require(len(checkpoint.wire) <= SNAPSHOT_MAX_WIRE, "Diagnostic checkpoint exceeds encoded limit")
    body = _decode(_unpack(checkpoint.wire, checkpoint.reference, MAX_JSON, False))
    common.exact(body, {"schema_version", "branch", "checkpoint_sequence", "parent_pointer_id", "members", "envelope_id"},
                 "diagnostic checkpoint envelope")
    common.check_seal(body, "envelope_id")
    common.require(body["schema_version"] == SCHEMA and body["branch"] == branch
                   and type(body["checkpoint_sequence"]) is int and body["checkpoint_sequence"] == sequence
                   and body["parent_pointer_id"] == predecessor, "Diagnostic checkpoint identity differs")
    encoded = body["members"]
    common.require(type(encoded) is list and 2 <= len(encoded) <= MAX_MEMBERS, "Diagnostic checkpoint member count exceeds bounds")
    members = []
    for item in encoded:
        common.exact(item, {"ref", "wire_base64"}, "diagnostic checkpoint member")
        common.require(type(item["wire_base64"]) is str, "Invalid diagnostic checkpoint base64 member")
        try:
            wire = b64decode(item["wire_base64"], validate=True)
        except ValueError as exc:
            raise IntegrityError("Invalid diagnostic checkpoint base64 member") from exc
        members.append((item["ref"], wire))
    _validate_members(members)
    common.require(checkpoint.reference["tag"] == members[0][0]["tag"], "Diagnostic checkpoint archive tag differs")
    return members
