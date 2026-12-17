from unittest import TestCase

from multisport_lab.integrity import IntegrityError
from multisport_lab.sdv_archive_part_catalog import create_catalog, create_part, recover_scope, verify_append

TAG = "nml-nba-records-v1-202612"
FRONTIER = "b" * 64


def asset(character, *, tag=TAG, length=40):
    sha = character * 64
    return {"tag": tag, "sha256": sha, "name": f"object-{sha}.z", "bytes": length}


class PartCatalogTests(TestCase):
    def setUp(self):
        self.previous_page = create_part(TAG, [asset("a")])
        self.previous = create_catalog([self.previous_page], frontier="a" * 64)

    def test_recover_only_requested_canonical_partition(self):
        guarded = create_part(TAG + "-p01", [asset("b", tag=TAG + "-p01")])
        current = create_catalog([self.previous_page, guarded], frontier=FRONTIER, predecessor=self.previous)
        self.assertEqual(recover_scope(current, verified_frontier=FRONTIER, references=[asset("a")],
                                       pages={TAG:self.previous_page})["partition_pages_read"], 1)
        self.assertIs(verify_append(self.previous, current, {}, {TAG+"-p01":guarded}, verified_frontier=FRONTIER), current)
        with self.assertRaisesRegex(IntegrityError, "lacks|reproduce"):
            verify_append(self.previous, current, {}, {}, verified_frontier=FRONTIER)
        with self.assertRaisesRegex(IntegrityError, "frontier"):
            recover_scope(current, verified_frontier="a" * 64, references=[], pages={})

    def test_append_requires_prior_ref_even_if_successor_seal_is_valid(self):
        changed = create_part(TAG, [asset("a", length=39), asset("c")])
        current = create_catalog([changed], frontier=FRONTIER, predecessor=self.previous)
        with self.assertRaisesRegex(IntegrityError, "dropped or rewrote"):
            verify_append(self.previous, current, {TAG:self.previous_page}, {TAG:changed}, verified_frontier=FRONTIER)
        good = create_part(TAG, [asset("a"), asset("c")])
        successor = create_catalog([good], frontier=FRONTIER, predecessor=self.previous)
        verify_append(self.previous, successor, {TAG:self.previous_page}, {TAG:good}, verified_frontier=FRONTIER)
        with self.assertRaisesRegex(IntegrityError, "differs from canonical"):
            recover_scope(successor, verified_frontier=FRONTIER, references=[asset("a")],
                          pages={TAG:changed})
