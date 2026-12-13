# December 13 NBA native operations review

Candidate branch `implementation/nba-native-readback-20261213` is based
on the unchanged draft PR #68 head `6dfc7011fdc500db8a5251f1e17a29a1c939353b`.
Protected native main and Pages build were `538a9604a335f022ce8fdf336f68136b6a7f7396`.
All remote work here was read-only. The separate owner-private December 12
task, archives, model versions and experiment registrations were preserved.

## Run inventory and cause

Run #184 `49083469954` executed 34 grading jobs. All 28 failed at
the run authorization gate before opening original records. For every one,
both retained and checksum-verified REST responses reported `queued` while
the job was executing. The final samples were about 300–322 seconds after
the recorded run start. The six successful worker reports had zero new
outcomes and grades. They had 53 pending player rows and six untimely
originals on one worker. The finish job also returned partial/failure.

All 11 failed grading workers in #183 similarly saw `queued` twice, even
over five hours after the recorded run start. Two separate native issuance
workers exhausted the fixed 300-second original deadline. Their exact
snapshots retain 24 admitted forecasts apiece, plus two and six late
originals respectively. Six and two other records were never issued.
The held capture job retained four complete original request sets and
reported nine failed shard-recovery refresh ticks. Its generic summary
does not identify nine distinct failed inputs. The candidate records the
exact number of failed shards per refresh and bounded branch/error details
for the first four, while preserving the existing input window.

The real #184 preparation artifact `16663152871` retained HTTP 403 on the
first schedule publisher metadata request at 07:46:18 UTC. The exact body
identified GitHub's anonymous API rate limit, before roster or schedule bytes
were requested for that plan. This is separate from the queued run-status
failure. A finite six-GET final capture then recovered both publisher files
at 07:47:54 UTC. That edition still labeled all four December 12 games with
native forecasts `STATUS_SCHEDULED` and had no player rows for those events.
The grade-preparation step is selection/readback only. Its zero source
captures are by design and do not override the earlier final capture.
The candidate retains a bounded 403/rate-limit diagnostic. The anonymous
transport, two registered planning attempts and the zero-retry per-source
contract stay in place. An authenticated publisher transport would need a
separately reviewed source boundary and quota. Do not borrow the private
task's allowance.

The exact December 11 s1 branch returned ref-not-found in both the Git
inventory and contents API. Its registry task has no acknowledged snapshot.
Retain this as missing evidence. Four changed heads were attempted per
reconciliation, with one failure and three deferred at #184 finish. Keep
the rotating cursor and review real recovery throughput before enlarging
the concurrency or archive envelope.

## Safe code changes

The run endpoint is still required for repository, workflow, branch, SHA,
attempt, actor, event and clock. A scheduled grade worker receiving an
otherwise valid queued original may spend its one second read on the exact
GitHub Actions job, identified by the hosted `job.check_run_id`. The job
must bind the same run/attempt, SHA, branch, stable matrix name and executing
step. The step must be independently observed running within two minutes of
its recorded start. The capability is limited to the exact task digest and
registry-bound final input, within the same process. No stored forecast
authority can be minted from this job-only evidence. Terminal, mismatched,
old or malformed responses fail closed. The two-read/60-second budget
stays in effect, and pregame, source and dispatch authority are unchanged.

Schema-v2 publication validation now fetches the dated summary descriptor
asset, enforces exact byte length/hash, checks the combined budget before
each request, and reuses full typed replay. The archived verification proof
is cold-read before acknowledging the registry. The current hosted verifier
never copied the summary into its temporary directory, which explains the
run #183 finish error. Valid deployment and canonical registry acknowledgment
are distinct.

Forecast-worker telemetry separates shared law setup, pair generation and
verification, local original serialization/persistence, total checkpoint
time, snapshot packing, archive PUT time, its actual upload sub-time,
Git pointer push and independent readback. Time is measured while the
same original deadline continues running. The exact failed-shard forensic
replay measures local compute and packing and cold real archive readback.
Actual historical hosted upload versus push times are unavailable in the
old receipts. A timed hosted observation with the reviewed candidate is
required before claiming improved latency or quota headroom.

## Current evidence and cutover

The actual registry commit `ea5ee2a9e58a244819f48c91ac8f60ae030d982c`
retains ten complete issuance-shard acknowledgments on four native events.
The original 3,646 bytes on numbered release `nml-nba-records-v1-202612-p01`
again match SHA-256
`f87673f3283c828060e56410fcfdcb3ca6075969c0a30c5cd2f2a1bc8c669a45`.
Use typed readbacks to distinguish acknowledged final-source handling from
numerical grade counts. Ten acknowledged shards across three UTC plan dates
cold-recovered 86 distinct older grade records and 43 outcomes (72 scored,
14 DNP). Of these, 70 older grades were already independently recovered
after #183, and 16 came from one December 4 shard. The three acknowledged
December 13 UTC shards had zero outcomes and grades. The new source did not
resolve the December 12 native grades. The public deployment `49084380045` and exact artifact
`16663738341` were verified. Static 19 files, 23 content-addressed JSON
files, and 415 typed rows validated. The public product still has 272
retained forecasts, 264 eligible (132 player-games, four games), eight
late exclusions and zero rolling grades. Its earlier 834 grades remain a
dated checkpoint. The fixed panel is 26,645 appearances ending April 14.

Four December 13 Central events at 14:00, 14:30, 16:00 and 17:00 CST already
have protected exact plans and no held workers or input references as of
13:45 UTC. Their capture opens at 17:30, 18:00, 19:30 and 20:30 UTC,
respectively. New capture closes at T105, then the original T90–T75
issuance windows are 18:30–18:45, 19:00–19:15, 20:30–20:45 and
21:30–21:45 UTC. The 18:00 and 20:00 CST games belong to December 14 UTC,
whose plan is still absent after one failed attempt. Its planning gate
closes at 21:30 UTC today. No new dispatch or deadline replacement.
Refresh evidence is the retained 07:47 source edition, which cannot
prove later fixture changes. A scheduled run during each relevant window
remains necessary. Do not land against those protected opportunities.

The separate private finals task was enabled at its original 13:30 UTC
wake. At 13:54 UTC no wake was logged and no attempt or final receipt was
present in the inherited workspace. The approved source window stays open
until December 19 at 22:00 UTC. This audit left the task and all six GETs
untouched. A registry final-source capture cannot stand in for its approved
private capture or original plan.

## Older drafts

- PR #8 at `dec5cc9fa397332244985bea8815bd9a89ea264e` supplies factual pilot
  receipts and provenance. The October cycle is expired and independent.
- PR #9 at `d68015778ab452c94db0385c471de663e830efec` preserves DEV005
  benchmark and count-support code. Its frozen results inform S95 design
  without duplicating scoring or activating its original challenger.
- PR #12 at `709c39e6ce3312663f2bd98457f5f46d63ae2124` is already in main's
  ancestry. Reuse the paired delivery, exact source receipts and permitted
  display. Its inactive OPS002 and offer-specific blockers remain.
- PR #20 at `209d12456f6bba752392f69ed1f2773ef0dc14c5` has private
  MovioOdds/Sleeper import and exact period/product data-quality work.
  Reuse reviewed parsing ideas for a future source-specific review. It
  does not grant current or historical quote rights.

Before any release or activation, use the separate guarded exact-head
decision, verify protected windows and source binding cutover, and confirm
the first real run's authority/throughput and subsequent acknowledged
publication. PR #68 remains untouched.
