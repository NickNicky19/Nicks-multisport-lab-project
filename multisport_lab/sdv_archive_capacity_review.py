"""Offline planning arithmetic and conservative closure review for archive sizing."""

from dataclasses import dataclass
from math import ceil

from .integrity import IntegrityError, utc
from .sdv_production_common import sha

GLOBAL_OBJECT_LIMIT = 100_000
CLIENT_ACTION_LIMIT = 1_000
RELEASE_PART_ASSETS = 900
ROWS_PER_REQUEST = 100


@dataclass(frozen=True)
class ArchiveProjection:
    objects: int
    part_inventory_requests: int
    total_inventory_requests: int
    object_headroom: int
    full_inventory_action_headroom: int


def project_archive(*, existing: int, games: int, objects_per_game: int,
                    live_reservations: int, source_and_metadata: int,
                    corrections: int, rollback: int) -> ArchiveProjection:
    """Calculate capacity without silently dropping simultaneous obligations."""
    counts = (existing, games, objects_per_game, live_reservations,
              source_and_metadata, corrections, rollback)
    if any(type(count) is not int or count < 0 for count in counts):
        raise IntegrityError("Archive planning counts must be nonnegative integers")
    total = existing + games * objects_per_game + live_reservations + source_and_metadata + corrections + rollback
    full_parts, partial = divmod(total, RELEASE_PART_ASSETS)
    release_count = full_parts + bool(partial)
    # A full API page requires an extra empty page to acknowledge its end.
    part_requests = full_parts * (RELEASE_PART_ASSETS // ROWS_PER_REQUEST + 1)
    if partial:
        part_requests += partial // ROWS_PER_REQUEST + 1
    inventories = part_requests + release_count // ROWS_PER_REQUEST + 1
    return ArchiveProjection(total, part_requests, inventories, GLOBAL_OBJECT_LIMIT - total,
                             CLIENT_ACTION_LIMIT - inventories)


def scoped_inventory_actions(numbered_parts: int, circuit_head: str, observed_head: str, *,
                             exact_asset_reads: int, per_part_receipt_pages: int) -> int:
    """Count scoped recovery reads against an exact, independently authenticated head.

    This helper supplies no registered write capability. A changed or incomplete
    catalog requires reconciliation by an admitted writer before using its totals.
    """
    if sha(circuit_head) != sha(observed_head):
        raise IntegrityError("Scoped archive catalog head differs")
    limits = (numbered_parts, exact_asset_reads, per_part_receipt_pages)
    if any(type(count) is not int or count < 0 for count in limits) or per_part_receipt_pages < 1:
        raise IntegrityError("Scoped archive request counts are invalid")
    # Independent registry header, catalog and every declared page are charged.
    actions = 2 + numbered_parts * per_part_receipt_pages + exact_asset_reads
    if actions > CLIENT_ACTION_LIMIT:
        raise IntegrityError("Scoped archive action plan exceeds the fixed limit")
    return actions


def closure_proof_eligible(*, at, correction_closes_at, archived_head: str,
                          independently_recovered_head: str,
                          pending_corrections: int, unresolved_attempts: int) -> bool:
    """A planning gate only. Credit no reclaimed reserve without full remote replay."""
    if any(type(count) is not int or count < 0 for count in (pending_corrections, unresolved_attempts)):
        raise IntegrityError("Invalid closure obligation count")
    same_head = sha(archived_head) == sha(independently_recovered_head)
    return (utc(at) > utc(correction_closes_at) and same_head
            and pending_corrections == 0 and unresolved_attempts == 0)
