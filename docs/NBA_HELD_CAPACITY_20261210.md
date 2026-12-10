# NBA held coordinator capacity, December 10, 2026

This is a profile of the December 10 Central slate and a local candidate for
later execution. The original registration, capture and issuance clocks,
source limits, original proof gates, complete player membership and sole
registry writer remain in force.

## Observed run

Run #180 prepared 15 held shard jobs for five of 13 games and 39 original
shards. The other games retained seven complete-event slot exclusions and one
horizon exclusion. The 15 working processes began between 20:03:22 and
20:03:32 UTC. Their elapsed durations were 6,152.24 to 10,624.02 seconds.
Summing the durations gives 29.38 worker-hours of elapsed occupancy. These are
wrapper durations and exclude the capture job. Hosted billing minutes, proxy
time and source-process CPU time were unavailable.

The four-game source attempt began at 21:30:21 UTC. Its six HTTP response
receipts completed by 21:30:27.963 UTC. Its verified source snapshot and
12 task bindings survived. Of the 12 workers that attempted PREPARE, local
input-receipt to local-failure status took 8.95 to 36.87 seconds. Eleven
independent original input recovery clocks were 11.93 to 17.85 seconds after
their local input receipts. Those clocks precede the separate completion-proof
checkpoint. Exactly two shards have the completion proof on the latest
recovered Git pointers. No worker started native generation, so genuine
forecast generation time and production throughput remain unmeasured.

The December release had 1,000 assets and 16,403,287 encoded bytes. GitHub
documents a 1,000-asset limit per release. Twelve PREPARE uploads lost
acknowledgment at that release, including eight input completion packs, two
snapshots and two intent packs. Three later workers had no input at T90.
No later capture request survives in the artifact. The first four-game capture
used the entire six-request ledger found there. Capture, grade preparation and
finish later reported distinct missing archive objects. The incomplete final
capture report narrowed diagnosis because it lost the preceding phase details.
[Run #180](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/48634841548)
[GitHub release storage limits](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases#storage-and-bandwidth-quotas)

## Candidate process fixes

The held capturer gives its unresolved eligible input windows exclusive priority.
Final collection, archive catalog refresh and publication checks wait until
those input windows are resolved, missed or close. A missed earlier event stays
in the coverage report while still-eligible later held events can continue.
A failed registry checkpoint can have progressed beyond the last acknowledgment
and stops that writer until independent recovery. A timed-out read-only worker
poll or a transient archive response can use a later existing poll slot while
still before T90. Returned worker reports preserve the original failing phase,
the actual safe error, references and any partial receipts. A failed status
checkpoint cannot erase the phase error or turn the local projection into a
known remote inventory.

The fresh input start is checked again after the durable reservation and on the
first source request. A reservation finishing after T105 allows no source
request from that attempt. Remaining source requests and completion retain
their original T90 boundary. The failed attempt's reserved request allowance
remains retained. An exact registered capture can recover after a different
game caused a day-wide input error. The same event cannot get a replacement
capture based only on that other error.

## Remaining capacity

The ordinary held batch admits at most 16 whole shard slots within 21,000 seconds.
This actual schedule's 39 shards are 3 per game. Even if every game were in
horizon, a single batch can cover at most five full games with one unused shard
slot. Overlapping events cannot be assumed available to a later globally
serialized run. In this run, Toronto–Milwaukee and Portland–Dallas reached their
T105 boundaries while the original global run still held its lock. Oklahoma
City–Phoenix, the three 03:00 UTC games and Houston–LA Clippers had later windows.
A forecast for any of them still requires genuine admitted receipts. 

The independently recovered registry held 99 active shards with 68,163 reserved
objects and 9,505,538,048 reserved bytes. At 655 objects and 71,647,232 bytes per
unopened shard, another 39-shard date needs 25,545 objects and 2,794,242,048 bytes
before new source and metadata allocation. The three known full releases occupy
at least 3,000 objects. Using that floor leaves at most 3,292 uncommitted objects
after the extra slate and excludes any other archive contents. Releasing
unused obligations requires actual lifecycle evidence. Numbered releases
can address the per-release ceiling, while the unchanged whole-archive
100,000-object ceiling continues to bound concurrent reserves.

A subsequent scheduling candidate can simulate a new worker only when the
original worker's durable state establishes safe ownership, fit capture and
readback in the original per-event clocks, and count the GitHub actions, bytes,
object slots and remaining weekly grading obligations together. Complete-event
coverage is still unproven. Validate queue latency and overlaps on at least
one 39-shard test including a rolling overlap and a subsequent scheduled run,
before accepting the architecture for a full slate. No additional scheduler
or writer was installed here.
