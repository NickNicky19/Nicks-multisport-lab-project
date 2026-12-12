# NBA archive capacity 001

The active production archive stays on its registered v1 writer and reader.
The exact-wire pack here is an offline diagnostic. Monthly release rollover in
PR #65 preserves exact object identities within a month and addresses the
1,000-assets-per-release limit. The lifetime object limit is a separate
constraint.

## Measured base and planning sensitivities

The last full census counted 3,042 unique assets and 44,729,742 compressed
bytes across seven GitHub releases. The subsequently rechecked December base
release still held exactly 1,000 assets and 16,403,287 bytes. The dated active
registry carries liabilities for 68,163 objects across 99 shards. At the last
frontier, another 39-shard reserve for one comparable slate would consume
25,545 slots and leave 3,250. These latter quantities are reservations.

An offline replay of 62 shard histories recovered a reference inventory of
1,886 unique objects totaling 29,402,021 wire bytes. Rehashed 1,376 available
objects byte-for-byte. The remaining 510 lengths and hashes were verified from
the original sealed Git histories. Across 20 games with complete three-shard
inventories, the counts were 48 minimum, 95 median and 108 maximum. The
minimum game had no grades. Among the 17 with at least one grade per shard,
the minimum, median and maximum were 90, 96 and 108.

| Planning sensitivity | Games | At 95 objects per game | At 108 objects per game |
| --- | ---: | ---: | ---: |
| Large slate | 15 | 1,425 | 1,620 |
| Seven consecutive 15-game days | 105 | 9,975 | 11,340 |
| Thirty consecutive 15-game days | 450 | 42,750 | 48,600 |
| Full regular season | 1,230 | 116,850 | 132,840 |
| Upper-bound playoff series games plus play-in | 111 | 10,545 | 11,988 |

These are sensitivities for new shard objects. Add the existing frontier,
source packs, partially completed writes, index and operational metadata,
reserve for corrections and historical obligations separately. At the observed
median, the frontier plus one regular season reaches 119,892 objects. This
exceeds the current 100,000-object ceiling. A full count with 100 entries per
request requires at least 1,201 client actions including release inventory,
before any data transfer. The current action cap is 1,000. The populated
monthly-part layout would consume approximately 1,320 inventory actions.

## Offline exact-wire verification and migration gate

The diagnostic pack binds a branch, sequence and predecessor to an original
snapshot and its new receipt pack references. It verifies both the outer seal
and each original compressed hash, original schema, receipt-pack relationship
and applicable byte limits. It preserves both original compressed byte
streams and can reproduce the original format without regenerating receipts.
On all 134 contiguous checkpoints for which both raw members and predecessors
were available, the candidate packed two objects into one within 128 KiB
encoded and 1 MiB decoded. The measured median wire size is 30,822.5 bytes
and the maximum is 72,333 bytes. All round-tripped exactly and rejected a
resealed outer envelope with changed inner bytes under optimized Python.

A future candidate may write immutable packed checkpoints and a bounded
authenticated part inventory. First stage it as an additional artifact under
a separate reviewed nonproduction policy. Keep all v1 roads and references
readable. Compare each new pointer with its original predecessor and complete
recovery, including grades, partial write obligations and correction
histories, before admitting any v2 pointer. Test rollback by reading the
unchanged v1 frontier, then materializing the exact v1 wire objects of any
acknowledged newer v2 checkpoint into permitted capacity. Reject a rollout if
either execution mode cannot see all acknowledged records or capacity cannot
cover both representations during recovery. Do not remove originals to
achieve the rollout.

A 60-new-object/game design sensitivity across 1,341 regular and maximum
play-in/playoff games plus the retained frontier leaves 16,498 slots. The
remaining slots must cover shared inputs, inventory, documented failures and
receipts, correction reserve and any extra retained seasons. This is a
budget target requiring measurement. It does not replace the currently
registered shard reserve.

Production gates still required are a reviewed complete inventory and
capacity policy, versioned scoped readers and writer, cold concurrent timing
on a near-frontier 39-shard slate, season-scale reconciliation with
page/action limits, and a hosted recovery and rollback canary. The local
134-pair replay establishes exact preservation for the measured records.
It leaves 809 older checkpoints outside the paired fit sample and supplies
no hosted throughput evidence.

## December 12 candidate partition and migration replay

The offline part catalog binds each release partition to its exact page,
aggregate counts and a separately recovered frontier. Readers check only
partitions containing their requested originals. A successor must retain
previous edges, exact bytes, unresolved attempts and corrections. A scoped
read checks each requested original reference. It does not infer absence from
an incomplete catalog. Old format readers and v1 wire stay available. Tests
exercise changed heads, rewritten members, missing changed pages, bounded
reads and an early correction-window closure rejection.

A changed partition can append new objects only. Persist the complete old
frontier first, write and independently read back the new immutable body and
its indexes, validate successor subset and budgets, and only then install the
new exact registry pointer. Before the correction deadline or with unacknowledged
attempts, grant zero closure credit. A repair retains the same source references
and hashes. The rollback exercises recovered exact v1 bytes. Full operational
rollback still needs a hosted, concurrent rehearsal with the exact selected
writer capability.

A private local rehearsal ran 39 retained original first checkpoints in
fresh processes with a limit of 16 workers. It independently recovered all
78 component objects in approximately 10.28 seconds, with median compressed
size 40,217 bytes and maximum 47,466. A separate synthetic 39-shard diagnostic
runs in draft PR CI without release writes or sports inputs. It is a cold
compute/profile bound for the tested checkout. It supplies no hosted archive
transfer, retry latency, Git acknowledgment or production queue measurement.

Include correction/live/source/rollback assumptions instead of treating
remaining 3,250 slots as permanent free storage. An illustrative full season
plus maximum postseason/play-in (1,341 games), the observed 3,042 originals,
3,250 live slots, 4,096 source/metadata slots, 3,000 correction and 3,000
rollback slots requires 96,848 objects at 60 per game. The full-part inventory
would require 1,078 requests, exceeding the existing 1,000-action guard. At
55 per game the same sensitivity uses 90,143 objects and 1,004 full-inventory
requests. These assumptions are design sensitivities. The current active
reserve is 68,163 before safe retirement. The prototype grants no new credits
and no approval for production.

A real hosted archive exercise still needs a bounded isolated diagnostic
authorized for its transport and exact candidate. Close the proof by comparing
the same exact original and successor frontiers after cold reboot, measuring
the aggregate transfer and acknowledgment clocks on a realistic parallel
workload, verifying idempotency and controlled partial writes, and demonstrating
that active correction, rollback, shared source and historical liabilities
remain covered under both established object and request ceilings.
