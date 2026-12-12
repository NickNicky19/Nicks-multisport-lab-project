from unittest import TestCase

from multisport_lab.integrity import IntegrityError
from multisport_lab.sdv_archive_capacity_review import (closure_proof_eligible,
    project_archive, scoped_inventory_actions)


class CapacityReviewTests(TestCase):
    def test_counts_live_reserves_corrections_and_rollback_without_hiding_inventory_cost(self):
        body = project_archive(existing=3042, games=1341, objects_per_game=60, live_reservations=3250,
                               source_and_metadata=4096, corrections=3000, rollback=3000)
        self.assertEqual(body.objects, 96848)
        self.assertEqual(body.object_headroom, 3152)
        self.assertLess(body.full_inventory_action_headroom, 0)

    def test_scoped_inventory_validates_exact_frontier_and_bounded_requests(self):
        current = "2" * 64
        self.assertEqual(scoped_inventory_actions(40, current, current, exact_asset_reads=780, per_part_receipt_pages=3), 902)
        with self.assertRaisesRegex(IntegrityError, "head differs"):
            scoped_inventory_actions(40, current, "3"*64, exact_asset_reads=780, per_part_receipt_pages=3)
        with self.assertRaisesRegex(IntegrityError, "exceeds"):
            scoped_inventory_actions(40, current, current, exact_asset_reads=880, per_part_receipt_pages=3)

    def test_correction_deadline_pending_attempts_and_remote_identity_block_closure(self):
        params = dict(at="2026-12-13T01:00:00Z", correction_closes_at="2026-12-13T00:59:00Z",
                      archived_head="a"*64, independently_recovered_head="a"*64,
                      pending_corrections=0, unresolved_attempts=0)
        self.assertTrue(closure_proof_eligible(**params))
        for changes in ({"at": params["correction_closes_at"]}, {"pending_corrections":1},
                        {"unresolved_attempts":1}, {"independently_recovered_head":"b"*64}):
            self.assertFalse(closure_proof_eligible(**(params|changes)))
