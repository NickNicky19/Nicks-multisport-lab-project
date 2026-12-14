from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from multisport_lab.integrity import IntegrityError
from multisport_lab.market_archive import make_partition, recover_partition, retain_partition


def observation():
    return {"sport":"NFL", "league":"NFL", "provider":"Owner export", "product":"Sleeper",
        "event_namespace":"espn", "event_id":"123", "subject_namespace":"site-player",
        "subject_id":"456", "category":"pass_cmp", "period":"UNKNOWN", "variant":"UNKNOWN",
        "threshold":"18.5", "side":"OVER", "price":{"unit":"ENTRY_MULTIPLIER","value":"1.74"},
        "availability":"UNKNOWN", "phase":"UNKNOWN", "source_observed_at":None,
        "first_seen_at":None,"retrieved_at":None,"issued_at":None,"scheduled_at":"2026-10-25T01:30:00Z",
        "actual_start_at":None, "source_body_sha256":"a"*64, "source_revision":"a"*40,
        "source_row_key":"players/1/props/5", "rules_revision":None, "source_fields":{"site_snapshot":"preserved"},
        "import_scope":"PRIVATE_REPLAY"}


class MarketArchiveTests(unittest.TestCase):
    def test_retains_conflicts_across_distinct_observations_and_idempotent_cold_readback(self):
        first = observation()
        second = deepcopy(first)
        second["source_revision"] = "b"*40
        second["price"]["value"] = "1.82"
        third = deepcopy(second)
        third.update(side="UNDER", price=None, availability="SUSPENDED")
        rows = [first, second, third]
        with tempfile.TemporaryDirectory() as folder:
            ref = retain_partition(folder, rows)
            self.assertEqual(ref, retain_partition(folder, rows[::-1]))
            self.assertCountEqual(rows, recover_partition(ref, next(Path(folder).glob("*.gz")).read_bytes())["rows"])
            self.assertEqual(len(list(Path(folder).iterdir())), 1)

    def test_invalid_bytes_scope_or_ambiguous_duplicates_are_rejected(self):
        row = observation()
        ref, wire = make_partition([row])
        with self.assertRaisesRegex(IntegrityError, "encoded bytes"):
            recover_partition(ref, bytes(len(wire)))
        with self.assertRaisesRegex(IntegrityError, "Duplicate"):
            make_partition([row, deepcopy(row)])
        with self.assertRaisesRegex(IntegrityError, "scope"):
            make_partition([row | {"import_scope":"UNKNOWN"}])
