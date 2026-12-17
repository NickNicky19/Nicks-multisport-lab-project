"""Read-only synthetic 39-shard timing for PR CI, never production authority."""

from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter

from multisport_lab import sdv_production_archive as archive
from multisport_lab import sdv_production_common as common
from multisport_lab import sdv_production_store as store
from multisport_lab.integrity import IntegrityError, canonical
from multisport_lab.sdv_archive_checkpoint_pack import pack_checkpoint, unpack_checkpoint
from multisport_lab.sdv_archive_part_catalog import create_catalog, create_part, recover_scope

TAG = "nml-nba-records-v1-202612-p01"


def original(body):
    compressed, reference = archive._wire(canonical(body), TAG, False)
    return reference, compressed


def read_shard(index):
    import base64

    started = perf_counter()
    branch = f"records/sdv-prod-20261212-{3000 + index//3}-0123456789ab-s{index%3}"
    # Reconcile an independent partial checkpoint per shard with payloads
    # sized across the observed archive sample, without real private records.
    rng = Random(index)
    receipts, pack_entries = [], []
    for offset in range(24):
        content = rng.randbytes(1000 + rng.randrange(1200))
        hashed = sha256(content).hexdigest()
        row = {"path":f"records/input_captures/{hashed}.json", "sha256":hashed, "bytes":len(content)}
        receipts.append(row)
        pack_entries.append({**row, "raw_base64":base64.b64encode(content).decode("ascii")})
    receipts.sort(key=lambda row: row["path"])
    pack_entries.sort(key=lambda row: row["path"])
    count_by_role = {key: 0 for key in store.SLOTS}
    count_by_role[common.STATUS_SCHEMA] = len(receipts)
    size = sum(row["bytes"] for row in receipts)
    checkpoint = common.seal({
        "schema_version": store.SNAPSHOT_SCHEMA, "protocol_id": common.PROTOCOL_ID,
        "entries":receipts, "unpublished_entries":[], "records":len(receipts), "bytes":size,
        "capacity":store._capacity_summary(len(receipts), size, count_by_role),
    }, "snapshot_id")
    inner = original(common.seal({"schema_version":archive.PACK_SCHEMA, "protocol_id":common.PROTOCOL_ID,
                                  "entries":pack_entries}, "pack_id"))
    snapshot = original(common.seal({
        "schema_version":archive.SNAPSHOT_SCHEMA, "protocol_id":common.PROTOCOL_ID, "ledger_snapshot":checkpoint,
        "objects":[{"path":row["path"],"index":i,"archive_ref":inner[0]} for i,row in enumerate(receipts)],
    }, "archive_snapshot_id"))
    members = [snapshot, inner]
    packed = pack_checkpoint(branch, 1, None, members)
    if unpack_checkpoint(packed, branch=branch, sequence=1, predecessor=None) != members:
        raise IntegrityError("Synthetic cold replay did not recover exact member bytes")
    return packed.reference, len(packed.wire), perf_counter()-started


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path, required=True)
    options = parser.parse_args()
    t0 = perf_counter()
    # A fresh process per shard ensures results include startup and import work.
    with ProcessPoolExecutor(max_workers=16, max_tasks_per_child=1) as pool:
        results = list(pool.map(read_shard, range(39)))
    refs = [r[0] for r in results]
    page = create_part(TAG, refs)
    frontier = sha256(canonical(refs)).hexdigest()
    catalog = create_catalog([page], frontier=frontier)
    recovery = recover_scope(catalog, verified_frontier=frontier, references=refs, pages={TAG:page})
    receipt = {
        "lane":"DEVELOPMENT_ONLY_SYNTHETIC_COLD_PROCESS_DIAGNOSTIC",
        "shards":len(results), "worker_limit":16, "exact_wire_members":2*len(results),
        "elapsed_seconds":perf_counter()-t0, "max_checkpoint_seconds":max(result[2] for result in results),
        "median_compressed_bytes":median(result[1] for result in results),
        "max_compressed_bytes":max(result[1] for result in results),
        "scoped_partition_pages":recovery["partition_pages_read"], "catalog_id":recovery["catalog_id"],
        "sports_requests":0, "remote_archive_writes":0,
        "hosted_archive_transfer_or_queue_measured":False,
    }
    with options.receipt.open("x") as output:
        print(json.dumps(receipt,sort_keys=True),file=output)
    print(json.dumps(receipt,sort_keys=True))


if __name__ == "__main__":
    main()
