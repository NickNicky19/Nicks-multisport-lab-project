import base64
from hashlib import sha256
import json
import unittest

from multisport_lab import sdv_archive_checkpoint_pack as packing
from multisport_lab import sdv_production_archive as archive
from multisport_lab import sdv_production_common as common
from multisport_lab.integrity import IntegrityError, canonical
from test_sdv_production_archive import TAG, snapshot_fixture


class OfflineCheckpointPackingTests(unittest.TestCase):
    branch = "records/sdv-prod-20261202-401910010-0123456789ab-s0"
    predecessor = "a" * 64

    def setUp(self):
        receipt = {"path": f"records/input_captures/{'a' * 64}.json", "sha256": sha256(b"first").hexdigest(), "bytes": 5}
        inner = common.seal({
            "schema_version": archive.PACK_SCHEMA, "protocol_id": common.PROTOCOL_ID,
            "entries": [{**receipt, "raw_base64": "Zmlyc3Q="}],
        }, "pack_id")
        self.receipt = receipt
        self.pack = self.wire(inner)
        self.snapshot = self.wire(common.seal({
            "schema_version": archive.SNAPSHOT_SCHEMA, "protocol_id": common.PROTOCOL_ID,
            "ledger_snapshot": snapshot_fixture([receipt]),
            "objects": [{"path": receipt["path"], "archive_ref": self.pack[0], "index": 0}],
        }, "archive_snapshot_id"))

    @staticmethod
    def wire(body):
        wire, ref = archive._wire(canonical(body), TAG, False)
        return ref, wire

    def read(self, packed, predecessor=predecessor):
        return packing.unpack_checkpoint(packed, branch=self.branch, sequence=2, predecessor=predecessor)

    def test_exact_wire_roundtrip_keeps_preexisting_refs_for_rollback(self):
        original = [self.snapshot, self.pack]
        packed = packing.pack_checkpoint(self.branch, 2, self.predecessor, original)
        self.assertEqual(self.read(packed), original)
        self.assertEqual(self.read(packed), self.read(packed))
        with self.assertRaisesRegex(IntegrityError, "identity"):
            self.read(packed, "b" * 64)

    def test_resealed_outer_cannot_introduce_changed_member_bytes(self):
        packed = packing.pack_checkpoint(self.branch, 2, self.predecessor, [self.snapshot, self.pack])
        raw = archive._unpack(packed.wire, packed.reference, archive.MAX_JSON, False)
        body = json.loads(raw)
        body["members"][1]["wire_base64"] = base64.b64encode(b"new receipt").decode()
        body = common.seal({k: v for k, v in body.items() if k != "envelope_id"}, "envelope_id")
        ref, wire = self.wire(body)
        with self.assertRaisesRegex(IntegrityError, "exact wire"):
            self.read(packing.PackedCheckpoint(ref, wire))

    def test_pack_outside_snapshot_and_duplicate_originals_are_rejected(self):
        unlinked = self.wire(common.seal({
            "schema_version": archive.PACK_SCHEMA, "protocol_id": common.PROTOCOL_ID, "entries": [],
        }, "pack_id"))
        with self.assertRaisesRegex(IntegrityError, "unrelated"):
            packing.pack_checkpoint(self.branch, 2, self.predecessor, [self.snapshot, unlinked])
        with self.assertRaisesRegex(IntegrityError, "duplicate"):
            packing.pack_checkpoint(self.branch, 2, self.predecessor, [self.snapshot, self.pack, self.pack])


    def test_rehashed_linked_member_still_must_contain_exact_original_receipts(self):
        pack = self.wire(common.seal({
            "schema_version": archive.PACK_SCHEMA, "protocol_id": common.PROTOCOL_ID,
            "entries": [{**self.receipt, "raw_base64": base64.b64encode(b"other").decode()}],
        }, "pack_id"))
        snapshot = self.wire(common.seal({
            "schema_version": archive.SNAPSHOT_SCHEMA, "protocol_id": common.PROTOCOL_ID,
            "ledger_snapshot": snapshot_fixture([self.receipt]),
            "objects": [{"path": self.receipt["path"], "archive_ref": pack[0], "index": 0}],
        }, "archive_snapshot_id"))
        with self.assertRaisesRegex(IntegrityError, "original receipt hash"):
            packing.pack_checkpoint(self.branch, 2, self.predecessor, [snapshot, pack])
