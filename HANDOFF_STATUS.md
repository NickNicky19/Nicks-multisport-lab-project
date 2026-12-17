# Implementation handoff status

## December 17 UTC — retain publication checks after partial capture

Scheduled run 50144555775 on 538a9604a335f022ce8fdf336f68136b6a7f7396
retained the T150 reservation at e8967c9bd34af67ce9f157c5c0bc16cc2dae094f
and failure at 0f961b2a01f679fdb4edd103e537a2c38148834b. The exact
failure pack 2d8fad2e25d1f83e27e16a0de15aad1fe66005014230c5078271e832b657ad4b
records schedule metadata HTTP 403 on request one for event 401910132
at 23:30:22 UTC. Its 278-byte body was excluded from public archival.
The cause of the 403 needs the original body. Preserve all six reserved
requests, the failed attempt and the earlier 56 recovered originals.

The existing held loop waited for an input it could no longer request,
then treated the last missing event as the entire batch. Two synthetic
regressions failed before ca61f961b96e5e4eb971e2611699d0cc77b05a96.
The fix in multisport_lab/sdv_production_held.py allows earlier bound
peers to reach normal refresh and publication checks once no new window
or recoverable input remains due. An ambiguous checkpoint still stops
the writer. No extra collection, replacement or timing change.
tests/test_sdv_production_held.py covers the two-hour event separation
and a restart after the last new-capture deadline.

PYTHONPATH=tests:. python3 -B -O -m unittest test_sdv_production_held
passed 29 tests. python3 -m multisport_lab.demo passed. The parent
fa57798982e532f6b03ad3fc69f3da8ca98066a1 passed hosted build 50181442082.
Check the revised draft head separately. At 23:33 UTC production was
still on the prior release. Run 194 was active and 195 pending. Recheck
the writer, frozen plans, outstanding receipts and approvals before any
cutover. Require a subsequent genuine scheduled run and served proof.

## December 17 UTC — scheduled delivery audit and draft repairs

Base for this draft update is PR 72 at bbfd709d3bfddaa0126e03818f4d66502a768ea0.
The served build, Pages run 50095964648 and main matched
538a9604a335f022ce8fdf336f68136b6a7f7396. Registry checkpoint
694c2593b6024af1fe29a9a5620f45e8fe21efaa was read independently.
At 22:54 UTC the draft verifier recovered the public v2 index, 15 pages
and the recovered summary. All 19 static files matched Git. The writer
had no corresponding durable publication proof at this checkpoint.

Scheduled runs 183–193 ended in failure. Across 183–194 the median gap
in run creation was 11.26 hours despite the quarter-hour cron. In 188–190
a zero-event UTC December 10 plan aged from its early creation clock
before its archive date. The registry refused to drop it without a pointer.
In 193 all 22 failed grading jobs and in 194 six failed forecast workers
reported the status mismatch with identical run reads. The draft keeps
the exact grading-job path and switches the existing bounded second run
check to the exact attempt URL. A queued run by itself still fails.
Empty days are held through their calendar retention period and archived
with independent readback. A Git timeout now identifies its phase and verb.
Publication stores proof for a prior dispatch before considering a new
content identity in the same pass. Uncertain acknowledgment stops dispatch.

Run 50144555775 was still active at the checkpoint. Two remote heads for
event 401910131 validated 56 eligible bundles for 28 players, including
24 on the worker reporting Git timeout. The timeout operation itself was
not in the old error message. No originals for 401910130 were recovered.
The later 401910132 window and writer remain protected. Do not cut over
on a clock alone. Recheck all active/queued work, plan bindings, partial
originals and acknowledgments before a separately authorized release.

The next UTC December 19 partition includes 12 Friday Central games
plus one Saturday Central game in the December 17 21:30 UTC retained
edition. A read-only stress check found 460 active roster entries and
39 shards. At 23:09 UTC 3,976 physical objects plus 73,483 reserved plus
25,545 projected exceeded the ceiling by 3,004. Six untouched December
16 shards passed the remote-absence precheck. Cold archival could leave
925 slots before further writes. Actual new plan and capacity must be
rechecked. One held batch still fits only five of these three-shard games.

December 12 Central rolling results have 75 scored, 16 DNP and 41 pending
player-games. Eight late bundles remain excluded. Retained evidence
supports 13 additional player-games in an isolated local copy. The new
locked grading pass uses one validated inventory for distinct subjects,
preserving full per-write validation. A cold read of 147 local originals
and replay receipts retained all 26 additional grades with no duplicate
or changed file. This does not acknowledge any native write.

Changed sdv_production_coordinator, sdv_production_runner and
sdv_production_remote under multisport_lab and corresponding tests.
web/production.mjs now reuses immutable parsed originals per exact row
and wire string, with mutation isolation in web/tests/production.test.mjs.
Chromium replay of identical public assets at 1440 and 390 pixels verified
Games, Performance, Props history and NO_ACTION. The Games first heading
took 30.66/22.19 seconds on the served version and 3.62/3.79 seconds
on the candidate in this local check. These are single measurements.

Local checks included python3 -m unittest discover -s tests -v (1,311
passed during development), python3 -m multisport_lab.demo and
node --test --test-isolation=none web/tests/*.test.mjs (173 passed).
PYTHONPATH=tests:. python3 -B -O -m unittest with the runner, recovered
summary, remote and empty-day regression passed 69 checks. The final
coordinator and held suites passed 68 optimized checks separately.
Require full hosted CI on the final head. No production mutation,
source collection, model change or activation took place in this audit.
Next verify the draft in review, then require a safe cutover and actual
scheduled issuance, grading, cold recovery and served proof.

## December 14 audit — native archive headroom, grading and quote integrity

Audit ZIP SHA-256 `87a8b47518b3f1475ce41c355437442296c083f37701fd749aa4a607dd2fec50`.
Both manifests and the packaged NBA public reconciliation passed. Remote main
at audit `538a9604a335f022ce8fdf336f68136b6a7f7396`, PR 68 draft
`6dfc7011fdc500db8a5251f1e17a29a1c939353b`, PR 70 draft
`3be76d86e9c287188ca865bf81483dc1a84bf9ae`. This candidate advances PR
70's ancestry on an isolated branch and has no original-forecast records.

Run 186 did retain the planning source pack at 10:46:35 UTC. Its archived
originals independently replayed to 11 events, 390 candidates, 33 shards.
The exact post-capture registry `62ab4299ee358ebe8108f0f718a9ac7d43d91cba`
reserved 76,028 slots over 114 shards. An unopened shard adds 655 slots and
71,647,232 bytes. At least 3,652 objects in the independently read inventory
were already created by the registry checkpoint. With the requested 21,615
additional slots, that yields at least 101,295 objects against the unchanged
100,000. The later registry after grading reserved 75,618 slots. Its replay
with 3,692 physical objects totaled 100,925. Byte ceilings were not binding.
No source clock was replaced and the diagnostic replay made no forecast.

The UTC Dec 8 and 9 plans carry 18 untouched shards, no held tasks, no
matching INPUT or FINAL reservations and no remote records heads. The
candidate retires only such fully expired plans within the bounded attempt
inventory. It verifies the original plan and complete shard inventory,
requires an exact remote absence check in the single hosted writer, and
archives and independently reads the exact former active-day bytes before
committing a reduced registry budget. Any evidence of worker activity or
read failure leaves that day funded. A failed planning probe restores the
previous obligations so grading can continue. The measured audit frontier
would leave 10,863 slots after this plan and two extra day objects, before
further metadata writes. This remedy has no effect on the larger full-season
packing and cold hosted throughput requirements.

All 27 failed #185 and 25 failed #186 worker logs show the run-status
mismatch. The existing PR 70 exact grade-job fallback and schema-v2
publication readback carry forward. The served build was still main.
Independent live readback validated all 14 data pages and the recovered
summary, with 264 eligible, eight late excluded, 132 scored model grades
and 30 DNP grades. The live registry publication had no native
acknowledgment. The selected PR 70 audit pricing patch keeps a valid
identical same-instant mirror pair and rejects an explicitly LIVE source
row from a pregame statistical comparison. The pinned evaluation rules and
actual-line qualification remain unchanged. No real-line rescoring was
admitted from the synthetic regression.

Next operating action is exact-head guarded review after hosted CI and an
updated cutover check. Run the actual production coordinator and verify
durable grade, original forecast and served publication receipts before
claiming successful operation. Private readback data and the shared-market
archive backfill remain outside Git.

Updated: December 13, 2026 (UTC).

## December 13 at 14:42 UTC — independent finals and review branch

Draft PR #70 runs hosted CI for the NBA recovery patch on top of exact draft
PR #68 `6dfc7011fdc500db8a5251f1e17a29a1c939353b`. The first pushed repair
head was `8abb948959540d83dc0464f52fb1888dfd3da6d6`. Main has not moved.
Keep the protected daily writer on its original source until all current
plans close or finish. Automatic approval review rejected dispatching the
live coordinator during the audit. No duplicate automation was created.

Private December 12 grading was recovered via the existing exact pinned
runner after the scheduled wake remained unobserved and its run-now tool
returned an invocation-level 404. The protected exclusive reservation
consumed the authorized six GETs with zero retries. Eight event grades cold
replayed and restarted byte-for-byte. All 720 original player-method bundles
were preserved. Common appearance scoring covers 157 of 240 player-games,
with 28 DNP and 55 pending missing rows. Forty team-method grades were
independently recovered. Owner-private outcomes and results stay private.

Admitted historical team-box Parquets for ending years 2024, 2025 and 2026
were obtained as exact publisher-advertised CC BY 4.0 data release bytes,
six GETs on a separate approval scope, zero retries. The unchanged G1 law
now evaluates the four-season historical team targets alongside G0/G2 and
the earlier-only controls. Three inconsistent possession pairs and one
missing total-turnover count remain excluded from G1 inputs. None was
filled with a player-sum surrogate or zero.

An absent exact remote branch no longer consumes a typed readback slot,
and an unavailable original no longer blocks final-source capture when a
subsequent eligible original independently justifies it. The historical
failure remains scored as a failure and rechecked on the next inventory.
The H1 draft can select today's acknowledged final pack from a cold
registry, normalize without collecting, and check an independent witness
against the exact pre-midnight freeze. Daily writer connection, witness
service approval and archive policy remain pending. The explicit source,
publication, retention and acceptance gates are recorded in
`docs/NBA_DAILY_OPERATING_RELEASE_SCOPE_20261213.md`.

## December 13 at 13:55 UTC — native readback repairs and fresh-history candidate

Prepared local `implementation/nba-native-readback-20261213`, based on
draft PR #68 head `6dfc7011fdc500db8a5251f1e17a29a1c939353b`.
Current `main` and served Pages build remain
`538a9604a335f022ce8fdf336f68136b6a7f7396`. The new implementation is in
`sdv_production_runner.py`, `sdv_production_{archive,coordinator,forecasts,held,remote}.py`,
and `nba-operations.yml`. Companion scripts `prepare_nba_h1_history.py`
and `backtest_nba_team_references.py` run offline research and typed archive
readback. See `docs/NBA_NATIVE_REVIEW_20261213.md`,
`docs/NBA_DAILY_HISTORY_REFRESH_READINESS_20261213.md` and
`docs/NBA_TEAM_HISTORICAL_REFERENCE_001.md` for exact evidence and cutover.

All 28 of run #184's 34 failed grading assignments encountered two queued
run responses while executing. All 11 grading failures from #183 have the
same observed mechanism. Run #184 plan preparation separately hit GitHub
anonymous metadata rate limiting. Its six-GET final edition lacked final
data for the four native events. Two #183 worker shards crossed the original
300-second guard. No deadline, issuer input, model law or production policy
was relaxed. Exact emergency artifacts and clocks are retained privately.
The new grading-only authorization relies on an independently observed
matching running grading step. Complete schema-v2 readback now verifies
the recovered summary before writing a cold-verified acknowledgment.
The original late records are kept with their actual eligibility.

Actual native registry `ea5ee2a9e58a244819f48c91ac8f60ae030d982c` contains
86 independently recovered acknowledged grades across older shards, a
separate readback scope from the earlier historical public checkpoint.
The original December 2 archive repair is confirmed byte-for-byte. The
live Pages deployment `49084380045` verified 272 retained (264 eligible)
forecast records, 132 player-games in four games and zero rolling grades.
Canonical publication acknowledgment of that index remains pending.
The missing December 11 s1 snapshot remains unresolved. Scheduled run #184
was still the latest observed. The private December 12 task was still
enabled without an observed run, reservation or final grade. No source
request charged to it and no schedule or production mutation was made.

The staged H1 edition independently reproduced 7,783 earlier validated
appearances across 352 current-season games, plus the original 26,645 in
H0. The private aggregate joins all 14 categories and minutes, with MAE,
RMSE, CRPS, bias, zero support, intervals and paired uncertainty, from the
unchanged 6,668-appearance reconstruction. G0/G2 chronological replays
covered a 4,049-game four-season inventory (3,942 overlap with the player
study). G1 used the retained current-season team boxes, 340 eligible
point forecasts, with the older seasons' team boxes unresolved. Actual
historical market comparisons qualified on zero new rows. Source reviews
listed in the readiness document keep opening, morning and near-tipoff
populations independent.

Verification ran `python3 -m unittest discover -s tests -v` (1,293 passed
in the full integration run), followed by optimized targeted authority,
archive, held capture, summary and research checks on the final changes.
`python3 -m multisport_lab.demo`, 172 frontend tests and desktop/mobile
Chromium smoke checks passed. The live asset audit read back 19 static
files, 23 content-addressed data files and 415 published original-record
hashes. `python3 -B -O -m scripts.prepare_nba_h1_history … --verify-existing`
independently recovered the same local edition SHA-256 from the exact native
archive source pack. These are historical/operational-readback and software
results. A qualifying repaired hosted grading and publication cycle still
requires the guarded candidate release and actual execution.

Next: verify the four remaining native planning/capture/issuance windows
and the December 14 UTC plan without disrupting the original writer.
Review this candidate's exact source and final CI before requesting a
cutover-safe landing. Separately bind the H1 study's admitted repeat source
scope, independent witness and byte ceilings before naming its earliest
untouched date. No H1 activation, public data redistribution, new fitting
or new market-source collection was authorized or performed.

## December 12 at 18:55 UTC — scheduled native restart and cold recovery

The approved PR #65 merge served by Pages remains
`538a9604a335f022ce8fdf336f68136b6a7f7396`. Native scheduled run
`49012014386` started at 18:46:23 UTC on that commit. The preparation job
completed successfully at 18:49:20 UTC. No manual dispatch or second writer
was needed. An isolated reader verified the exact 3,646 compressed bytes of
the missing December 2 archive object on the newly created numbered release
`nml-nba-records-v1-202612-p01`, GitHub asset `871343260`. Its published digest
is `f87673f3283c828060e56410fcfdcb3ca6075969c0a30c5cd2f2a1bc8c669a45`.
The December 2 predecessor remains independently recoverable on the base
release. The independently fetched forward registry checkpoint
`6138b177db858435711415a2ee222d16867a8c72` acknowledges the numbered object
and the December 13 UTC prospective plan. No archival day or statistical
record was regenerated with different bytes.

The new plan covers 11 UTC-date games and 33 shards across two Central dates.
Four December 12 Central games have 12 held shards in this run. Three later
December 12 Central games and four December 13 Central games are planned
without holds in this run. Milwaukee at Memphis is on the eight-game private
slate and outside this UTC-date native plan. On the acknowledged registry
checkpoint, genuine issued shards for the new plan were zero. First native
capture opens at 21:30 UTC and first issuance is 22:30–22:45 UTC. The existing
private player task has its first wake-up at 20:31 UTC. Keep the active run
and its producer binding in place. Do not land a producer change or launch
a second writer while these opportunities are protected.

Replayed with `gh run view 49012014386`, the authenticated release asset
inventory, `git ls-remote origin refs/heads/records/sdv-production-index`
and the owner-private optimized `verify_native_restore.py`. The latter
checks exact compressed and canonical bytes, older reference readback, the
new registry pointer in an isolated checkout, and the original typed plan.
Run `49012014386` is still in progress at this checkpoint. It proves
recovery and planning. Issuance, next restart without a duplicate, native
catch-up grades, new-game final grading and a new served publication remain
pending. The earlier 404 and the original 834-grade public count stand as
dated evidence. If a separate manual-current route is later needed, it still
requires exact-head guarded review. It is no longer needed for this restart.

Local integration on `54a7cd9aa08841b099e451d2fc346d654b2cdd51` passed
`python3 -m unittest discover -s tests -v` (1,287 tests),
`python3 -m multisport_lab.demo`, 172 Node checks, ten focused optimized
regressions, `sha256sum -c MANIFEST.sha256` and `git diff --check`.
Hosted check `49011190484` was still in progress when the recovery was
independently observed. PR #68 remains draft. No merge or activation
authority follows from restoring an archive.

## December 12 — P0 support, market integrity and current recovery review

The original December 12 team packet recovered all eight games with 24 point
projections and 16 winner controls. The existing date-bounded private player
task remains enabled with its first wake-up at 20:31 UTC, after the 20:30 UTC
gate. No replacement automation was installed. At 18:30 UTC the active native
workflow showed no scheduled execution on the PR #65 merge. The production
registry and exact local 3,646-byte object remain unchanged. No numbered
remote release acknowledgment, native catch-up grades or new private inputs
were manufactured.

This forward draft continues PR #68 after its initial exact-head green check.
It adds an explicit owner-bound current native recovery mode on the existing
workflow lock, without the expired cycle ID, a bounded partitioned archive
catalog, a closure and capacity budget check, and a read-only cold 39-shard
CI diagnostic. The earlier original forecast denominators and all protected
first-cycle files are unchanged. The hosted transport and source gates and a
separate guarded approval remain required.

Independently cross-checked all 89 previously missing player-games against
13 official final-box reports and a dated official injury report. This
identifies 87 inactive in a separate private corroboration lane, leaving two
unknown. The original 254 common appearances, 42 explicit DNP, 89 pending
and 1,155 model bundle identities retain their original licensed-source grade
status. Keep confirmed inactivity separate from numerical zero.

P0's 26 zero-support points cases include 21 interior gaps, two below the
personal minimum and three above it. All 26 appeared in the exact earlier
league panel. The always-No DD/TD absolute probability errors independently
reproduce 19/254 and 1/254, with infinite log loss on positives. The fixed
95/5 same-history joint support candidate is inactive and has zero real
scores. The exact frozen P0 audit verified all 385 December 10 original
marginals, expected minutes and joint fingerprints. R0/K0's median direct
personal share is 0.68894%; the earlier reconstruction has 313 appeared
player-games across 233 players and 19 games. December 12 weights for its
240 frozen candidates are diagnostics until actual witnessed originals.
See [frozen P0 method](docs/NBA_P0_FROZEN_METHOD_AUDIT.md) and the separately
versioned [history/weight comparison](docs/NBA_HISTORY_FRESHNESS_COMPARISON_001.md). An initial morning-threshold registration keeps the original
60-minute actual-line protocol unchanged.

The new dated [review](docs/NBA_DEC12_VALIDATION_CHECKPOINT.md),
[capacity report](docs/NBA_ARCHIVE_CAPACITY_001.md) and
[confirmation gate](docs/NBA_PROSPECTIVE_ACTIVATION_GATE_001.md) distinguish
offline evidence, owner-private corroboration, native operation, and verified
publication. The site still serves the approved merge and independently
recoverable 834-grade dated summary. No new market admission, price benchmark,
production activation, wagering or private record publication occurred.

## December 12 — guarded release, native archive incident, and pilot grading

PR #65 landed at `538a9604a335f022ce8fdf336f68136b6a7f7396` at 17:25:15 UTC,
as a two-parent merge of approved head
`f307f5ffdcbe22549b03a89c2994a1639c128693`. The guarded plan
`49003458870` and landing `49003588749` succeeded. The approved candidate
tree, 23 protected producer files and all 19 protected records match their
pre-merge identities. The merge dispatched Pages `49003636813`.
GitHub automatically marked the unchanged draft PR #63 merged through its
ancestry after PR #65 landed. No separate PR #63 landing was executed.
Pages run 49003636813 completed its deploy at 17:45:05 UTC,
GitHub Pages deployment 8499382951 succeeded, and independent TLS readback
matched 26 served files and 16 exact Git code assets. The manifest SHA-256 is
`048dfbb32b3589394ebb5e10cc9eef4be2307333e06872302646817ece3da7ae`.
Chromium verified Game Predictions, Props History, Builder and Performance
at 1440, 390 and 320 pixels. December 12 shows eight schedule entries and
December 10 shows 13. The dated native checkpoint still has 834 grades.
The site contains zero rolling native forecast bundles and no private
December 10 or December 12 pilot records. Builder remains NO_ACTION.

Scheduled native runs `48760463409` and `48924793716` failed before generating
forecasts. The first has a canonical GitHub incident at issue #66 and the
second retains its exact authenticated preparation artifact. Each reports
HTTP 404 on the same 3,646-byte content key in the December base release.
The active December 2 registry day contains 24 shards; independently encoding
its exact 29,788 canonical bytes yields
`f87673f3283c828060e56410fcfdcb3ca6075969c0a30c5cd2f2a1bc8c669a45`.
The archived predecessor is a different object and was retained. The
authenticated December release inventory contained 1,000 objects and no
matching key, so no successful upload acknowledgement was demonstrated.
The new rollover behavior passes an exact-byte missing-object regression.
Only the existing coordinator may attempt the next native acknowledgment.
At the deployment check the native registry remained
`c7bdd39d76e1ccf3a42342f6dd3984222d5a8ac1`. GitHub did not yet show a
scheduled run on the merged source. For December 12, the Memphis matchup's
earlier UTC-date native planning window had already closed. The other seven
games require a plan before 21:30 UTC, with the first eligible capture also
beginning then and T90 issuance beginning at 22:30 UTC. Continue verifying
the exact numbered release object and registry pointer via the existing
scheduler. Do not relaunch the expired October cycle.

December 10's separate owner-private, independently witnessed slate has 13
authenticated finals with 65 team-method grade decisions. The registered
six-request final capture took place on December 12 at 17:14 UTC, within its
original window. R0, K0 and P0 each have 385 original player-game bundles,
254 common appearances with numerical grades, 42 DNP and 89 unresolved.
There were 73 pregame no-history exclusions. A fresh strict restart created
zero duplicate grades. P0 points MAE was 4.989 versus K0 6.160 and R0 6.667.
Its points distribution assigned zero mass to 26 outcomes. This is one
descriptive slate. No restricted original or private grades entered Git or
Pages. Native catch-up is separate: 834 durable admitted grades, 388 pending;
924 active and 298 pending in the verified local private replay. The next
remote native grading and source acknowledgement remain open.

On December 12, the official Central slate contained eight games. One fixed
registered source capture produced 24 genuine independently witnessed team
point forecasts and 16 winner controls at 17:19 UTC, in the owner-private
research lane. The player sample has 240 of 281 roster entries with usable
history. It uses unchanged R0/K0/P0 and individual T90 windows. The separate
date-bounded private research task is enabled on the existing Cloud workspace,
with a first wake-up at 20:31 UTC and last at 02:01 UTC December 13. Player
eligibility requires actual timely packet generation and independent pre-tip
readback for each event.

The separate branch `implementation/nba-dec12-exact-recovery` adds exact
missing-object and statistical-only threshold regressions, a lossless
offline checkpoint packing implementation and tests, the measured
[NBA archive capacity record](docs/NBA_ARCHIVE_CAPACITY_001.md), and the
[inactive paired confirmation proposal](docs/NBA_PAIRED_CONFIRMATION_001.md).
The 134 retained snapshot/pack pairs passed optimized-Python roundtrip and
corruption checks with their original hashes unchanged. The two earlier
failed runs and this offline sample leave hosted throughput and season
capacity unverified. No new rights-cleared actual-line match qualified. Keep
unknown directions, missing odds and NO_ACTION visible. No new model fit,
source admission or pricing claim follows from this checkpoint. The broad
regression run passed 1,274 existing and missing-object/threshold cases, the
demo and 172 frontend tests. The separate optimized run additionally checks
four exact-wire retention and rollback cases. The repository tests exercise
the new paths without contacting sports sources.

## December 10 evening — native slate incident and independent pilot

The original review branch and exact approved PR #63 head
`2eff0fbf82e30dbe5d4688f5006e75c179147cd4` remain separate. The next
implementation branch is `implementation/nba-full-slate-recovery-20261210`.
Its public-safe incident evidence, clock rules, actual archive and source
observations are in [NBA_DEC10_OPERATIONS_CHECKPOINT.md](docs/NBA_DEC10_OPERATIONS_CHECKPOINT.md).

Native run **48634841548** failed with zero issuance. All 15 exact artifacts
and 11 remote record shards were recovered. The monthly GitHub release reached
its **1,000-asset** limit. The candidate adds bounded rollover and explicit
unacknowledged-upload and held-input diagnostics, with unchanged archive,
source and worker limits. Separate evidence confirms all 13 games with a
bounded private NBA.com cross-check. The one-time research pilot independently
witnessed three team-score methods across the complete slate. Player outputs
use unchanged laws, full 14-category coherence, confirmed roster identities
and real pregame issue/readback clocks. Exact packet and private outcome
readback are distinct from website publication and production grading.
The next release decision is an exact-head guarded merge with protected
original clocks; the follow-up candidate requires its own approval.

The original follow-up draft [PR #65](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/65)
tested 1,262 Python cases, 172 frontend cases, the demo and three Chromium
widths at `212ace66175f58aa955f2cbb108a3c0cadcb39e4`. This follow-up revision
adds the exact final-source and original-plan join in `nba_game_publication.py`,
its focused replay tests, and publisher attribution in `web/game-research.mjs`.
Nine focused Python cases pass with `-O`. The final join uses one bounded
inventory read and at most three retained final packs, with sealed schedule,
source and original event checks and isolation of corrupt or incomplete scores.
Exact retained archive replay verifies one older Washington at Miami final,
outside the rolling export window. This is separate from the new pilot's
pending finals, native catch-up acknowledgment and Pages deployment.

The current 3,042 archive objects and 68,163 reserved slots leave 3,250
after adding a single 39-shard slate, before other obligations. A revised
early-closure or full-slate operating policy still needs separate review.

At the December 11 UTC rollover, the exact native registry at Git commit
`c7bdd39d76e1ccf3a42342f6dd3984222d5a8ac1` exposed a second release blocker.
Its December 4 day is outside the seven-day rolling site window and still
lacks a durable archived-day pointer. Current main and the approved PR #63
both stop Pages state preparation on that condition, before prior artifact
restore. The approved head remains unchanged and draft. The follow-up adds
strict current-window projection and a visible deferred archival date. The
complete verified registry, original records and dated recovery checkpoint
remain intact. The actual registry and exact retained input pack produced all
13 December 10 Central games and the dated 834-grade checkpoint in a local
preview, with zero rolling forecasts and zero new source requests. The game
view reports assigned workers, retained input, acknowledgments and elapsed
windows separately from a final score. No new release is deployed.

The next operating task is to clear all earlier producer bindings and use a
fresh exact-head approval for the reviewed combined candidate. Then verify
the existing single writer can roll to a numbered release, append the native
catch-up grades, and complete a scheduled pregame through public grading cycle.

## December 10 — recovery, real-threshold validation and competitiveness readiness

**Implementation source `da149239dadeaddc536eb63794f0e4a7b61e0e54`**, tree
`ed9858f2c0e3437ec4fe36879073156e0e863b7d`, branch
`implementation/nba-recovery-actual-lines-20261210`. Its sole parent is the
preserved post-PR28 checkpoint `dd6da4a29e2321ad353f07a2799bcef59344151b`, based
on actual current main `6609cea5bb55b2f85a0b4c2df2bf504ca7440c94`. All 35 changed
source/data/doc files were independently read back from GitHub byte-for-byte;
local adoption was an ordinary fast-forward with the same tree. This subsequent
metadata checkpoint updates only this handoff, project context and manifest.
The final review head and exact GitHub checks are recorded on its PR rather
than rerunning experiments or changing the head to transcribe CI results.

The attached owner ZIP matched **f0090668c817996759610f763b246fdf2598dd3f1d7260f4879d4376143e2207**;
CRC checks passed and both members were read in full. The JSON observations
were independently checked. The competitiveness addendum is additive, with
zero new fitting. The current repository was cloned into the otherwise empty
executor; no prior working tree, remote history or older ZIP was overwritten.
Full findings, score tables, source limits and exact evidence distinctions are
in [NBA_RECOVERY_ACTUAL_LINES_20261210.md](docs/NBA_RECOVERY_ACTUAL_LINES_20261210.md).

**Operational evidence and repairs:** two API pages reproduce 141 scheduled
runs 39–179 on current main: six successes, 122 failures and 13 cancellations.
Run #66's preparation was NO_DUE_PHASE, not proof of a complete forecasting
cycle. Actual #178 retained two queued/null same-run responses; #177/#179 grade
preparation and finish were cancelled near their fifteen-minute limits. Logs
do not establish a unique internal cause for every failure. Retained 142-record
profiling found per-CSV-row policy reconstruction and repeated receipt-pack
validation: exact cached replay improved **97.550 → 27.963 seconds**, unchanged
snapshot and zero source GETs/generation. This is recovery software timing,
not hosted issuance timing or prediction improvement.

The candidate preserves strict in-progress authority/two GETs/640-KiB evidence,
with eight-second queued backoff and an actual sixty-second clock budget.
CSV policy bounds are read once; an eight-MiB cache retains complete validated
packs. Four-head fair catalog batches checkpoint each attempt with a durable
advisory cursor and bounded safe error context. Deferred work cannot become
grading success. Only applicable CAPTURED final packs can authenticate outcomes;
unrelated failure evidence no longer poisons valid grades/publication. Original
limits, source clocks, fixed cohorts, laws and admission gates remain intact.

**Actual records:** registry `94c9bb3eeeddf2521afb1562c1dd78804bfdafb5` and
all **62** retained shard heads passed original-byte, typed and registered-source
recovery, including archived attempts and twelve newer uncataloged December 2
heads. Preserved **1,321 originals = 1,222 admitted + 99 ineligible**. Existing
durable evidence has **417 outcomes / 834 grades = 696 SCORED + 138 DNP**, with
**388 pending**; 409 admitted players/21 events. Numerical paired results use
348 appearances/20 games. K0 points MAE is **6.182** versus R0 **6.830**;
blocks are adverse for K0. These are descriptive genuine-pregame numerical
results, not a live prop-line hit percentage or promotion. DD has eighteen
positives; TD only one. Original history remains 26,645 rows through
**April 14, 2026, 00:30 UTC**, with reconstructed-completion limitations.

Private cloned-ledger catch-up appended **46 outcome revisions / 92 grade
revisions / three correction links**: 45 newly resolved player-games plus one
publisher revision. All 59 eligible cohorts passed fresh local readback and
idempotent second invocation; original forecasts are byte-identical. Combined
private active results are 764 SCORED/160 DNP, with 298 still pending. These
new records are **LOCAL_UNACKNOWLEDGED, NOT PUBLIC OR NATIVE REMOTE WRITES**.
The native writer must use its canonical append path; private correction reason
text must not be silently rewritten/imported as native completion. The source
revision is not called an independently confirmed NBA official correction.
An additional primary-report lead returned 404; source absence is not inferred.

**Real lines:** six retained mirror editions, six exact-head witnesses and
eight NBA PDFs independently reproduce **eight games / 249 distinct lines:
111 above / 130 below / eight equal**. This is exposed data-quality evidence,
with full-game meaning explicitly assumed, not picks or forecasting accuracy.
The real Dec1/Dec2 intersection has **135 terms / 58 players / 112 admitted
model originals**, but zero strict comparisons: period/OT and authentic clocks
remain unresolved, and claimed ages are 10.37–11.87 hours against the frozen
sixty-minute limit. Unknown sides/prices do not universally block statistical
threshold tests; executable selection and settlement remain independent gates.
Mixed 15-/16-field CSV schemas are mapped only with retained exact writers;
posterior/model fields are excluded. FD tracking/preselection and rights gaps
remain explicit. Actual first-six performance, qualified tickets and financial
settlements remain unavailable/zero. No favorable or internally generated lines
were substituted.

**Addendum:** verified master history has 414 revisions/363 UTC commit dates,
not 414 NBA boards. Current filtering omits combinations/special variants and
can include live rows. All ten additional observed opportunity categories are
preserved without new production distributions. The retained current-season
CSV union covers 8,205 player-games/311 events; the largest file has 6,887
appeared rows with all ten counts. The 7,470,542-byte PBP file has 169,215 rows;
one fixed event has 473 plays/65 substitutions but **zero verified rotation
reconciliations**. Initial lineups, simultaneous ordering and minute precision
remain unresolved; postgame spread fields have no known-at proof. Inactive
minutes/role/XGBoost and competitiveness designs introduce zero fits and no
blowout haircut. Fresh causal history/minutes baselines take priority.

**Website candidate and checks:** a separately typed **80,707-byte** native-only
dated checkpoint exposes all fourteen category/model/date results outside the
rolling seven-day detail view. It excludes every new private/unacknowledged
grade. Python/JS hash, seal, type, season/stage and metric checks passed. Optional
checkpoint failures preserve valid rolling forecasts. Exact local final checks:
`python3 -m unittest discover -s tests -v` **1,210 passed / 924.528 s**;
`python3 -m multisport_lab.demo` **OFFLINE_EXAMPLES_ONLY**; configured frontend
suite **165 passed / 12.678 s**. Actual checkpoint preview passed Chromium at
1440/390/320 pixels, artifact smoke **nine data files / four assets**, readable
metrics/filters and NO_ACTION. The preview has the explicit zero uncommitted
build sentinel and no prepared rolling registry; its zero rolling count is not
backend absence. Independent review closed eleven concrete candidate findings
and rechecked all **23 protected files / 19 original records** unchanged.

**Publication and next action:** main/public build remains `6609cea`, with last
observed export **December 3, 22:49:54.752389 UTC**. No merge/deployment or genuine
forecast issuance is claimed for this candidate. The existing coordinator was
independently active at **December 10, 18:07:21 UTC**; an installed cron is not
proof of the next launch. This executor lacks a supported owner dispatch tool
and usable browser controls; its GitHub CLI token is invalid. One owner catch-up
through the existing **Run workflow → main → operate** was requested; no launch
is inferred from that request. No new account/key/service is needed.

The retained December 11 plan pins main `6609cea` and its 36 executing files.
**Do not land revised producer bytes while a still-eligible old-source plan
would be invalidated.** Earliest capture is today **21:30–22:30 UTC /
3:30–4:30 p.m. CST**, new capture stops 22:15; first issuance/readback is
**22:30–22:45 UTC / 4:30–4:45 p.m. CST**. Last retained issuance closes
**December 11, 02:15 UTC / December 10, 8:15 p.m. CST**. Recheck later plans and
actual running jobs before release; do not silently rebind or shift clocks.
Finish the candidate's exact-head PR checks/guarded review, preserve the old
cycle, then obtain the applicable release decision when the cutover is safe.
After installing a reviewed repair, verify a real native scheduled run,
catalog/grading catch-up, actual public hashes/results and a subsequent cycle.

External source/doc requests were **53** (40 initial + twelve separate addendum
+ one unsuitable primary report), with zero source retries; own-archive
recovery used 3,520 separately counted GETs. A transient automatic-review
infrastructure failure stopped one command before execution; safe review and
same-transport resubmission subsequently passed, without bypass. Permitted
originals, private cases and checksums stay in the owner-private handoff, never
public Git/Pages. NFL/MLB, OPS002/PROS004/S0, frozen experiments and expired pilots
remain untouched. No qualified ticket, financial settlement or profitable-pick
claim follows from this work.

## October 28 — PR #28 merged and actual public production channel recovered

**Released main `6609cea5bb55b2f85a0b4c2df2bf504ca7440c94`**, merge parents
`ceacbef7e4b8ac3b6da19eaa946b83af74887aee` and the exact owner-approved PR #28
head `d787674c5f74b3c1b623b6a7df3ea0147644eda7`. Its tree
`9200ed96ee83564db66e8cdb63e43b3de044ddd4` equals the approved tree. The
prescribed guarded landing run **40752591650**, job **123042949543**, rechecked
the current head, all checks, reviews and canonical policy digest
`70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df`.
GitHub reports the actual merge at **19:15:19 UTC**. No protection override,
force push, source modification to record approval or substitute merge API
was used. All **23 protected first-cycle files and 19 original records** remain
unchanged; the records subtree is still
`c1d8bef3c6eddc098e5c668a7a6ac01d7c84ba37`.

**Actual deployment:** the guarded helper requested the existing Pages workflow
after merging; this request was not treated as deployment. Pages run
[40752646392](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/40752646392)
actually built main `6609cea`, then deploy job **123055984358** succeeded at
**19:40:01 UTC**. Main CI passed **1,114 Python tests / 1,066.623 seconds**, the
**OFFLINE_EXAMPLES_ONLY** demo and **152 frontend tests / zero failures**.
Artifact validation passed **29 data files / four relative assets**, all 13
requested categories plus PA and research-only NO_ACTION. These are software
and publication checks, not new model evaluation. The build independently
prepared registry `6de0a33c5a16f8eed9ffd87b05f34e06b642c18b` and 23 shards;
the prior-artifact check examined zero artifacts and restored none.

**Served data:** an actual TLS-verified GET at **19:40:58.813014 UTC** returned
the public manifest with build `6609cea`, snapshot
`de2a6abd9beb1e32bf397c86c231eb2822b9da1fd03f3eac78ef112101a9b2db`,
and manifest SHA-256
`b1d0025a3b27a760ea6f741b5da77c7877ef46e70162251859859904c1acaca8`.
Its **19:33:37.290072 UTC** export clock is separate from deployment and from
the original input/issuance clocks. The production channel now has a non-null
descriptor, no update error and `retained: false`; its content hash is
`649852445f4746393c345e2d25a916bed05c548ee8dcef37dfae8f145c3cc343`.
Independent Python and frontend typed validation of the served collection
passed. The restored channel contains **530 original forecasts, 492 admitted
genuine forecasts for 246 players/eight games, 38 ineligible originals retained
as evidence, all 14 categories, zero upcoming forecasts, zero production
outcomes/grades and 492 pending outcomes**. Six historical bundles/six grades
remain separate and unchanged. The earlier native acknowledgments of **97
outcomes/194 grade envelopes** remain valid separate evidence, including DNP;
the stale public registry does not yet expose those later grades. They are not
newly graded or newly public in this deployment. No offer, qualified ticket
or financial settlement was created.

**Accuracy disclosure:** only read and independently checked the original
frozen DEV005 R0/K0 receipt; no experiment was rerun or retuned. The exact
unchanged laws have historical development results on **350 appearances /
16 games / January 19–March 15, 2026**. K0 predictive-mean absolute errors
include **4.82 points, 1.87 rebounds and 1.37 assists**; the extraction records
all categories. These are reconstructed, exposed development results,
conditional on appearance, not a verified current prop-line hit percentage.
DD/TD had only 22/five positives. Earlier finite-support failures and workload
limitations remain. Counts of retained grade envelopes alone cannot establish
category accuracy or betting qualification. S0 and all frozen receipts remain
untouched.

**Post-release checkpoint scope:** branch `docs/pr28-deployment`, based on
the actual merge above, records only this handoff, four selected evidence
JSON files and their manifest entries. The approved feature branch remains
clean at `d787674`. The final checkpoint commit is identified by Git history
and the release discussion; it is not merged or deployed merely by retaining
this record. Current browser/rendering and native-operation observations,
including their actual later clocks and limitations, follow below.

**Operating status observed at 19:53:15 UTC:** main independently resolves to
`6609cea`; the records registry still resolves to `6de0a33`. The existing NBA
coordinator, workflow **392458906**, is **active**, with cron
`2,17,32,47 * * * *`. Its latest actual run is still **40735535405**, an
old-main scheduled run at **17:25:11 UTC** that failed before work/grading.
No post-merge scheduled or manually dispatched operations run was observed.
Installed scheduling is not a verified future launch or a successful cycle.
Absent runs cannot establish a failure cause from nonexistent logs. Current
planning for the **October 29 UTC** game date closes strictly before
**October 28 21:30 UTC / 4:30 p.m. America/Chicago CDT**. Actual game/cohort
capture and issuance windows require a successfully admitted fresh plan;
none was inferred or invented. The old jobs must not be rerun.

The connected GitHub App can read records and preserve commits, but this
environment has no supported workflow-dispatch tool; its GitHub CLI is not
authenticated. One precise owner catch-up action was requested: the existing
NBA coordinator's **Run workflow → main → mode `operate`**, leaving the
cycle ID unchanged. No launch is claimed without an actual run. This is a
one-time catch-up; the permanent operating path remains the installed
coordinator, with a subsequent actual scheduled success still required.

**Next concrete action:** recover and inspect the next real operations run
under `6609cea`, preserve its actual source/phase/readback evidence and
publish the resulting admitted fresh forecasts and later verified outcomes.
Do not delay or backfill a missed window. Recover the already acknowledged
grade records into the public registry without treating DNP as zero. A real
public pregame-to-final statistical cycle and a subsequent successful
scheduled execution remain unverified acceptance requirements. This release
does not activate OPS002, PROS004, S0 or either expired pilot, and makes no
forecasting, ticket, profit or settlement qualification claim.

**Independent rendering/verification limits:** actual public TLS/hash readback
passed **47 own-site GETs / 21,971,135 bytes**, with strict Python and frontend
typed validators passing. This made zero provider requests and generated no
forecast. Commands used `python3 -O /tmp/nml-oct28-public/verify.py`, its strict
`typed.mjs` frontend checker, the explicitly local `replay.py` and a narrowly
corrected `final_targeted.py`; exact helper fingerprints and actual clocks are
retained in the selected public-verification JSON. Optimized verifier negative
checks rejected a wrong build and altered checksum; the helpers contain zero
removable assertion statements.

Direct Chromium HTTPS verification was blocked by this environment's proxy CA
trust gap. Automatic approval review rejected a persistent shared Chromium NSS
CA import because it would broaden future TLS trust beyond this verification.
That action stopped: no shared trust change, TLS bypass or alternate-transport
circumvention occurred. A separate **LOCAL_BROWSER_REPLAY_OF_VERIFIED_SERVED_BYTES**
used the already TLS/hash-verified site bytes. It captured **16 desktop/mobile
views**, including direct History refresh, and completed **135 scope/direction/
2–6-leg NO_ACTION assertions**, but its final response flush exceeded the
original ten-minute budget. Its overall status is **PARTIAL_TIME_BUDGET**,
not a complete browser pass. A focused local 390-pixel check then **passed**,
explicitly selecting an admitted **K0 Yves Missi** forecast (New Orleans at
Denver, October 25 01:00 UTC; original issue October 24 23:30:39.547763 UTC),
all 14 categories, participation semantics, exact issue/recovery clocks,
source ages, historical cutoff and accessible IDs. A first targeted attempt
incorrectly selected a correctly labeled ineligible original; its failed
verifier observation is retained separately. Root visually inspected desktop
and mobile screenshots. These rendering checks are not direct public HTTPS
browser verification. Temporary screenshots/full replay bytes are not claimed
as a durable archive; selected structured findings are retained on the
checkpoint branch.

## October 28 — bounded current-run recovery added to PR #28

**Implementation source `769ad585520b4e1a51acafe2cb724db59e7f3ac2`**, tree
`94092f58a59ba081f865235a70d217b68a725ad6`, sole parent the preserved PR #28
head `abe185e82f505f4db7910763127b1f12ca21d199`. Branch remains
`implementation/sdv-grading-recovery-20261027`. This metadata checkpoint
records the exact tested source; the final review head and configured CI are
recorded on PR #28. Its earlier landing request is superseded when the head
advances; no approval is inferred from a general instruction to continue.
Main remains `ceacbef7e4b8ac3b6da19eaa946b83af74887aee`. Current branch,
working tree and remote were checked and normally fetched; legitimate prior
work, the October 27 repair and post-PR24 checkpoint remain in ancestry.

**Actual operational findings:** native run **40606294434**, prepare job
**122546511049**, failed at **00:03:52.691932 UTC**. Its retained original
API response actually says `queued`/null while that job was running, with
the correct run, attempt, main revision and workflow. The response is 14,162
bytes, SHA-256 `7a8223566a87ac7876886cb5902f7edef461952e87b302d5b14fe8fb11ad7a93`,
captured at **00:03:52.610978 UTC**. One metadata read could not resolve that
stale view. Previous run **40580788661 / 122459282351** failed on the generic
archive error at **October 27 20:46:20.700019 UTC**; its precise HTTP cause
remains unknown. Both runs issued **zero** forecasts and skipped downstream
work/grading/finish. Neither was dispatched, rerun or relabeled by this package.
See `evidence/operational/sdv-current-run-recovery-20261028.json` for safe
selected original metadata, exact fingerprints, clocks and job references.

**Repair:** only a fully identity-validated queued/null response may trigger
one same-run recheck after one second. The public/stored authorization contract
still demands actual `in_progress`/null metadata. Terminal or conflicting
responses reject; no capability is granted early. Actual first/second response
bytes and capture clocks are retained separately. Interruption during the pause
counts one read; an interrupted second request counts two and preserves the
first body. Required evidence must fit before another GET, inside the unchanged
**640-KiB** observation budget and **1,310,720-byte** disk reserve. A synthetic
maximum second response of **393,216 bytes**, following a 410-byte first body,
produced **525,647 encoded observation bytes**, below the 655,360-byte limit.
This is a software measurement, not a hosted operating latency result. One
recheck does not guarantee GitHub status convergence. All real phase clocks,
source bindings, freshness, ledger limits and current-run capabilities remain
required. No scheduler, source-collection policy or model law changed.

**Files:** source changes are `multisport_lab/sdv_production_runner.py`,
`tests/test_sdv_production_runner.py`, `docs/SDV_PRODUCTION_OPERATIONS.md`,
the new October 28 evidence JSON and `MANIFEST.sha256`. This subsequent
checkpoint changes only this handoff and the manifest. The manifest covers
574 files. Independent review verified all **23 protected source files and
19 original records** by recorded byte lengths and SHA-256; all remain identical.

**Commands/results:** `python3 -m unittest discover -s tests -v` passed
**1,114 tests / 777.171 seconds**, observed complete at **03:04:55 UTC**.
`python3 -m multisport_lab.demo` remained **OFFLINE_EXAMPLES_ONLY**.
Focused runner tests passed **33 normally / 0.827 seconds** and **33 under
`python3 -O` / 0.840 seconds**. Independent optimized verification passed
**33 / 0.932 seconds**, with no authority/budget defect found. `git diff --check`
and the complete manifest check passed. Unchanged website code retains the
October 27 152 frontend passes, artifact smoke and nine Chromium views; no
extra source replay or full-history/model comparison was run. New exact-head
GitHub CI, watcher and canonical landing results are recorded on PR #28 rather
than changing the head merely to copy CI results into documentation.

**Public and research state:** the real public manifest observed at
**02:47:21.549094 UTC** still serves main `ceacbef`, with publication clock
**October 25 21:02:56.437979 UTC**, production channel null and its explicit
update error. No new deployment is claimed. Six historical bundles/six grades
remain separate. The earlier actual recovery of 492 admitted forecasts and
the separate native 97 outcomes/194 acknowledged grade records remain valid
dated evidence below; they are not new issuance or newly public grades today.
No provider request, new genuine forecast, outcome, grade, published offer,
qualified ticket or financial settlement was added in this package. R0/K0,
all 13 requested categories plus PA, the complete fixed history, conditioning,
frozen studies, missed pilots, inactive OPS002/PROS004/S0, NO_ACTION and the
separate NFL/MLB projects remain unchanged.

**Next action:** finish revised-head GitHub checks and guarded readiness, obtain
one explicit exact-head PR #28 merge/deploy decision, then verify actual Pages
deployment, served hashes and native catalog/grading catch-up. New forecasts
must come from a still-valid future plan and fresh inputs, with original
issuance/readback clocks. A real scheduled public forecast-to-final cycle and
subsequent scheduled success remain required; local tests and old recovered
records do not establish them. No new owner sign-in, provider key or service
setup is required for this licensed-source release preparation.

## October 27 — actual archive failure repaired; retained publication recovered locally

**Implementation source `1157e208d1e05256e2e3d080d332e25d15243acb`**, tree
`4ac6f0c859cb8f3c9c2c1c3ed08f2869428bfdb7`, branch
`implementation/sdv-grading-recovery-20261027`. Its sole parent is the retained
post-PR24 checkpoint `aa897f1a7f232d18561e72d3561259b94e9e4e08`, itself based
on deployed main `ceacbef7e4b8ac3b6da19eaa946b83af74887aee`. This subsequent
metadata checkpoint records that exact executing source. The final review head
and configured GitHub checks are recorded on its PR; **no merge, deployment or
new genuine issuance is claimed for this repair**. Local adoption was an ordinary
fast-forward after authenticated GitHub commit creation, with a clean source
working tree. Older worktrees, drafts, published branches and original records
were preserved; there was no reset, force push or old-ZIP replacement.

**What actually happened after October 24:** genuine forecasts were issued and
published. Full pagination of native run **40212901717** finds 35 jobs, including
15 grading workers. Thirteen reported successful independent readback of
**97 outcome records / 194 statistical grade records**. Two other workers
computed **27 outcomes / 54 grades** but failed their durable readback; those
54 are not acknowledged completion. Forty-five subject entries remained pending
and 12 original model records were excluded as untimely in those reports.
This is not a forecasting-accuracy aggregate. Exact worker IDs, commits, immutable
references and original/remote/proof clocks are in
`evidence/operational/sdv-native-grade-acknowledgments-20261027.json`.
Earlier dated observations of zero grades remain historical observations.

Later native preparation failed with a generic archive-response error, including
runs **40491291736 / 40538950423**. At **17:55:24 UTC** on October 27 the real
public manifest still served `ceacbef`, but its export clock was
**October 25 21:02:56.437979 UTC**, with `production_research: null` and
`IntegrityError: production_research update unavailable`. The currently missing
public channel is not evidence that prior forecasts or grades were deleted.
Six historical bundles/six historical grades remain a separate channel.

**Concrete defects and repair:**

- Archive failures formerly discarded HTTP status and exact immutable object
  context. Safe exceptions now retain status, redirect hop, attempt number and
  content-addressed reference, without signed URLs or arbitrary response bodies.
  Actual complete-record recovery reproduced **HTTP 503**, hop zero, for
  `object-3bebc6e055ff94ad9b888f21b58114c04da629db675a07ffaaafc8d0eff36f37.z`.
  Older hosted generic errors did not retain statuses, so their original causes
  remain unknown. One same-route retry for 429/500/502/503/504 uses the existing
  two-attempt GitHub bound and a one-second pause. Access denials, missing objects,
  unsafe redirects, timeouts and integrity failures remain fatal. Source-provider
  HTTP retries remain zero; no transport or authentication fallback was added.
- The complete catalog exhausted the existing 1,000-action guard when one reader
  replayed every ledger. The publisher now uses a fresh cold reader per exact
  immutable shard, including registered-source validation. No used counter is
  reset, and no ledger, probability atom or source row is dropped. Per-client
  1,000 actions and per-shard 512 records / 32 MiB remain unchanged. The explicit
  theoretical whole-publication ceiling is 1,024 shards × 1,000 actions;
  maximum-scale throughput is unverified, not certified by this smaller replay.
- Fresh Pages runners had no prior output to feed the existing strict fallback.
  A main-only, GET-only helper now checks bounded prior successful own-repository
  artifacts and restores a validated populated seed where one remains available.
  Expired/missing artifacts cannot restore the current channel; no successful
  actual remote artifact restore is claimed. It does not alter artifact retention
  or durable original storage. A missing prepared registry also cannot overwrite
  a verified populated prior snapshot with an empty success.
- Retained website records carry an explicit earlier-data warning and their old
  export clock. Changing the selected date no longer clears that warning. New
  site publication never refreshes capture, issuance or grading clocks.

Source files changed: `.github/workflows/pages.yml`, `PROJECT_CONTEXT.md`,
`docs/SDV_PRODUCTION_OPERATIONS.md`, `multisport_lab/publication.py`,
`multisport_lab/sdv_production_archive.py`,
`multisport_lab/sdv_production_publication.py`,
`scripts/restore_pages_artifact.py`, its test file,
`tests/test_sdv_production_archive.py`,
`tests/test_sdv_production_publication.py`, `web/app.mjs`,
`web/delivery-status.mjs`, `web/tests/delivery-status.test.mjs`, and
`MANIFEST.sha256`. This metadata checkpoint adds this handoff and the two compact
operational evidence files. No original runtime records or protected producer
files changed.

**Actual validation, with evidence lanes kept separate:**

- Final current-source local `python3 -m unittest discover -s tests -v`:
  **1,101 passed / 901.450 s**. Earlier local suites passed 1,098 and 1,100 tests
  before the later concrete retry/scope fixes; those superseded runs are not
  presented as final-source coverage or additional model experiments.
- `python3 -m multisport_lab.demo`: **OFFLINE_EXAMPLES_ONLY**.
- `node --test --test-isolation=none web/tests/*.test.mjs`:
  **152 passed / zero failures / 10,098.238776 ms**.
- Focused normal and actual optimized-Python suites: archive **32**, production
  publication **11**, artifact restore **8**, all passed. Independent review
  separately passed the optimized archive/publication suites and verified all
  **23 protected files / 19 original records** by exact SHA-256 and byte length.
- One bounded hosted read-only diagnostic **40556780135 / 122374834295** succeeded
  at **18:06:24 UTC**, recovering 24 own-archive objects through 48 measured HTTP
  requests, with zero provider GETs, generation or record writes. That success
  does not retroactively identify older failures.
- Independent real original-record replay of exact registry commit
  `6de0a33c5a16f8eed9ffd87b05f34e06b642c18b` passed at **18:33:33 UTC**:
  **23 ledgers**, **1,974 shard-reader HTTP requests**, maximum **92 per reader**,
  **22 export data files / 21,354,914 bytes**, with strict combined typed readback.
  Separate registry/Git traffic is not included in that HTTP count. Export and
  validation took about **478.65 s**, excluding initial registry preparation;
  this is not producer-generation or maximum-scale hosted timing.
  An initial local harness lacked Git objects for original-source verification;
  that setup failed and was corrected using an isolated detached `ceacbef`
  checkout. It was not evidence of corrupted source records.
- The replay recovered **530 original forecast records, 492 admitted forecasts
  for 246 players across eight games**, all 13 categories plus PA. Thirty-eight
  ineligible originals remain distinct. The exact stale registry predates the
  later grade checkpoints, so this replay contains **zero outcomes/grades and
  492 pending grades**. Do not combine it with the separately acknowledged native
  194 grades as if they were already cataloged or public.
- Real-data private replay/fallback preview passed Chromium **151.0.7922.34** on
  History, Performance and Builder at **1440 / 390 / 320 pixels**: **nine views**,
  zero page errors or horizontal overflow, readable original research and retained
  warning, NO_ACTION preserved. The preview used the explicit all-zero uncommitted
  Git sentinel; its tested executing bytes were subsequently committed unchanged
  as `1157e20`. It is not a public deployment or genuine new issuance. Screenshots
  and preview files are temporary local artifacts, not a permanent remote archive.
- `node web/tests/site-smoke.mjs /tmp/nml-oct27-delivery/website-preview`:
  **29 validated data files**, all-13 inventory and research-only NO_ACTION passed.

Compact immutable-reference, count, timing and software evidence is in
`evidence/operational/sdv-delivery-recovery-checkpoint-20261027.json`; it includes
no full CI logs, signed URLs, private key material or provider credentials.

**Remaining release/operating evidence:** the candidate is not deployed. Public
production forecasts/outcomes/grades are currently unavailable, while real
retained originals and acknowledged native grading exist as described above.
Published offers, qualified tickets and financial settlements remain zero.
No new source capture, genuine forecast, outcome/grade original, scientific
comparison, model retuning or scheduler was created in this package. R0/K0 laws,
the full 26,645-row fixed history, participation conditioning, source/cutoff/
issuance deadlines, all limits, missed pilots, inactive OPS002/PROS004/S0, frozen
DEV005 and independent NFL/MLB projects remain intact. Local CLI authentication
is unavailable; the existing connected GitHub App works, so no new owner sign-in,
service, signup or provider key is required for release preparation.

**Next concrete action:** complete the exact-head GitHub checks and guarded PR
Completion review/landing decision, then deploy only after approval. Verify the
actual live production assets; observe the next genuine native catalog refresh
recovering the newer grading branch heads, publish/verify their statistical grades
and keep pending/DNP/corrections separate. New forecasts require a future timely
plan and actual fresh inputs; no missed date or late peer may be backfilled.
Only then report descriptive results per original model and category. A reliable
forecast-to-final public cycle and a later scheduled success remain acceptance
evidence, not a conclusion supplied by tests or this recovery preview.

## October 24 — PR #24 merged, deployed and independently verified

Nick explicitly approved PR #24 at exact head
`cddc8be9798a4912c6893ff9dd9ee3702791a7f0`, by merge commit and deployment.
The existing guarded PR Completion workflow rechecked head, all checks,
reviews and the unchanged canonical policy digest, used the unchanged
`pr_land.py --confirm`, then verified exact-head merging.
Actual guarded run **40086031019 / job 120849047996** succeeded.
Main merge **`ceacbef7e4b8ac3b6da19eaa946b83af74887aee`** was created at
**10:28:26 UTC**, with parents `f067359` and approved `cddc8be`.
Its tree `6d4ba723cc3cb183db7136565d58fdcf7141784a` exactly equals the
approved tree. No administrator override, protection bypass, force push,
approved-head change or direct merge API substitution occurred.

**Implementation source:** `18ec769acf2f237eeba09aaa4e03b6a0caa04a44`.
PR branch was `implementation/sdv-publisher-identity-recovery`.
The existing local workspace was left untouched; verification and landing
used normal GitHub access and isolated GitHub-hosted execution.
This post-deployment checkpoint is retained on **`docs/pr24-deployment`**,
based on deployed main. Its documentation/evidence is not claimed as merged
or deployed; carry it into the next working branch and eventual coherent PR.
Older pending checkpoints below remain dated historical observations.

**Software and actual publication:** candidate CI **40084441084** passed
**1,088 Python tests / 786.761 s**, demo, **150 frontend passes / zero failures**,
artifact/smoke and upload. Actual main Pages run **40086049201** independently
passed **1,088 Python tests / 1,045.672 s**, demo `OFFLINE_EXAMPLES_ONLY`,
**150 frontend passes / zero failures / 11,195.90652 ms**, admitted daily/production
recovery and the bounded artifact/smoke (**eight validated data files**).
Build **120849103628** and deployment **120852573539** both succeeded;
the actual deploy completed **10:46:42 UTC**. Dispatch acceptance was not
used as deployment proof. These are software checks, not forecast accuracy.

Commands actually executed in their existing hosted workflows included:

- `python3 scripts/github_release.py`, invoking the unchanged watcher,
  canonical plan, explicitly confirmed landing helper and exact-head merge observer.
- `python3 -m unittest discover -s tests -v`.
- `python3 -m multisport_lab.demo`.
- `node --test --test-isolation=none web/tests/*.test.mjs`.
- `python3 -m multisport_lab.sdv_daily_publication` and
  `python3 -m multisport_lab.sdv_production_publication`.
- `python3 -m multisport_lab.publication --build-commit ceacbef7e4b8ac3b6da19eaa946b83af74887aee`.
- `node web/tests/site-smoke.mjs output`.
- The bounded `verify_public_site.py` against the real HTTPS site and exact
  detached deployed checkout, using pinned Playwright/Chromium.

**Actual public verification:** hosted **40086486296 / job 120850377586**
passed at **10:47:34.488580 UTC**, then independent readback
**40087386682 / job 120852989604** recovered its original proof at
**10:48:52.599699 UTC**. The browser received build `ceacbef`, schema **7**,
snapshot `67890d2e04e283ab000d42dca51b07d6516ab4e181af762ef62da5883d8f7db0`, with manifest export/publication clock
**2026-10-24T10:46:16.988933Z** and actual raw manifest SHA-256
`3254fe72cfe2e644af7f638757be48b0f8ee488d7084453d747ebb740bf8ead9`. Actual deployment completion is recorded separately
above. The verifier checked **23 actual served manifest/data/static byte hashes**,
**18 desktop/390-/320-pixel views**, six verified historical player names,
historical matchups/dates, accessible source IDs, separate publication/input/
issuance clocks, direct History navigation/refresh, all **14 categories**,
and **135** direction/scope/2–6-leg **NO_ACTION** cases. There were no
published-channel errors, browser runtime errors or horizontal overflow.
Full structured proof and exact asset hashes are in
`evidence/deployment/pr24-release-public-verification-20261024.json`.
Screenshot artifact **12558070726** is **1,565,440 bytes**, with its actual
14-day retention; this checkpoint does not claim permanent screenshot archival.

**Preservation:** independent read-only tree comparison against prior main
`f06735974a388fa9e1a39e0815341de889cc25ae` verified identical blob SHA,
mode and type for all **23 protected source files / 19 original ledger records**;
the entire `records` subtree is unchanged. Exactly ten intended paths changed:
seven modifications, three additions, zero deletions or mode changes.
Policy/workflow/law files and prior protection/source-recovery receipts are
unchanged. This is Git object preservation proof, not a new raw-byte audit
or rerun of frozen experiments.

**Operating status at the readback:** coordinator **392458906** remains
**active**, with its existing `2,17,32,47 * * * *` cron. No post-merge native
execution was yet observed. The latest actual run is the preserved **40080779828**
old-head planning failure at **09:08:34 UTC**; records index remains
`af17d90c0894ddc5082ee8f13f1d90e4d3cf3e60`. No cause is inferred from an
absent later run. The six-GET source capture, original clocks and actual failure
are retained. This release neither retriggered an expired pilot nor created
another scheduler. Installed scheduling and a successful website release are
not a completed prospective forecast cycle.

The repair's earlier normal/optimized input/restart checks and independent
retained-source DEVELOPMENT_ONLY replay remain valid: **1,206 schedule rows /
516 roster rows**, complete **11-game / 382-candidate / 32-shard** target-date
plan and all input replays, with **zero new provider GETs**. Candidates are not
a claim of usable fixed history for every player or confirmed participation.
No actual operating capture or genuine forecast issuance occurred during this
release verification. Software tests construct explicit test forecasts; no real
retrospective comparison or frozen experiment was rerun.

**Current actual counts:** **six historical bundles / six historical statistical
grades; zero genuine upcoming forecasts, published offers, prospective outcomes/
grades, qualified tickets and financial settlements**. New final outcomes remain
pending until verified actual evidence exists; DNP is not zero production and
corrections append. Research laws, all 13 NBA categories plus PA, conditioning,
full fixed history, limits, inactive studies, missed pilots and separate NFL/MLB
are preserved. No provider key, signup, paid service or new private-key dependency
was introduced.

**Next concrete task:** observe the next actual native run on `ceacbef`,
confirm earliest retained PLAN capture recovery and an admitted immutable daily
plan, then verify real fresh-input capture, timely R0/K0 originals, independent
readback and public delivery. Planning for the retained October 25 UTC inventory
closes **strictly before October 24 21:30 UTC / 4:30 p.m. CDT**. Its first eligible
capture window is **21:30–22:30 UTC / 4:30–5:30 p.m. CDT**, with automatic new
capture stopping at **22:15 UTC / 5:15 p.m. CDT**. First eligible issuance/readback
is **22:30–22:45 UTC / 5:30–5:45 p.m. CDT**, retaining 300-second original
latency and the required remote acknowledgment gates. These are retained-source,
policy-derived windows, not promised or already issued forecasts. Do not shift
them or backfill failures. Later verified final statistical grading and another
successful scheduled run remain acceptance evidence still to be obtained.


## October 24, 09:54 UTC — retained-source planning repair passes focused/recovery verification

**Implementation source `18ec769acf2f237eeba09aaa4e03b6a0caa04a44`**,
branch `implementation/sdv-publisher-identity-recovery`, parent current public
main `f06735974a388fa9e1a39e0815341de889cc25ae`. This later evidence/documentation
checkpoint changes no executing source bytes. The exact current review head and
required full-CI result are recorded on its GitHub PR/checks; neither merge nor
deployment of this repair is claimed.

Actual healthy hosted diagnostic **40083437405** completed at
**09:53:43.750960 UTC**; job **120841474497** succeeded at **09:53:46 UTC**.
Commands:

- `python3 -m unittest discover -s tests -p test_sdv_production_inputs.py -v`:
  **17 passed / 0.410 s**.
- `python3 -m unittest discover -s tests -p test_sdv_production_coordinator.py -v`:
  **26 passed / 138.947 s**.
- The same input command under actual `python3 -O`:
  **17 passed / 0.438 s**.
- The same coordinator command under actual `python3 -O`:
  **26 passed / 138.908 s**.

The same job independently recovered the exact original source pack from this
repository's immutable public Releases archive, authenticated its captured
authorization/request chain, publisher metadata, raw bytes and hashes, and
reproduced `Invalid production identity` using deployed `f067359` on those
same originals. Corrected-source DEVELOPMENT_ONLY plan **and all 11 input
replays** passed, retaining **1,206 schedule rows / 516 roster rows**,
**1,195 outside-date rows**, **11 games / 382 roster candidates / 32 shards**.
Strict no-context import and a selected date containing a TBD event still
rejected. All six future TBD originals remain unchanged. This made **18
read-only own-repository archive HTTP requests**, **zero new sports-source
GETs**, **zero real-history model fits/genuine forecasts** and **zero production record writes**.
The unit suites deliberately construct synthetic forecast/outcome fixtures;
these counters describe the actual-source diagnostic, not those invented tests.
The original capture remains six source GETs at **09:08:56.422085 UTC**.

Regressions cover selected/past/unknown/mixed/reversed IDs, label/UID/time
conflicts, duplicates, strict normalized identities, full-row/plan/input replay,
two consumed PLAN captures with earliest-original recovery, interrupted
readback, no fallback to a later capture, stale originals, closed windows and
role/request/reservation mismatches. Independent source review found an initial
fresh-capture return-contract mistake in the uncommitted proposal; it was fixed
before source `18ec769` and exercised by the successful hosted tests.
Final independent static review found no remaining blocker.

Exact bounded proof is
`evidence/operational/sdv-retained-source-repair-verification-20261024.json`.
This repair adds **no production record type or envelope field**: unchanged
36-file producer inventory, **512 records / 32 MiB** shard limit, fixed history,
original source/archive/action quotas, all 14 categories and mathematical laws.
The 382 roster candidates do **not** establish fixed-history support for every
player or confirmed participation. No frozen comparison or full-history
diagnostic was repeated.

**Next release gate:** required full `unittest discover`, offline demo,
frontend tests and artifact/smoke on the completed review candidate, followed
by a fresh exact-head guarded PR Completion plan. The final approval for PR #22
was consumed by its actual merge/deployment; it does not land this separate
repair. No scheduler, production state, source clocks, missed pilot or inactive
study was changed by this test/evidence package. Real timely forecasts,
publication and later statistical final grading remain pending, with zero
genuine forecasts/offers/prospective outcomes/grades/tickets/settlements at this
checkpoint.


## October 24 — PR #22 merged and publicly verified; actual planning failure isolated

The approved head `4dab23d24f2b46fb49c9ae19ec04d2b5a52968a1` merged normally
as main **`f06735974a388fa9e1a39e0815341de889cc25ae`** at **07:49:06 UTC**.
The merge tree exactly equals the approved tree. Guarded helper run
**40075608129** succeeded without protection bypass, administrator override or
approved-head changes. Actual Pages run **40075629451** completed successfully
at **07:59:40 UTC**; build **120818230698** and deployment **120820182283**
both succeeded.

Independent real HTTPS Chromium verification **40080319441** passed at
**09:02:42 UTC**, against the actual public URL and build `f067359`.
It verified all **23 served manifest/data/static asset byte hashes**, six
historical names/matchups/dates/source IDs, separate clocks, direct History
refresh, all **14 categories**, **18 views** at 1440/390/320 pixels and
**135 scoped/directed 2–6-leg NO_ACTION cases**. Original browser proof was
recovered independently by **40081128541**. Structured proof, exact hashes and
run identities are retained in
`evidence/deployment/pr22-release-public-verification-20261024.json`.
The first verifier run **40077145560** failed because Chromium response bodies
were read after navigation; its failure artifact remains intact. The verification
harness was corrected on its separate verification branch, with no website or
model change. Screenshots remain in artifact **12554484552** for its actual
14-day retention; permanent screenshot archival is not claimed.

The existing installed native coordinator **392458906**, still active with
cron `2,17,32,47 * * * *`, actually started **40080779828** at **09:08:34 UTC**.
It stopped with `_new_plan: Invalid production identity`, issued **zero**
forecasts, retained its successful **six-GET** PLAN capture and recorded the
failure. Issue **#23** and the publication reconciliation preserve that actual
partial state. A cron definition or successful website release is not a
successful forecast cycle.

Read-only original-byte recovery **40082303518 / 40082515698**, with **zero new
sports-source GETs**, identified the specific cause: the 1,206-row season
schedule contains six December 4/5/8/11 TBD/TBD games with exact source home/away
sentinels `-1`/`-2`; all 516 roster identities are canonical. The authenticated
schedule SHA-256 is
`e927b966d1fa0e3129386aac201f115d6b1ce7c5ea1cbe429a0177f1d23dcdde`.
Exact retained references, request counts, bad row identities and source dates
are in `evidence/operational/sdv-retained-team-sentinel-diagnosis-20261024.json`.
The first capture remains `CAPTURED` under attempt
`bd465d17b3a128b93943b057404aa16fea6c237eff9f5dc50b18fa17668e9cd4`;
no source observations or failed results are relabeled.

**Forward repair candidate, not yet merged:** branch
`implementation/sdv-publisher-identity-recovery` is based on current main
`f067359`. Only exact TBD/TBD `-1`/`-2` rows on a strictly later UTC date
may defer team identity validation at the raw full-season boundary. Every row,
original hash and outside-date count is preserved. No-context import,
target-date unknown teams, other negative/mixed identities, conflicting dates,
UIDs and duplicates still fail; normalized plan/input/forecast identities
remain strictly positive. All three normalization/replay call sites use the
immutable selected UTC date. No normalized schema, model law or cohort policy
is relaxed.

PLAN recovery now selects the earliest same-date completed capture before any
new GET. Independent pack authentication, request/reservation accounting,
runtime guard, current source age and current planning window remain mandatory.
Missing/corrupt/stale originals stop; later captures are retained rather than
substituted. Actual new planning clocks remain distinct from original capture
clocks. Interrupted planning can therefore recover even when its two-capture
budget is already consumed, without resetting attempts or creating forecasts.

This candidate's focused normal/optimized tests, retained-byte replay,
independent source review and required full CI are **pending execution** at
this source checkpoint. The completed PR #22 source checks were **1,081 Python
tests / 783.965 s**, demo and **150 frontend passes**, plus 27 optimized guarded
release tests. Those results do not test this forward repair.

The retained October 25 UTC inventory has 11 scheduled games. Its first starts
are October 25 **00:00 UTC** (October 24 **19:00 CDT**); corresponding first
capture/issuance windows, if a valid plan is admitted and later fresh revalidation
passes, are October 24 **21:30–22:30 UTC / 16:30–17:30 CDT** and
**22:30–22:45 UTC / 17:30–17:45 CDT**. Planning closes strictly before
**21:30 UTC / 16:30 CDT**. These are retained schedule facts and policy-derived
windows, not an admitted live plan, a promised execution or issued forecasts.

Counts at the verified public snapshot remain **six historical bundles/six
historical statistical grades; zero genuine forecasts, published offers,
prospective outcomes/grades, qualified tickets and financial settlements**.
The 23 protected first-cycle files, 19 original records, frozen laws/research,
all 13 NBA categories plus PA, conditioning, ledger/source/archive budgets,
missed pilots, inactive scopes and separate NFL/MLB projects are unchanged.
Next: verify this narrow parser/restart repair against the retained bytes and
required checks, open its review PR, then obtain a separate exact-head release
decision. Existing automatic operation needs no daily owner click, but genuine
delivery and later final grading still require actual timely successful runs.


## October 24 — remove the final development-executor launch dependency

Exact predecessor `0a1487a0ef089047acf541028776a5fd2bbe7133` passed real
GitHub CI **40070730240** at **06:51:44 UTC**: **1,075 Python tests / 1,011.075 s**,
demo `OFFLINE_EXAMPLES_ONLY`, **150 frontend passes / 0 failures**,
artifact/smoke and upload passed. Deployment, diagnostic and both release jobs
correctly skipped. This is software/artifact evidence for that predecessor,
not testing of this subsequent push-bootstrap change and not public deployment.

The actual attempt to dispatch its read-only plan failed at process creation:
`exec-server transport disconnected`. It was an execution-environment failure,
not an automatic approval rejection. No command process or confirmed HTTP POST
was produced. Independent GitHub observation at **06:57:00.737 UTC** found zero
matching workflow-dispatch runs. The original identical-tree execution ref and
all earlier observations remain intact; no failed observation is relabeled.

This forward fix moves the launch itself into GitHub's control plane. A normal
owner-authorized connector fast-forward of a uniquely named execution ref starts
the existing workflow's read-only plan. A versioned JSON commit-message envelope
binds action, exact PR/head, policy digest and confirmation. Owner/sender,
nonforced/nondeleted event, ref/after/commit, hosted runner, parent/tree and all
existing readiness gates are explicit. Planning and landing use DIFFERENT refs;
only a later explicitly approved `-land` ref may reach the unchanged guarded
helper's `--confirm`. No plan automatically transitions to landing.

Ordinary build/diagnostic/deploy jobs exclude these execution refs. Existing
candidate CI remains intact, and a separate execution SHA preserves the all-check
policy. Six new synthetic regressions cover owner push, strict versioned intent,
event tampering, missing/duplicate fields, separate action refs and approval.
Their actual normal/full/optimized hosted results are pending on the new exact
candidate; no local executor pass is invented. The hosted plan job now runs the
focused optimized guards before readiness. No sports-source request, model
execution, new collector/scheduler, genuine issuance or frozen evaluation occurs.

The independent source review at predecessor 0a verified all 565 manifest paths,
all ten changed/new bodies, 556 unchanged object/hash references and the protected
23 files/19 records against both predecessor and main. Its temporary receipt is
`/tmp/nml-pr22-independent-api-0a1487a0.json`, SHA-256
`56573f3c0a2790b38ce1e85c8be360d4fddb5ec7943325a6d8f178654c1effd4`.
This is incremental API recovery, not a cold ZIP claim. A fresh final-head
hosted check and actual source/ref/run verification remain required.

Next: run the changed candidate CI, trigger and observe the actual GitHub-only
read-only plan, then obtain the one exact-head release/future-policy approval.
The underlying R0/K0 delivery repair, bounds, all 14 categories, original records,
six historical bundles/grades, zero genuine forecasts and other inactive scopes
are unchanged. Do not backfill a missed window or infer activation from this
bootstrap preparation.


## October 24 — GitHub-hosted guarded release implementation

This forward package extends PR #22 on `implementation/sdv-delivery-repair`
from `7cf07fa88440e55801729b30b5223c714c1c51b7`; main was independently rechecked
at `ef9e270f36bb3b4ee8bbd92d34b12493d759cc45`. It preserves the pending delivery
repair, original records and all protected producers. The final candidate SHA,
hosted CI and actual release-plan results are recorded on PR #22 and its exact
GitHub Actions runs after this checkpoint; no approval is inferred here.

**Actual environment findings:** normal injected GitHub account access returned
`NickNicky19` and the unchanged prescribed watcher returned JSON `ready` at
03:30:10.971131 UTC. The immediately following dry-run landing helper returned
`blocked` at 03:30:56.274495 UTC because its nested CLI could not create an OS
thread. The development workspace had 32,258 defunct processes parented to
PID 1; normal process creation remains unreliable. No infrastructure restart,
process kill, credential replacement or release bypass occurred. A separate
single-process, TLS-verified, proxy-preserving authenticated REST check returned
HTTP 200 for the owner identity and existing active Pages workflow **389957636**.
This verifies the normal bootstrap access, not an actual hosted release run.

**Implemented:** `scripts/github_release.py` wraps the shipped PR Completion
helpers, copied unchanged with verified SHA-256/provenance under
`tools/pr_completion/`. The existing `pages.yml` gains owner-only `plan` and
separately confirmed `land` dispatch modes. Planning has read-only permissions;
only landing has scoped merge/dispatch permissions. Both modes exclude ordinary
site build, operating diagnostic and deployment, and run no project producer or
sports-source request. Candidate CI remains unchanged and must pass all checks.

The runner uses an execution commit with the exact candidate as its sole parent
and an identical tree. Strict owner/repository/workflow/ref/parent/tree/current
PR head/main-base checks keep the runner's own pending check off the candidate
without excluding it from the check policy. Missing or malformed identities,
changed policy/digest, missing exact-head confirmation and rerun landing attempts
fail closed using explicit integrity exceptions, including optimized Python.

Only the unchanged `pr_land.py --confirm` can request merging after a fresh
canonical plan and explicit owner approval. The wrapper retains that original
request time and observes exact-head merging with the unchanged watcher. It then
retains actual main identity and dispatch intent before requesting existing main
Pages publication, because GitHub-token merges do not trigger push workflows.
An acknowledged dispatch is still not a verified deployment. A proven merge
survives later readback/dispatch failure; an interrupted acknowledgment remains
unresolved. Newer legitimate main work is preserved and must contain the merge.

**Verification at this pre-push checkpoint:** independent read-only design/source
review found no landing bypass and identified the dispatch-intent recovery gap,
now addressed. The first focused synthetic run actually ran 19 tests in 0.019 s
and found eight failing subcases plus one error: two fixture adaptations for the
new main readback and strict malformed-input/number/nullable-merge-identity gaps.
Those wrapper defects were corrected forward. Final focused verification passed
**21 tests normally / 0.017 s and 21 under actual `python3 -O` / 0.017 s**:
`python3 -m unittest discover -s tests -p test_github_release.py -v` and the same
command with `-O`. All release actions were mocked; actual helper-file byte hashes
were read and verified. The regression suite covers newer-main ancestry and
preserved merge/dispatch intent after acknowledgment failure. Hosted CI/plan
results remain pending observations here. Earlier final CI **40047276053**
passed 1,054 Python tests, demo, 150 frontend tests and artifact checks on unchanged
predecessor `7cf07fa`; it is not claimed as testing the new hosted wrapper.
No frozen comparison or full-history diagnostic was rerun.

**Next:** run ordinary exact-head GitHub CI,
then dispatch and independently read the actual read-only hosted canonical plan.
Only after that request one consolidated exact-head confirmation for merge,
deployment and the already documented future-only delivery policy. Verify the
actual merge, Pages run, served bytes and subsequent native prospective cycle;
do not call a test/plan a deployment or genuine forecast.

The six historical bundles/six historical grades and zero genuine forecasts,
published offers, prospective outcomes/grades, qualified tickets or financial
settlements are unchanged. No scheduler, capture, issuance, merge or deployment
was created by preparing this code. R0/K0 laws, all 13 categories plus PA,
conditioning, frozen evidence, inactive OPS002/PROS004/S0, missed pilots,
23 protected files, 19 original records and independent NFL/MLB are preserved.
No provider key, new service, signup or operational secret is required.

## October 24, 00:48 UTC — fresh-CI calendar regression repaired; release still pending

Fresh GitHub CI **40044544834** on PR #22 head
`6c1d5bc897c2354facff3c139dbdaab5c8b1025d` finished at 00:38:05 UTC:
**1,053 tests / 1,001.235 seconds, four errors**. The daily-outcome fixture
froze three clocks at October 24 00:00 while base-ledger receipts used the later
real clock. This is an actual failed integration result, not a passing claim.

The fixture now shares one synthetic clock across outcomes, producer, daily
store and base ledger. Before the fix, four original tests produced four
future-receipt errors; the new regression also failed across simulated earlier/
later wall dates. Afterward five focused tests passed normally (0.104 s) and
under actual `python3 -O -m unittest discover -s tests -p test_sdv_daily_outcomes.py -v`
(0.115 s). Deliberately future-dated receipts still reject. Independent fixture
review passed. Runtime validators, all 23 protected producer files and the
19 original records remain unchanged. Source implementation is still
`00a3018bad6ec4b5f23df54a19546b21a3fc4e77`; the forward change is test/evidence
only. Final-head standard CI remains required.

Strict independent archive recovery verified registry
`d522c56179d0f997a4fd586c566651b8b7f690db8982e1bfa22262546b6c07f6`
from records commit `e35c090cdf728da48dac1bd2ac48da17bfd08855`,
including compressed/raw hashes and budget meaning: zero days, zero attempts.
Native run **40042990869**, 00:03:02–00:03:26 UTC, succeeded without forecasts.
There are no hidden issued originals waiting to upload.

The prescribed read-only PR Completion watcher failed with **HTTP 401:
Bad credentials** from its GitHub CLI GraphQL request before environment
reconfiguration. The authenticated connector uploaded/recovered the branch.
After configuration revision 353, code, the test fix and private originals
remain present; network enforcement is reported UNKNOWN, so CLI readiness
must be revalidated after setup. Process exhaustion also remains observed.
No merge or deployment was attempted. No provider credential is requested.

Automatic approval review rejected publishing the full CI log because of
extensive runner/project metadata. That action stopped. The repository retains
only `evidence/operational/sdv-delivery-ci-failure-summary-20261024.json`.
Original GitHub job logs/tool evidence are not claimed as permanent full-log
archival, and no alternate public upload was attempted.

Counts remain six historical bundles/six historical grades and zero genuine
forecasts, published offers, prospective outcomes/grades, qualified tickets or
financial settlements. No source GET, genuine generation, frozen comparison or
deployment occurred. PR #22 remains draft. Next: final-head CI, fresh guarded
readiness, exact-head release/future-policy confirmation, then actual native
capture, timely public forecasts and later verified statistical grades.


## October 24, 00:24 UTC — automatic-delivery repair implemented; release pending

**Implementation source:** `00a3018bad6ec4b5f23df54a19546b21a3fc4e77`,
branch `implementation/sdv-delivery-repair`, based on current public main
`ef9e270f36bb3b4ee8bbd92d34b12493d759cc45`. This is a review candidate,
not a deployment or genuine issuance. The original local assembly commit
`d67d5a45937cbf64bdc3d36fe37ca67b56c66365` remains on local branch
`preserved/sdv-delivery-source-d67d5a4`; its complete tree exactly equals the
GitHub implementation tree `56509fbf62c6a4d60e9fb1381dfe1cabc99d104d`.
No reset, force push or earlier-record rewrite was used. PR #20 and its separate
private player-line work remain at `209d12456f6bba752392f69ed1f2773ef0dc14c5`.

**Actual diagnosis:** the public application renders six readable historical
bundles and six historical grades; the empty Upcoming view reflects zero
delivered genuine forecasts. Actual October 23 native starts included 09:46:44,
14:28:56, 18:38:52 and 21:42:01 UTC. No execution was observed inside the original
13:00–14:00 planning window; the absent run's cause is not established. The
14:28 run failed, while the later two runs completed successfully without
producing a timely plan or forecasts. A configured cron or a successful
no-action run is not evidence of delivery. Public byte/hash, desktop/mobile,
direct History-refresh and source-ID evidence is retained in
`evidence/operational/sdv-delivery-diagnosis-20261023.json`.
The missed protected first cycle, its early-rejected attempt, 23 protected
files and 19 original records remain unchanged.

**Implemented operating change:** the separately registered future v2 policy
`3ea45e39dddee1222a04d2998003ec90f7241f59f2e0a721b2fba128ad97f4ed`
first permits UTC game dates from October 25. Prior-day planning opens at 00:00
and closes strictly before 21:30 UTC. Its first possible planning window is
October 24 00:00–21:30 UTC / October 23 7 p.m.–October 24 4:30 p.m. CDT.
Actual event/cohort and event-specific times require an admitted immutable plan;
none is invented here. The existing coordinator/lock/cron remains the only
scheduler. One held capture writer and at most sixteen read-only waiting shard
workers recover exact inputs and intents, then call the existing T90 producer
only while timely. Local wakes do not authorize late or replacement forecasts.
Generation and required remote recovery retain their T90–T75 window and
300-second original latency; capture T150–T90, automatic new-capture stop T105,
36-hour publisher age, source quotas, participation conditioning, the 26,645-row
panel and unchanged R0/K0 laws are preserved. Old v1 policy/bindings/originals
remain readable under their own identities.

Final-source checks under v2 can occur throughout a UTC day, require at least
four hours of game age, ten hours between captures and the unchanged maximum of
two captures/day. A metadata-only grade selection after capture/work binds the
current exact retained final source. Nonfinal/missing remain pending; DNP is not
zero; corrections append. Failed phases are recorded before publication
reconciliation. Refresh recovery failures now remain visible partial states
while independent eligible captures continue. No comparative study was scored.

**Publication/UI:** Python and JavaScript validate the new 36-file binding and
v2 policy, while preserving the legacy 34-file inventory and exact original
policy associations. A concrete first-date frontend defect was fixed: an
October 25 UTC game may legitimately have its T90 issuance on October 24.
Overview and empty Upcoming now explain the unmet delivery step, link to
readable historical examples, and separate publication, last forecast-input
capture and genuine issuance clocks. An actual eligible future record removes
the empty-delivery banner. Development and ineligible records do not count.
Offers, private prop archives, odds, EV and ticket admission remain separate.

**Capacity and limitations:** unchanged shard limits are 512 records / 32 MiB;
complete reserved roles plus forensic headroom remain 327 records /
13,803,520 bytes. HOLD originals consume no shard ledger records; their
registered worst case is 128 objects / 512 KiB per day within the existing
shared 4,096-object / 512-MiB metadata reservation, with actual archive charges.
The 213-byte source-binding delta projects the frozen maximum forecast envelope
from 32,201 to 32,414 bytes, below the unchanged 65,536 ceiling. This is metadata
arithmetic, not a new full-history run. Synthetic 40-player plan/input bodies
measure 25,035 / 14,569 bytes. Maximum 16 workers plus one capture job can consume
5,950 runner-minutes before short-job overhead. Native cron and queues remain
best effort; maximum-capacity API throughput and the connected held path have
not been measured on a hosted runner. Existing archive/action/source guards
can stop with explicit partial evidence; no unlimited throughput is claimed.
See `evidence/operational/sdv-delivery-capacity-20261023.json`.

**Actual checks:** `node --test --test-isolation=none web/tests/*.test.mjs`
passed 150 frontend tests (13.499 s); `python3 -m multisport_lab.demo` passed.
Focused held runtime tests passed 20 normally / 36.662 s and 20 under
`python3 -O` / 25.717 s; runner tests passed 20 normally / 0.607 s and
20 optimized / 0.616 s. New policy (10) and legacy input (14) focused tests
passed normally and optimized. The cleanup/publication six-test regression
passed normally / 0.092 s and optimized / 0.093 s. Independent review found
no remaining material defect in the final runtime/policy/pins/publication/
grading order. No frozen experiment or new full-history diagnostic was run.

Required local `python3 -m unittest discover -s tests -v` did **not** pass:
1,045 tests / 438.007 s, 44 failures and 19 errors during process exhaustion.
The exact failed log is retained, not replaced by a green claim. The workspace
had 32,255 unreaped processes, 32,026 named git, parented to PID 1 (tail);
forking Git/bubblewrap failed with EAGAIN. A real secondary test-fixture defect
was reproduced: nested setup failed before cleanup registration and leaked a
synthetic history ID. Cleanup now registers before setup; all three new
regressions failed before that fix and pass afterward normally and optimized.
Production history validators were not relaxed and original records are
unchanged. Fresh canonical GitHub CI is the final integration gate, still
pending at this committed checkpoint. See
`evidence/operational/sdv-delivery-local-validation-20261024.json`.

The isolated candidate browser passed 18 desktop/mobile views at 1440, 390 and
320 px, all six verified historical names, all fourteen categories, History
refresh/source IDs/Performance, twelve scope checks and 135 builder NO_ACTION
combinations. No JavaScript error, missing asset or overflow was observed.
Its build marker identifies a development preview; it is not public deployment.
See `evidence/operational/sdv-delivery-local-browser-20261023.json`.

**GitHub upload/recovery:** native push could not fork its HTTPS helper.
Using the existing authenticated GitHub connector, the complete candidate tree
was retained as a normal new branch commit. The local assembly was preserved;
no protected branch was changed. An independent public GitHub ZIP recovery
downloaded 3,471,114 bytes and verified all 555 manifest entries and all 34
changed files against the implementation. A mutable URL/hash alone was not
treated as recovery. See
`evidence/operational/sdv-delivery-source-recovery-20261024.json`.
The separate private MoviOdds draft-asset upload remains unverified after its
earlier HTTP 401; its local original ZIP is preserved. That private archive
problem does not block the licensed SDV statistical-forecast channel.

**Evidence counts:** six historical bundles / six historical statistical grades;
zero genuine prospective forecasts, zero published offers, zero prospective
outcomes/grades, zero qualified tickets and zero financial settlements. This
package made zero sports-provider requests, zero dispatches and zero genuine
generations. Public main/Pages remain `ef9e270`; this candidate has not merged
or deployed. OPS002, PROS004, S0, DEV005, the expired pilot and NFL/MLB remain
unchanged.

**Next concrete action:** finish the final-head standard GitHub checks and
readiness review, then request one consolidated exact-head approval for
merge/deployment and this separately identified future-only operating policy.
Before landing, recover the current production registry and preserve any
already-admitted v1 cycle. After an approved release, verify the actual
default-branch workflow, native run, complete fresh plan/input recovery, timely
original paired forecasts, public served bytes and later verified final grades.
Do not dispatch or backfill a missed window, and do not call code/tests alone
a completed operating acceptance cycle.


## October 22, late UTC — first-cycle start missed; scheduled-run repair prepared

At **23:08:10 UTC / 6:08 p.m. CDT**, the protected first cycle's
22:00–strictly-before-22:30 UTC owner-start window had passed. Read-only recovery
found one manual run, **39825208340**, started **17:43:39 UTC**, rejected as too
early. There was no valid-window launch. The protected records branch was absent
in the current remote inventory. The original 23 producer files, 19 records,
fixed cohort, producer `0c37b30060c2dffb20226bd3efbedc65a75d04e3` and all windows
remain unchanged. Classification: **MISSED START WINDOW WITH AN EARLY REJECTED
ATTEMPT**, zero genuine issuance. The later capture window does not extend the
runner-start deadline. Do not rerun, launch late, rebind or replace this cycle.

Actual native scheduled runs are now observed, superseding only the earlier
zero-run as-of status, not rewriting those observations. **39826518040** at
17:52:51 UTC failed with `Recovered authority is evidence, not a new issuance
capability`. **39856046159** at 21:17:33 UTC failed with `Actual production run
metadata differs`. Both stopped before sports-source capture or generation.
The first failure is explained by a confirmed module-identity defect: `python -m`
minted a private capability in `__main__`, but Coordinator checked the separately
imported canonical module. The second failure's exact field/cause remains
**UNKNOWN**; its validation-time API original was not retained. Later completed-run
API responses are not substitutes for that missing original.

Implementation source commit: **`90c0098a569c5a7e4615fbb1b3db6921d22c5508`**, branch
`implementation/sdv-live-operations`, based on deployed main
`fd1b9f413e2e2fa92f598ac704539a4998932115` and carried checkpoint `731ea67`.
The candidate delegates CLI execution to the canonical module, preserves strict
authority/identity/status gates, reports mismatched field names, and retains exact
bounded event/run originals in a separately versioned execution-report observation
before validation. Rejected observations grant no capability. The 640-KiB
observation ceiling and 1,310,720-byte retained/staging reservation fit within the
unchanged 2-GiB runtime limit; ledger/archive budgets are unchanged. This is not
a global bound for all pre-coordinator failure-path files or report outer fields.
R0/K0 laws, parameters, historical panel, participation semantics and all fourteen
categories are unchanged. Future operation must bind its actual executing main
commit; the older hosted diagnostic is not a timing measurement of this patch.

Required/focused checks: **1,016 Python tests / 650.444 s**, demo, **138 frontend tests**, **149 focused production tests / 134.590 s**, **19 optimized runner tests / 0.765 s**, optimized runtime-boundary and calendar-fixture regressions all passed. Validation receipt: `evidence/operational/sdv-production-entrypoint-validation-20261022.json`.
Commands: `python3 -m unittest discover -s tests -v`,
`python3 -m multisport_lab.demo`,
`node --test --test-isolation=none web/tests/*.test.mjs`,
`python3 -m unittest discover -s tests -p 'test_sdv_production_*.py' -v`,
`python3 -O -m unittest discover -s tests -p test_sdv_production_runner.py -v`,
and the optimized single runtime-boundary regression. No hosted diagnostic,
frozen statistical comparison or new source collection was run. A development
full suite failed **1 of 1,015 tests / 592.536 s** because an existing PROS004
test set an auxiliary receipt to real-now-minus-one-day, which had advanced past
its synthetic checkpoint clock. The test fixture now places it before both
clocks; PROS004 runtime/receipts/protocol remain untouched. The failed log and an
interrupted pre-final-fixture run remain distinct from final passing evidence.

Evidence: `evidence/operational/sdv-production-scheduled-failure-and-missed-first-cycle-20261022.json`
retains all three later completed-run API bodies and failed-log CLI outputs with
actual recovery clocks. It does not claim recovery of the temporary original
Actions artifact or the second failed job's validation-time API body. Separate
immutable independent review receipts cover runtime/retention and the calendar
fixture. Review found no remaining material defect; successful hosted operation
after release remains unverified. Source GETs, dispatches and real model
generations in this checkpoint are all **zero**.

Public main/Pages remain at `fd1b9f4`, deployment run **39781672740**. This repair
is a review candidate, not a deployed fix. Public counts remain **six historical
bundles / six historical grades; zero genuine forecasts, prospective outcomes or
grades, published offers, qualified tickets and financial settlements**. No
development output is promoted. NFL/MLB, S0, DEV005, OPS002, PROS004 and the expired
October 20 pilot are untouched.

**Next concrete action:** review/land the exact candidate through PR Completion,
then verify a real native scheduled run and its original metadata. The registered
planning window remains **October 23, 13:00–14:00 UTC / 8:00–9:00 a.m. CDT**, for
the first eligible UTC game date October 24. Its actual fresh inputs, complete
inventory, timely paired issuance/readback, public forecasts and later verified
final grades remain pending. No manual launch of the missed cycle is needed or
authorized; no new scheduler or provider credential is required by this repair.


## October 22, 13:10 UTC — PR #16 merged and publicly deployed; recurring coordinator installed

The owner approved the consolidated exact-head release and separate documented
recurring operating scope with **“I approve of all. Continue”**. Guarded PR
Completion revalidated head **`1869915ebca29d542e24511d8f45ff20dcf25ffe`**, all
checks, reviews and the same readiness-policy digest, then merged PR #16 by merge
commit without an override. Actual main is
**`fd1b9f413e2e2fa92f598ac704539a4998932115`**, merged **12:50:21 UTC**; its tree
exactly matches the approved head. Frozen implementation source remains
**`caecac74d120f27536a347ebdfe2b51675c7df39`**. The 34 source-file hashes match
the executed `51f712e` diagnostic; future genuine bindings must identify their
actual executing main commit rather than reuse another commit's binding ID.

Pages workflow **39781672740** completed successfully at **13:02:02 UTC**.
Actual `github-pages` deployment **7252908726** has status `success`, the same
main SHA, and URL https://nicknicky19.github.io/Nicks-multisport-lab-project/ .
The served manifest declares that exact build and snapshot
**`be778255423f4ea59af1d2539913851665b672efcc4145ca1ab45b38744a0f3b`**;
publication generation time is **13:01:29.048603 UTC**, separate from deployment,
capture and issuance clocks. Root verified seven hashed data assets plus the
manifest and all seventeen served static files against the merged Git blobs,
then performed strict typed recovery. All original historical forecasts and
grades match the unchanged ledger records.

An independent verifier checked the actual public interface at **1440, 390 and
320 px**, 13:04:12.758138–13:04:35.989692 UTC. Six verified player names, three
historical matchups/dates, source IDs, original clocks, History direct routing
and refresh, six grades, all thirteen categories plus PA, truthful daily/recurring
empty states, Performance filters and the entire scope/direction/2–6-leg
NO_ACTION matrix passed. No JavaScript errors, external requests or overflow
were observed. TLS verification stayed enabled: Chromium rendered the actual
hash-verified public bytes through the already documented TLS-verifying Python
bridge; native Chromium/proxy certificate compatibility is not claimed. The
minutes renderer is deployed, but there is no genuine minutes card while the
future view is empty. No development record was published to simulate one.

Main CI in that actual deployment passed **1,012 Python tests / 646.411 s**, demo,
**138 frontend tests** and the static artifact checks. Both independent record
imports returned `NO_RECORDS`, accurately preserving the empty prospective view.
The extra hosted diagnostic was skipped. No local full-history diagnostic,
frozen comparison, model retuning or source capture was repeated for deployment.

The actual default-branch YAML and GitHub API confirm workflow **392458906** at
`.github/workflows/nba-operations.yml`, state **active**, matching the approved
source exactly, cron **`2,17,32,47 * * * *`**, and the existing shared first-cycle
lock. There is one coordinator, no competing scheduler or native-task change.
The registered first eligible **UTC GAME_DATE is October 24**; its planning
window is **October 23, 13:00–14:00 UTC** under the preceding-day rule. Pregame
input capture is T150–T90 (new captures stop at T105); original issuance/readback
is T90–T75 with the separate 300-second original latency and 36-hour publisher-age
gates. Exact events/cohorts must come from the admitted complete daily files.
No recurring source or forecast phase is due on October 22.

Installation is distinct from actual execution. Read-only schedule inventories
at **12:54, 13:02:23 and 13:05:06 UTC** contained **zero scheduled runs**. Those
dated observations are retained without asserting a failure cause or an execution
log that does not exist. A later observation must be a separate checkpoint.
An additional read-only inventory at **13:14:21 UTC** also returned zero; its
separate dated observation is retained in the release receipt. This does not
establish why GitHub has not exposed a run, nor predict its next launch.
An attempted optional early manual startup check was **rejected by automatic
approval review before command execution**: it would run `operate` today using
the first-cycle ID, outside the approved recurring start/eligibility window.
The rejection explicitly stated that approval did not cover an extra hosted
execution now. No GET, POST, dispatch, capture, worker, retry or bypass occurred.
The approved installed workflow and all original windows remain unchanged.

The separately approved protected first cycle still requires the owner's actual
launch **today, 22:00–strictly before 22:30 UTC / 5:00–before 5:30 p.m. CDT**:
GitHub Actions → **Owner manual daily-snapshot NBA research cycle** →
**Run workflow** on `main`, with these exact inputs:

```text
cycle_id: NBA-SDV-DAILY-001-20261023-401909094
producer_commit: 0c37b30060c2dffb20226bd3efbedc65a75d04e3
confirmation: APPROVE NBA-SDV-DAILY-001-20261023-401909094 0c37b30060c2dffb20226bd3efbedc65a75d04e3
```

No future first-cycle dispatch is installed. No computer/app must remain open
after a valid hosted launch. Its fixed event/cohort, six-GET/no-retry allowance,
capture/issuance windows, **23 protected files and 19 original records** are
unchanged. OPS002, PROS004, S0, frozen research and the expired October 20 pilot
remain inactive/unchanged; the independent NFL/MLB projects were untouched.

Evidence: `evidence/deployment/2026-10-22-pr16-pages.json`,
`evidence/operational/sdv-production-release-activation-20261022.json` and
`evidence/operational/sdv-production-installed-coordinator-independent-review-20261022.json`.
This post-deployment checkpoint is carried on
`implementation/sdv-live-operations`, based on actual main `fd1b9f4`, for the next
coherent working package; it does not silently modify the approved release.

**Public counts:** six historical forecast bundles / six historical grades;
**zero genuine forecasts, published development forecasts, prospective outcomes,
prospective grades, published offers, qualified tickets and financial settlements**.
The successful private diagnostic still has its original 32 DEVELOPMENT_ONLY
forecasts, separate from public and prospective evidence. The project finish line
is still pending: actual timely pregame forecasts, verified public delivery,
actual final-source grading, and a subsequent scheduled execution.

**Next concrete task:** observe the actual native coordinator and retain its
run/job/log evidence, then execute only the already approved eligible windows.
After verified finals exist, retain original final evidence and append statistical
outcomes/grades and traceable corrections. A delayed/missed window or source
failure remains a factual partial/failed cycle; no backdating, replacement cohort,
late partner or relaxed gate is permitted. Missing sportsbook terms remain a
separate offer/ticket limitation.

## October 22, 12:13 UTC — corrected hosted diagnostic passed; originals independently recovered

The user explicitly approved **one** corrected hosted DEVELOPMENT_ONLY diagnostic
at PR #16 head **`51f712e1ca1d4b7edd6c8ba21bfa0d1047b83613`**. That single
execution is now consumed: run **39775425768**, `workflow_dispatch`, attempt 1,
started **12:04:35 UTC** and completed successfully at **12:12:03 UTC**. Only the
diagnostic job ran. All capture/operating, first-cycle postgame, grading and
publication jobs were skipped. There was no rerun, source capture, genuine
issuance, activation or deployment.

The unchanged implementation source is
**`caecac74d120f27536a347ebdfe2b51675c7df39`**. The executed source binding is
**`3d46732c0097a5cbd2d002ae45803746a77cf088efd169321b56c8b65a88434b`**:
it binds the actual approved `51f712e` commit and all 34 source files. A binding
that includes another commit has a different ID even when its source-file hashes
are identical. No producer, mathematical law, protected first-cycle file or
original record changed in this checkpoint.

The run authenticated the complete **26,645-row** retained panel and generated
**32 DEVELOPMENT_ONLY forecasts**, sixteen each for unchanged R0/K0, using
sixteen explicitly invented diagnostic player aliases and synthetic future
schedule/roster metadata. Every forecast contains **all 13 categories plus PA**,
complete probability atoms and `issued_at: null`. This is software/operational
test evidence, not a new accuracy comparison or genuine pregame evidence.

Measured maximum generation-to-original-independent-readback latency was
**217.009114 s**, below the registered **300 s** limit. Maximum generation was
200.822507 s, verification 0.007802 s, verification-to-local-persistence 2.562422 s,
and local-persistence-to-original-readback 37.067821 s. The entire successful
diagnostic step ran 12:04:42–12:11:58 UTC; allowing two seconds for timestamp
resolution gives a conservative **438 s** upper bound for its contained whole
shard, below **900 s**. The unlogged exact monotonic shard duration is not
invented. These observations establish this hosted development execution's
timing; they do not guarantee a future run or test an actual T90 cutoff.

The run retained **34 new immutable objects / 558,889 compressed bytes**, within
the authorized 64-object/32-MiB bounds. The typed runtime snapshot contains
**105 records / 1,161,591 bytes**, maximum encoded forecast envelope **32,201 B**,
and its unchanged outcome/grade/correction/status reserves fit the 512-record /
32-MiB runtime policy. No history was repeated in event packs or truncated.

Durable originals are in authenticated draft release **420671474**, tag
`diagnostics-nml-nba-production-load-20261022t120450`, with the final immutable
Git pointer **`31daf510003cd7750003bf76632e7853d9cc26a6`** on
`diagnostics/sdv-production-load-20261022T120450`. Pointer sequence 14 identifies
snapshot **`3d77de343e9bb37edc94c314740e33bfe270521ed5aa6726934fdad08dab91d0`**.
The executing runner verified a separate restart. Root then independently fetched
the branch into a fresh bare Git object database and recovered **all 34 original
wire objects**, pointer history, exact typed records, probabilities, input bytes,
source binding, OPEN/CLOSED attempt and original clocks at
**12:12:37.000699–12:13:31.895055 UTC**. This used 70 authenticated API GET actions,
zero POSTs and zero sports-source requests. Internal CLI redirect counts are
unknown. Local recovery copies are temporary; the authenticated release objects
and committed Git pointers are the durable originals.

The temporary one-day Actions artifact was uploaded, but its ZIP was not
downloaded. Automatic approval review rejected the attempted download before
execution because the earlier artifact download returned HTTP 403 and the
standing instructions prohibit retrying or bypassing it. No retry or alternate
artifact transport followed. The independently verified durable originals and
already-retained run logs supply the evidence above; the inaccessible full-report
ZIP is not described as recovered.

Exact commands, per-original clock measurements, hashes, typed inventory,
capacity, read-only recovery-helper source and the actual workflow/job result
are retained in
`evidence/operational/sdv-production-hosted-diagnostic-39775425768-20261022.json`.
The separate verifier independently rehashed every wire object and original
receipt, replayed the typed graph/source evidence, and recomputed all five clock
maxima with **no material findings**. Its unchanged receipt is
`evidence/operational/sdv-production-hosted-diagnostic-independent-review-20261022.json`.
The earlier failed-run receipts remain unchanged. Required code checks at this
exact executed head already passed in CI **39772289968**: **1,012 Python tests,
138 frontend tests, demo and site artifact checks**. This checkpoint adds factual
evidence/documentation only; it does not repeat frozen research or model timing.

**Next concrete action:** finish final exact-head release checks, then present
one consolidated PR #16 release/recurring-operation
decision. This diagnostic approval does not authorize that landing, a recurring
activation or another diagnostic. The approved protected first daily cycle still
requires the owner-authenticated workflow launch **22:00–strictly before 22:30
UTC / 5:00–before 5:30 p.m. CDT today**; no future dispatch is installed and none
was made here. Its 23 protected files and 19 original records remain unchanged.

The existing public website remains at main
`377a3e4e69749efeee912a75c51673144f9fc27f` (Pages run 39741220070); it was not
redeployed. Public evidence remains **six historical bundles and six historical
grades; zero genuine forecasts, prospective outcomes/grades, published offers,
qualified tickets and financial settlements**. PR #16 remains unmerged at this
recording, and its recurring cron is not installed. OPS002, PROS004, S0, frozen
experiments, the expired pilot and the independent NFL/MLB projects are untouched.


## October 22 — approved hosted diagnostic; recovery corrections and minutes display

Branch `implementation/sdv-recurring-pregame`. The user approved one hosted
DEVELOPMENT_ONLY diagnostic at exact PR #16 head
`2b8bcd4767fd85d19148dea5587e7da28290a988`. That execution is consumed; it is not
an approval for another run, a changed head, landing, activation or publication.
The new corrected implementation source is
**`caecac74d120f27536a347ebdfe2b51675c7df39`**. The following documentation/evidence
commit and its actual CI result are identified in the checkpoint response.

Actual run **39768069169** started at **11:06:14 UTC** and failed at 11:06:53.
Only its diagnostic job executed. Capture, genuine issuance, first-cycle postgame,
grading and publication jobs were skipped. It uploaded eight objects totaling
**17,611 compressed bytes**, and committed the original partial-input snapshot
pointer at **`edfec1ce4bc20f66a7f58f32a006c2ed92a7d39a`** on
`diagnostics/sdv-production-load-20261022T110633`. It failed before generation with
`Archived release is missing`: actual GET-by-tag returned 404, while the
bounded authenticated inventory and GET-by-ID showed draft release **420618037**.
The first upload problem is not repeated or inferred as this failure's cause.

The correction checks the exact diagnostic draft in a bounded authenticated
inventory before declaring absence or creating anything. An additional offline
reproduction found that a reused reader's decoded asset list could miss a later
checkpoint object. A single read refresh on an exact-name cache miss fixes that;
size/hash/identity mismatches, ambiguity and 403 remain fatal. Public production
recovery, immutable originals, models, source scope and budgets are unchanged.
There was no second dispatch or hidden write retry.

Independent read-only recovery at **11:11:23–11:11:33 UTC** fetched the records
branch into a fresh bare Git object database and verified **all eight objects**,
the snapshot and the exact **three plan/input/local-completion records**. It used
11 authenticated API GET actions, zero POSTs and zero sports-source requests.
No intent, OPEN attempt, forecast, outcome or grade had been issued. The exact
snapshot ID is `7fd2baa8abdad4cbddf8c79f55895223f489cd7946ef4b59b2041f39b67950a3`.
This proves durable recovery of partial test inputs, not hosted full-history
forecast latency or genuine issuance. The temporary Actions artifact download
returned 403; no alternate artifact transport was used. Recovery used its
independently retained original release objects and Git pointer. Local copies
are temporary; remote originals remain in the authenticated draft release.

The read-only NFL comparison reused retained `pull/books.py` at reviewed head
`57c84dea3e7211356e04e201e11cd7090e14adaa`: prop thresholds and game spreads/totals
are parsed separately from odds. NBA-specific coverage and applicable source-use
scope still require admission. A bounded documentary SportsLine review found
public game lines, a join-to-export projections link and terms restricting
redistribution/public display. No SportsLine collector, account, provider key,
raw-source admission or public offer was introduced. These findings do not block
price-independent forecasts.

Recurring research cards now display the **existing history-based reported-minutes
mean and 80% interval**, conditional on appearance and explicitly not confirmed
playing time. Current injury/lineup/blowout adjustment remains unavailable. No
forecast was regenerated to add the display. Private Chromium checks passed at
1440/390/320 px with unchanged synthetic records/probabilities/clocks, all fourteen
categories, readable identities, History refresh, Performance exclusion and the
complete scope/direction/2–6-leg NO_ACTION matrix. The old preview's obsolete
8-GiB policy correctly rejected; its originals remain untouched. The compatible
new temporary preview uses existing current-policy fixtures and an explicitly
synthetic test clock, with actual browser verification clocks retained.

Focused checks passed **28 archive tests normally and under -O**, and **138
frontend tests**. The first lookup-only correction also passed the required
1,008 Python tests (627.691 s) and demo before the independently reproduced cache
issue; that dated receipt is preserved as earlier software evidence, not final
validation of the later correction. The completed candidate then passed
**1,012 required Python tests (594.721 s), demo exit 0**, with all tested bytes
unchanged throughout the run. Commands:

```bash
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
python3 -m unittest discover -s tests -p test_sdv_production_archive.py -v
python3 -O -m unittest discover -s tests -p test_sdv_production_archive.py -v
node --test --test-isolation=none web/tests/*.test.mjs
python3 -m multisport_lab.publication --build-commit caecac74d120f27536a347ebdfe2b51675c7df39 --output /tmp/nml-pr16-corrected-static-artifact
node web/tests/site-smoke.mjs /tmp/nml-pr16-corrected-static-artifact
```

The local artifact passed eight data-file/relative-asset/inventory/NO_ACTION
checks; snapshot `51fa1141d4672f819357a82bd2f234c78dba73204d5c00455a71788627f3e75f`
is a local build, not public deployment. Independent real local-Git checkpoint
integration passed normally (5.492 s) and under -O (3.330 s): successive input,
intent, R0 and K0 original/proof readbacks used genuinely separate decoded API
caches, then an idempotent fresh-writer restore added no writes. That test used
a tiny invented law and zero network/full-history evaluation, producing two DEV
records and no genuine issuance. Exact commands, hashes and the initial fixture
mode mismatch are retained in the independent cache/checkpoint receipt. The
completed candidate and source bytes are ready for CI; the actual resulting CI
run and exact review head are reported in the checkpoint response.

Source binding: `d7b02ae3f7d718de8218e47313fe2da262466e7a8bb8d20d519f42a0823ec87e`.
Only `multisport_lab/sdv_production_archive.py` changed among the 34 bound producer
files; the other 33, both mathematical laws, 23 protected first-cycle files and
19 original records are unchanged. No new record type or budget increase is
needed. The unchanged full-history measurements remain evidence for their
original sources; no frozen experiment or full-history load diagnostic was rerun.

**Next concrete action:** after final exact-head checks/review, obtain one new
exact-head approval for the corrected hosted DEVELOPMENT_ONLY generation/archive/
readback diagnostic (32 MiB / 64 new objects, zero sports GETs, genuine issuance,
public publication or activation). The real unresolved risk is connected hosted
forecast generation and original/proof checkpoint timing, not provider keys.
The subsequent exact-head recurring release/activation decision remains separate.

PR #15 remains publicly deployed at `377a3e4e69749efeee912a75c51673144f9fc27f`,
Pages run 39741220070. PR #16 remains draft/unmerged and its new cron uninstalled.
Public counts remain six historical bundles/six historical grades and **zero**
genuine forecasts, prospective outcomes/grades, published offers, qualified
tickets and financial settlements. No current public deployment was repeated.
The approved first cycle, frozen producer `0c37b30060c2dffb20226bd3efbedc65a75d04e3`
and owner-manual 22:00–strictly-before22:30 UTC / 5:00–before5:30 p.m. CDT launch
remain unchanged. No future dispatch is installed. OPS002, PROS004, S0, frozen
research, expired pilot evidence and the separate NFL/MLB projects are untouched.

## October 22, 10:34 UTC — hosted CI test isolation corrected

Draft PR **#16**: https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/16
on `implementation/sdv-recurring-pregame`. Frozen production source remains
**`4fe1dbeb964b9870b7e8e38ea67a37a4c8871557`**; all 34 bound production files,
23 protected first-cycle files and 19 original records remain unchanged.

Actual CI run **39762525600**, head `b5036bac76db1edf4906cda136596a01120ca8c7`,
failed one of 1,001 Python tests after 548.544 s. The test created synthetic run
123, then inherited the real hosted GITHUB_RUN_ID on leaving its setup context.
The unchanged production guard correctly rejected that mismatch. This was not
a source, model or genuine-operation failure. The original failed run/log hash
and local reproduction are preserved in
`evidence/operational/sdv-production-ci-environment-fix-20261022.json`.

Only `tests/test_sdv_production_runner.py` changes behavior in this follow-up:
the test isolates synthetic run 123, explicitly verifies run 124 still rejects,
and verifies the caller's original environment is restored. Reproduced with
`GITHUB_RUN_ID=39762525600`; all sixteen runner tests then passed normally
(0.585 s) and under `-O` (0.586 s) with that foreign hosted environment. Commands:

```bash
GITHUB_RUN_ID=39762525600 PYTHONPATH=tests python3 -m unittest test_sdv_production_runner -q
GITHUB_RUN_ID=39762525600 PYTHONPATH=tests python3 -O -m unittest test_sdv_production_runner -q
```

The existing 1,001-test local result, 137 frontend result and exact-source
full-history diagnostic remain valid for the unchanged production bytes. No
model/full-history measurement is repeated for this test-only fix. Configured
CI will recheck the completed candidate on its ordinary forward commit; the
exact resulting head and actual CI result are reported in the checkpoint
response. PR #16 stays draft and unapproved for landing/activation. All previous
receipts remain unchanged. The new exact changed-file list is
`evidence/operational/sdv-production-change-inventory-post-ci-20261022.json`.

Independent GitHub recovery of the earlier exact PR head verified all 518
manifest entries, all 34 bound files and its then-67-file change inventory;
source-code recovery is separate from the still-blocked GitHub archive upload.
The additional hosted DEVELOPMENT_ONLY diagnostic remains the next owner
permission gate, with 32 MiB / 64 new-object caps, zero sports GETs, no public
publication or activation. The first cycle remains owner-manual in its original
22:00–strictly before22:30 UTC / 5:00–before5:30 p.m. CDT launch window.
Public main is still `377a3e4e69749efeee912a75c51673144f9fc27f`; Pages run
39741220070 remains the verified deployment. Six historical bundles/grades
remain distinct from zero genuine forecasts, prospective outcomes/grades,
offers, qualified tickets and financial settlements. Broader completion remains
outstanding. This is not a completed forecast operating cycle.

## October 22, 10:18 UTC — completed recurring candidate; hosted archive gate remains

Branch: **`implementation/sdv-recurring-pregame`**. Baseline implementation:
`e5da30977fc9dd0745154854ddbfeb712307cfde`; corrected, frozen implementation
source: **`4fe1dbeb964b9870b7e8e38ea67a37a4c8871557`**. This entry and the new
measurement receipts form a following documentation/evidence commit; its exact
HEAD, draft PR and remote check IDs are reported in the checkpoint response.
No merge, activation, installed cron or public redeployment is performed by
this candidate. The first-cycle files/records and actual main remain unchanged.
`evidence/operational/sdv-production-change-inventory-20261022.json` lists the
exact changed files relative to main.

The completed candidate connects the existing coordinator and planner contracts
to bounded licensed-source capture, all eligible scheduled UTC-date NBA events
and active roster members, exact shared inputs, unchanged R0/K0 generation,
immutable archive/ledger retention, independent recovery, pending/DNP outcomes,
statistical grades, append-only corrections and the existing readable website.
It preserves all 13 requested categories plus PA and the original participation,
source-age and fixed-history limitations. It is not installed or scientifically
qualified.

Required final commands and actual results on unchanged source bytes:

```bash
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -O -m unittest discover -s tests -p test_sdv_production_diagnostic.py -v
python3 scripts/diagnose_sdv_production.py --work-dir /tmp/nml-production-full16-4fe1dbe-20261022 --producer-commit 4fe1dbeb964b9870b7e8e38ea67a37a4c8871557
python3 -m multisport_lab.publication --build-commit 4fe1dbeb964b9870b7e8e38ea67a37a4c8871557 --output /tmp/nml-production-release-artifact-4fe1dbe
node web/tests/site-smoke.mjs /tmp/nml-production-release-artifact-4fe1dbe
```

Observed: **1,001 Python tests passed in 607.646 s; 137 frontend tests passed
in 7,999.295 ms; demo exit 0**. All 215 tested source/test/config/UI file hashes
remained unchanged throughout the required Python run. Six diagnostic-control
checks also passed under optimized Python. Independent review passed sixteen
focused optimized interruption/typed-recovery checks, found no remaining material
issue, and verified all 34 bound source files against the exact source commit.
Binding ID: `cacbba32e237c2841ac75001141a676601a72fb3a2ecafc8659365b726401171`.
All 23 protected files and 19 original records match the frozen first producer.
Static build snapshot `4518f678387c08ae1a9043acf4645739bae11b1c3494400805f39e6717533d1c`
passed root/relative assets/eight data-file/inventory/NO_ACTION checks. The existing
1440/390/320-px private-preview browser receipt remains valid for unchanged
rendering; new strict frontend status validation has focused and full JavaScript
checks. A local build/smoke is not public deployment.

The one additional purposeful full-history diagnostic measured the newly
connected OPEN/CLOSED acknowledgments, preserving the earlier `e5da309` report
unchanged. Actual clocks: **10:13:33.462150–10:17:14.252472 UTC**. It used the
complete **26,645-row** panel and sixteen invented diagnostic aliases, producing
**32 DEVELOPMENT_ONLY records**, all fourteen categories, zero genuine forecasts
and no outcomes/grades. Total duration **220.790 s**; complete shard generation/
persistence/checkpoint **171.238 s**; maximum generation-to-original readback
**137.365 s** (limit 300); maximum individual generation **131.019 s**;
independent separate restart **6.879 s**. Maximum encoded forecast was **32,208 B**.
Exact local archive usage: **34 objects / 556,797 compressed B**, below the
separately enforced diagnostic caps of 64 new objects / 32 MiB. The full footprint
recovered byte-for-byte with typed validation. This was a filesystem archive and
fresh local bare-Git/object-database recovery, **not GitHub archive success,
actual T90 issuance, source capture, model accuracy or prospective eligibility**.

The unchanged complete per-shard reserve remains 327 files / 13,803,520 encoded B,
including future grades/corrections/status/proof metadata and bounded forensic
files, inside 512 / 32 MiB. OPEN/CLOSED consumes two already-reserved status slots.
Global byte and object liabilities, actual usage and unused obligations remain
separate; the capacity receipt gives finite hypothetical profiles rather than a
coverage promise. GitHub server quota, large archive throughput and actual hosted
timing are not established by the local result.

**Next executable action:** authorize exactly one hosted DEVELOPMENT_ONLY archive/
readback/load diagnostic on the final draft-PR head. It uses the existing
`nba-operations.yml` diagnostic mode on this branch, one diagnostic draft release
and records branch, at most 32 MiB / 64 new immutable objects, and zero sports
GETs, genuine issuance, public publication or activation. Automatic review
previously rejected the additional upload; no indirect hosted retry is allowed
before the additional authorization. Once permitted, retain its actual partial
or complete result, independently recover it, then present one exact-head
release/recurring-operation decision. No provider key, signup, new paid service
or new encryption-key arrangement is required for this licensed release route.
Do not dispatch the protected first cycle through this diagnostic.

The existing first cycle remains owner-manual: **October 22, 22:00–strictly before
22:30 UTC / 5:00–before5:30 p.m. CDT**, Actions → Owner manual daily-snapshot NBA
research cycle → Run workflow → main, with the exact cycle/producer/confirmation
in `docs/SDV_DAILY_ACTIVATION_PACKAGE.md`. Actual hosted start must meet that
window. No future launch is installed or promised. Capture and issuance windows
remain 23:00–00:00 and October23 00:00–00:15 UTC. The runner continues independently
after a valid launch; no local app/computer is required to stay open.

Publicly deployed: PR #15 merge **`377a3e4e69749efeee912a75c51673144f9fc27f`**,
successful Pages run **39741220070**, with exact served manifest/build/data/static
hash and desktop/mobile proof retained below. Public counts remain **6 historical
bundles / 6 historical grades; 0 genuine forecasts, 0 prospective outcomes/grades,
0 offers, 0 qualified tickets, 0 financial settlements**. Broader completion still
requires actual pregame public forecasts, verified real final grading, a later
scheduled execution and tested operating recovery. OPS002, PROS004, S0, DEV005,
expired pilot evidence, NFL and MLB remain unchanged. No frozen comparison was
rerun and no forecast/financial qualification is claimed.


## October 22 — recurring operating integration and interrupted-worker recovery

Work continues on `implementation/sdv-recurring-pregame`, based on the ordinary
merge of actual main `377a3e4e69749efeee912a75c51673144f9fc27f`. Source baseline
`e5da30977fc9dd0745154854ddbfeb712307cfde` connects the existing coordinator to
bounded source capture, R0/K0 generation, immutable chunked archives, independent
Git/archive recovery, outcomes/corrections and the existing publication/UI path.
This is a separate recurring implementation; it is not installed or activated by
PR #15. The implementation source and final checks for the recovery fix are
recorded in the completion entry below once frozen. Earlier dated measurements
remain unchanged.

The baseline passed 983 required Python tests (594.174 s), 134 frontend tests,
the demo and static artifact checks. A development-only full 26,645-row,
16-player/32-forecast run completed in 206.106 s, including independent local
bare-Git/archive restart. Generation/persistence/checkpoint took 156.615 s;
maximum generation-to-original-readback was 134.417 s and maximum encoded forecast
was 32,199 bytes. All 14 categories were present; genuine issuance was zero.
This was local timing, not hosted execution, source capture, evaluation or
prospective eligibility. Its immutable receipt identifies `e5da309` explicitly.

A subsequent actual synthetic hard-kill reproduced a material baseline defect:
a fresh host could recreate the same logical subject with a different original
ID after local persistence but before remote checkpoint. The original and fresh
synthetic receipt hashes, clocks and unchanged remote head are retained in
`evidence/operational/sdv-production-hardkill-reproduction-e5da309-20261022.json`.
The baseline is therefore not sufficient evidence of hard-kill recovery. The
forward fix independently checkpoints an OPEN issuance attempt before generation,
permits only its original process to close a completely recovered footprint,
and blocks missing generation from an uncertain recovered OPEN. Known originals
remain evidence and can be recovered without fitting another forecast. CLOSED
attempts permit bounded timely continuation only after typed recovery validates
their exact original scope and footprint. Two status records use the existing
64-status reserve, without an extra per-forecast record or ledger-limit increase.

Independent review also reproduced a cancellation defect: KeyboardInterrupt during
grading retained STARTED/error-null/processing-complete status with an empty grade
summary, which public validation rejected. Explicit KeyboardInterrupt/SystemExit
handling now retains FAILED_OR_PARTIAL and actual original counts, with incomplete
grading pending. The incomplete required run was deliberately interrupted after
99.885 s when this finding arrived; it is not counted as a passed suite. All 16
independent optimized interruption/closure checks passed after the fixes, with no
remaining material finding. The original baseline receipts remain unchanged;
`evidence/operational/sdv-production-independent-interruption-review-20261022.json`
records the working-tree hashes and actual reproductions separately. New strict
Python and frontend closure validation also rejects checksum-consistent wrong
peers, identities, clocks, snapshots and duplicate closure attempts.

The original planning pool's 25,400-byte remainder is not used for production.
New shards retain 512 records / 32 MiB. Complete reserved projection, including
bounded unpublished failure evidence, is 327 files / 13,803,520 encoded bytes.
Future archive policy is explicitly 32 GiB/month, 64 GiB/lifetime and 100,000
objects, with all remaining record roles, cumulative manifests, shared source
captures and parallel reservations charged before mutation. Byte capacity does
not establish object capacity or GitHub/API throughput. The capacity receipt and
`docs/SDV_PRODUCTION_ARCHIVE_LIMITS.md` give both calculations. Production emergency
artifacts now retain only bounded relevant failure originals/reports for one day;
they exclude successful routine work roots, Git/cache trees and archive copies.
They are temporary aids, never the durable archive. The protected first-cycle
postgame artifact scope remains byte-for-byte unchanged.

The only actual GitHub archive smoke created a draft release but failed its
asset upload; the original server reason was not retained and is UNKNOWN.
Automatic approval review rejected the additional immutable upload before
execution because it was an additional mutation without explicit approval.
No transport workaround or indirect hosted retry followed. Local official-CLI
mock tests found/fixed explicit upload-length framing, but do not establish the
original failure cause or successful GitHub durability. Real hosted archive
upload/readback and connected timing remain an operating blocker. The bounded
hosted diagnostic uses at most 32 MiB / 64 new objects, a diagnostic draft release
and records branch, zero sports-source requests, no genuine issuance or public
publication. It needs the additional owner authorization identified in the
archive receipt before it can run.

The proposed single existing coordinator uses quarter-hour checks, all eligible
UTC-date NBA events and all active roster members, with explicit exclusions and
hard event/player/shard/request limits. It preserves conditional-on-appearance
semantics, 36-hour exact-asset publisher-age limits, unknown upstream observation,
missing injuries/lineups, the unchanged April 14 historical panel and frozen laws.
The proposed cron exists only on this implementation branch. Actual default
main still has the separately verified prior coordinator; no new recurring
production execution or scheduler was installed. Offers, prices, EV and ticket
qualification remain separate; all scope/direction/2–6-leg NO_ACTION gates remain.

Current public evidence is the PR #15 deployment below: six historical bundles
and six historical grades; zero genuine upcoming forecasts, prospective outcomes
or grades, published offers, qualified tickets or financial settlements. No
new source collection, live issuance, model comparison, activation or deployment
was performed by this readiness work. The owner-only first-cycle launch remains
22:00–strictly before22:30 UTC / 5:00–before5:30 p.m. CDT today, with its exact
approved cycle/producer/confirmation on main. Approval alone is not a future
dispatch. The 23 protected files and 19 original records remain unchanged.

## October 22 — PR #15 merged, deployed and independently checked

The approved exact head `2640d90b833f2b6bd4afe88583609699bb72d8aa` was
revalidated and landed through the guarded PR Completion helper by merge commit.
Actual main merge: **`377a3e4e69749efeee912a75c51673144f9fc27f`**, at
07:32:38 UTC. Required checks/review conditions and the landing policy were
unchanged. No administrator override, protection bypass or force push occurred.
Pages run **39741220070** deployed successfully at 07:44:41 UTC. The public site
serves that exact merge, with publication clock `2026-10-22T07:44:10.569642Z`.
All six data assets and sixteen static files passed exact hash checks. Desktop
1440 px and mobile 390/320 px browser checks passed readable historical identities,
matchups/dates, original IDs, independent clocks, History refresh, all 14
categories, six historical grades, and every scope/direction/2–6-leg NO_ACTION
combination. Native Chromium cannot trust this environment's proxy CA; browser
checks used TLS-verified actual served bytes at the public URL, without disabling
TLS verification. Complete commands/results/limitations are retained in
`evidence/deployment/2026-10-22-pr15-pages.json`.

At this deployment there are **six historical bundles and six historical grades;
zero genuine forecasts, prospective outcomes/grades, published offers, qualified
tickets and financial settlements**. No unchanged website redeployment followed.
The default-branch workflow readback is retained separately in
`evidence/deployment/2026-10-22-installed-operations-after-pr15.json`.

The separately approved first cycle is unchanged: producer
`0c37b30060c2dffb20226bd3efbedc65a75d04e3`, all 23 protected source files and
19 original ledger records retained byte-for-byte. Approval does not install a
future dispatch. The owner must open **Actions → Owner manual daily-snapshot NBA
research cycle → Run workflow**, select **main**, and supply the exact cycle, producer
and confirmation from `docs/SDV_DAILY_ACTIVATION_PACKAGE.md`, on October 22
**22:00 through strictly before 22:30 UTC / 5:00–before 5:30 p.m. CDT**. The
capture and issuance windows remain 23:00–00:00 and October 23 00:00–00:15 UTC.
No early dispatch, owner impersonation, replacement subjects, backdating or
unattended launch promise is made. The following new recurring implementation
is separate from those protected execution files and requires its own review.

## October 22 — recurring planning and exact-source recovery preparation

This is continued implementation on **`implementation/sdv-recurring-pregame`**
in `/workspace/nml-sdv-recurring`, based on reviewed PR #15 head
`2640d90b833f2b6bd4afe88583609699bb72d8aa`. Implementation source commit:
**`326390f7e229eb3a28b89a1c57fb45e2df1d2ee0`**. The following handoff/hash-index commit and exact resulting
head are reported in the checkpoint response. PR #15 remains unchanged and draft;
this branch does not reuse its pending landing confirmation or activate anything.

**Actual public state remains main `af0456d` / PR #14 / Pages run 39720789962**,
verified in the preceding deployment checkpoint. No new website build/deployment
was requested here. Six historical bundles and six historical grades remain;
genuine forecasts, admitted offers, prospective outcomes/grades, qualified tickets
and financial settlements were zero at the verified public readback. Nothing in
this preparation creates any of those records.

The additive `sdv_recurring_plan.py` freezes a separate planning-only proposal,
`NBA-SDV-DAILY-002`: October 24–30 UTC game dates, planning on the previous UTC
date at 13:17–13:47. It reuses the unchanged daily normalizer, complete source
identities and original publisher JSON, retains the full UTC-date event inventory
and exclusions, and selects the first two chronological eligible events with the
existing two-lowest-active-IDs-per-team rule. This allows up to eight player-event
subjects across two games, without claiming that any forecasts or capacity exist.
Separate fresh event/cohort revalidation preserves T150–T90 input and T90–T75
proposed issuance windows, 36-hour publisher age and unknown injuries/upstream
observation. It grants **`NONE_PLANNING_ONLY`** authority. It never fits R0/K0,
issues a forecast or shifts an existing cycle. All 14 categories remain in scope.

`sdv_recurring_store.py` uses the existing public create-only ledger APIs with a
closed typed registry, exact source/release retention, original history references,
immutable retries and semantic whole-plan replay. Its fixed planning-only pool is
64 records / 2,097,152 encoded B, charged alongside max(actual original/daily
usage, the protected first-cycle floor of 155 / 31,431,880 B). Conservative combined
projection: **219 records / 33,529,032 B**, below unchanged 512 / 33,554,432 limits
by **25,400 B**. Unknown/interrupted files remain charged; consumption is not
reserved twice. The pool does not fund expanded forecasts. A larger complete
source rejects rather than truncating or raising limits. Repeated bytes with new
clock metadata cannot replace an original; a later operating extension needs a
separate observation linked to shared bytes.

Independent review found and corrected two real defects before this checkpoint:
empty/excluded inventories lacked a release-asset/year cross-check; live planning
and validation could preserve the entry clock after deadline overrun. Every path
now binds the actual season and records separate start/completion clocks, rejects
late completion/admission, and replays original clocks read-only. Receipt clocks
remain distinct: delayed disk writes recover original bytes with
`local_persistence_completion=NOT_ESTABLISHED_BY_RECEIPT_CLOCK`,
`prospective_admission=False` and zero genuine forecasts. An actual local bare-Git
push followed by fetch into a fresh object database verifies independent typed and
byte recovery of invented fixtures, without claiming real remote archival.

Commands/results on completed behavior:

```bash
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
python3 -m unittest discover -s tests -p 'test_sdv_recurring*.py' -v
python3 -O -m unittest discover -s tests -p 'test_sdv_recurring*.py' -v
git diff --cached --check
```

Observed: **867 required Python tests passed in 503.089 s**, demo exit 0,
all **36 new tests** passed normally (0.971 s) and optimized (0.949 s).
Independent review reran 18 planner tests normally and all 36 optimized tests,
found no remaining material issue and verified the 23 protected producer files.
No source HTTP, model comparison, full-history operating diagnostic, scheduler,
genuine issuance or real grade was created. The unchanged frontend/public checks
from PR #14 and configured exact-head CI for PR #15 remain separate evidence;
this incomplete operating branch has not received a new CI or deployment claim.
Exact reviewed hashes, resource policy and test results are retained in
`evidence/operational/sdv-recurring-planning-20261022.json`; definitions and
remaining integration seams are in `docs/SDV_RECURRING_PLANNING.md`.

The approved first producer remains `0c37b30060c2dffb20226bd3efbedc65a75d04e3`;
all original records, frozen laws/experiments and first-cycle windows remain
unchanged. The next actual product action is owner-authenticated manual dispatch
**October 22, 22:00–strictly before22:30 UTC / 5:00–before5:30 p.m. CDT** using
`docs/SDV_DAILY_ACTIVATION_PACKAGE.md`. The source capture and issuance windows
are still 23:00–00:00 and October23 00:00–00:15 UTC. There is no installed future
first dispatch; a bot cannot impersonate the required owner. Hosted execution
runs independently after a successful valid launch. PR #15's bounded recovery fix
still needs its already-requested exact-head landing confirmation.

Broader completion remains outstanding: genuine timely inputs/issuance/publication,
verified real final grades, a subsequent scheduled run, and the remaining v2
producer/intent/completion, remote checkpoint, paginated publication and single
trusted recurring coordinator integrations. Those cannot be inferred from this
planning-only component. Do not activate it or promote its development source
interpretations into genuine forecasts. OPS002/PROS004/S0, the expired pilot, NFL
and MLB remain untouched. The postgame coordinator installed by PR #14 remains
the only active new scheduler; recurring pregame issuance is not installed.

## October 22 — PR #14 merged and public; pending-boxscore forward fix

The owner approved exact PR #14 head
**`c7862040063c4bc6088aeb8978839dff54b90eb9`**. The guarded PR Completion helper
rechecked that head, green checks, empty unresolved-review conditions and unchanged
landing-policy digest, then used matching-head automatic merge by **merge commit**.
Actual main merge: **`af0456d29b2922a400340c998502e963bf85d6e8`**, merged at
04:09:30 UTC. No administrator override, protection bypass or force push occurred.

Pages run **[39720789962](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39720789962)**
completed successfully, including deploy job **119637488628** at 04:23:02 UTC.
The actual public manifest serves build `af0456d`, publication clock
`2026-10-22T04:22:33.820663Z`, snapshot
`d4b79e6da05a99e361e5254b223a8a983e5f3d918ee8aa4fcf0af07451e925db`.
All six data-asset hashes and sixteen static files match the exact merge; strict
typed recovery and the six original historical forecasts/grades pass unchanged.
The retained proof is
[evidence/deployment/2026-10-22-pr14-pages.json](evidence/deployment/2026-10-22-pr14-pages.json).

Independent browser checks at 1440/390/320 px passed the six verified names,
three historical matchups/dates, accessible IDs, all 14 categories, separate clocks,
direct History navigation/refresh, descriptive daily Performance filters and its
honest zero-grade state, plus all three sport scopes / all three directions /
2–6-leg NO_ACTION. There was no overflow or JavaScript error. Native Chromium
cannot trust this environment's proxy CA; the check rendered TLS-verified actual
public bytes at the public URL with a fresh manifest. TLS checking was not disabled.
The release supplies descriptive reporting and final-statistics recovery; it does
not create prospective results or qualify forecasts or tickets.

### Installed execution versus the first forecast launch

GitHub readback confirms **workflow 392458906 active**, path
`.github/workflows/nba-operations.yml`, with default-branch YAML identical to the
approved head. It was installed at 04:09:31 UTC and had zero runs at readback.
Configured cron is 13:17 UTC daily. October 22's occurrence is a guarded no-op;
first eligible postgame occurrence is **October 23, 13:17 UTC / 8:17 a.m. CDT**.
GitHub does not expose a guaranteed next-run time. The code admits only October
23–30, 13:00–14:30 UTC and at most two started captures, six GETs each, no retries;
afterward it refuses collection but does not disable the cron automatically.
It never generates forecasts or dispatches the first producer. No local app or
computer needs to remain open for this GitHub-hosted postgame workflow.

The separately approved first producer and all **23 protected execution files**
remain identical to `0c37b30060c2dffb20226bd3efbedc65a75d04e3`, binding
`002419f25184496ccead9cf92556116872550e6f29ad6edfc60cc5846a00f733`.
All **19 original parent-ledger receipts** remain unchanged. Manual workflow
392407623 is active, with zero runs and source use **0/6** at readback. There is
**no installed future first-cycle dispatch**. The authorized owner launch remains
October 22 **22:00 through strictly before 22:30 UTC** / 5:00–before 5:30 p.m. CDT,
using the exact command in `docs/SDV_DAILY_ACTIVATION_PACKAGE.md`. Capture is
23:00–00:00; issuance/readback October 23 00:00–00:15 UTC. Neither workflow was
manually dispatched here. Native automation remains paused. OPS002, PROS004, S0,
the expired October 20 pilot and frozen experiments are unchanged.

### Separate forward fix, not included in the deployed release

Review during deployment found a concrete catch-up defect: a valid retained
FINAL schedule with **zero target-event player-boxscore rows** raised a score
reconciliation error. A later restart then replayed that same proof and failed
before its second permitted capture (synthetic October 24/25 reproduction:
collector called zero times, zero outcomes/grades). Original forecasts were safe,
but useful recovery was stranded.

Branch **`implementation/postgame-pending-evidence`**, isolated at
`/workspace/nml-sdv-postdeploy` from current main `af0456d`, implements the narrow
fix in source commit **`e8d05d8a127c061ffb1402c6d08df634daf40fb4`**. The subsequent
handoff/hash-index commit and exact draft-PR head are reported in the checkpoint
response. Only a fully validated final event with no matching player rows becomes
`FinalEvidencePending` / `FINAL_BOXSCORE_UNAVAILABLE`. Per-subject grading leaves
it pending and writes no MISSING, DNP or zero outcome. Independent admission still
rejects a forged outcome, and hash, identity, final-status and supplied-count
contradictions remain errors. No coordinator, model law, source budget, producer
file, original record, probability atom or issuance clock changed.

The disk-backed regression replays the first pending proof, permits the second
complete capture, appends **one shared outcome / two synthetic statistical grades**,
preserves originals byte-for-byte and blocks a third source capture. Additional
cases cover headers-only, unrelated-event rows, invalid identities and idempotent
pending retries. Central and independent review found no material issue. Tests
use invented records only; no HTTP, genuine issuance, model comparison or real
grade was generated by this fix.

Commands on the completed behavior candidate:

```bash
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -O -m unittest discover -s tests -p test_sdv_daily_grading.py -v
python3 -O -m unittest discover -s tests -p test_sdv_postgame_runner.py -v
git diff --check
```

Actual local results: **831 Python tests passed in 504.337 s**, demo exit 0,
**111 frontend tests passed**, optimized grader **24/24** and coordinator **22/22**
passed independently. No frozen model evaluation or extra hosted full-history
diagnostic was run. Conservative capacity is unchanged: **155 records /
31,431,880 bytes**, below the unchanged 512 / 33,554,432 limits; no new ledger
record schema or slot was introduced. This source commit is not part of the public
build. Its separate draft PR requires exact-head review/approval before landing.
Final configured CI and independent remote recovery are reported in that PR and
the checkpoint response without rewriting this deployment receipt.

### Counts and next action

Actual public inventory remains **six historical bundles and six historical
grades; zero genuine forecasts, published offers, prospective outcomes,
prospective grades, qualified tickets or financial settlements**. Upcoming remains
honestly empty. The next useful code action is to review and land the bounded
pending-boxscore fix separately. The next genuine product action is the already
approved first manual cycle in its original start window; approval alone is not
a scheduled launch. Successful hosted dispatch no longer requires an open app.
Later statistical grading uses verified final evidence; recurring pregame
operation remains **NOT_IMPLEMENTED**, and offers/odds are separate requirements.

## October 22 — bounded postgame recovery and descriptive reporting candidate

**Implemented and independently reviewed; this follow-up is not merged,
deployed or installed.** Branch `implementation/sdv-recurring-operations` in
`/workspace/nml-sdv-operations` preserves merged main
`4400be06183ac86082aa0b77dd2d93a0ac6ab88c`. Implementation source commit:
**`bd18e0af64048576489d3283b002452655aa8a31`**. The subsequent handoff/hash-index
commit and resulting exact PR head are reported in the checkpoint response.
Earlier source-admission commits and deployment evidence remain in this branch.

The owner-approved PR #13 release is actually public, as recorded below. A fresh
GitHub readback still reports exact approved head `d67bd6c`, merged as `4400be0`,
and Pages run **39713282201** completed successfully. GitHub now reports PR #10
MERGED at 02:47:12 UTC, with original head/merge field `c0a7b4b`, following the
approved ancestry landing; no separate PR #10 landing command was issued here.
Its operating reservation remains inactive. PR #12 is still OPEN and draft at
`709c39e6ce3312663f2bd98457f5f46d63ae2124`. No PROS004/OPS002/S0 activation occurred.

### Concrete implementation and corrections

`multisport_lab/sdv_daily_grading.py` authenticates the exact committed source-use
review/config, original publisher release metadata, CSV bytes/hashes, capture
requests/clocks, shared input and eligible original forecast identities. It
requires explicit final schedule/count/score evidence and appends one shared
outcome per subject plus separate R0/K0 statistical grades. DNP, missing,
postponed and nonfinal states remain distinct; unsupported cancelled semantics
remain unresolved. Corrections append links and new grades; original forecasts,
outcomes, grades and clocks are never replaced. The publication admission hook in
`publication.py` validates the recovered graph independently of the writer.

`multisport_lab/sdv_postgame_runner.py` and `nba-operations.yml` prepare one
main-only hosted **postgame** coordinator, with actual API/runtime/source proof,
a single writer, fresh Git recovery and bounded failure reporting. Proposed cron:
13:17 UTC on October 23–30, working only 13:00–14:30 UTC. It permits at most two
started captures total, one per UTC day, six source GETs each including redirects,
no retries, 256-KiB metadata and 2-MiB CSV limits. It persists a start marker before
collection. It never generates a forecast or dispatches the first producer.
Recurring pregame issuance is **NOT_IMPLEMENTED** by this workflow.

Independent and central review reproduced and fixed these concrete risks:

- A failed PR or Pages request could strand publication after records already
  existed. Publication now retries without new sources/grades, independently of
  PR creation and exhausted collection budgets. It checks actual public manifest,
  build, typed IDs/bodies and asset hash. Dispatch acceptance is not deployment.
  A factual acknowledgment is appended only after verified served-byte recovery,
  preserving the exact records head until Pages has imported it. Known advanced
  main revisions fail explicitly before a mismatched dispatch.
- Later Pages builds lacked the Git ancestry needed to authenticate earlier
  reviewed source commits. The Pages checkout now retains full history; a local
  shallow/fail-closed/unshallow-recovery regression preserves the exact byte pins.
- Recovery could admit three validly checksummed proof observations despite the
  two-observation cap. The standalone publication hook now counts and semantically
  validates all proofs, including partial proofs with no outcomes, before its
  no-outcome fast path.
- Capacity added the full reserve repeatedly to already-consumed slots. Collection
  and grading now share actual-bytes-plus-unused-slots accounting. Exact metadata
  embedded in a valid proof is retained once; covered CSV originals are persisted
  directly in their canonical proof-linked records. Unknown originals remain part
  of actual usage. No history or probability atom is removed.
- An interrupted retainer could leave a proof and one CSV, then block every
  restart. Recovery fills only exact missing bytes already durably retained, keeps
  their original clocks, and otherwise records an explicitly incomplete state
  while permitting a later separately bounded attempt. It does not recapture an
  interrupted UTC-day observation or fabricate successful completion.

`web/daily-performance.mjs`, its `sdv-daily.mjs` connection and small `app.mjs`
filter wiring add model/category/UTC-date/issuance-lead filtering, distinct player
and event counts, mean-based MAE/bias, existing proper scores, zero-support counts,
DD/TD Brier, interval coverage and discrete-CDF calibration. Exact model revisions,
history identities and evidence lanes remain separate. DNP/pending are not zeros;
paired models are not independent subjects. Definitions in
`docs/DAILY_PERFORMANCE.md` precede all genuine daily outcomes. The existing
historical scorecards, readable names, routes and NO_ACTION are preserved.

### Actual verification

Required commands executed on the completed behavior candidate:

```bash
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -O -m unittest discover -s tests -p test_sdv_daily_grading.py -v
python3 -O -m unittest discover -s tests -p test_sdv_postgame_runner.py -v
python3 -m multisport_lab.publication --build-commit 1f567e473dda779eddbaf62d0dc73217bb256013
node web/tests/site-smoke.mjs output
python3 web/tests/browser_smoke.py output --screenshots /tmp/nml-operations-browser
git diff --check
```

Observed results: **827 Python tests passed in 504.580 s**, **111 frontend tests**,
demo exit 0, both optimized integrity suites **21/21**, artifact smoke and Chromium
1440/390/320 checks passed. The browser harness now waits for route rendering and
uses the existing direct History link instead of its obsolete button selector.
Its first attempt exposed those harness defects; corrected full checks passed.
Invented Performance inputs separately passed all 14 category rows and
model/category/date/lead filters without page overflow or JS errors at all three
widths. These are local software/browser checks, not another public deployment.

The extended existing typed test uses the complete original 26,645-row history
and real `DailyStore`, local Git writer, independent fetch/import and publication
validators, with explicit invented clock/producer-trust/source fixtures. It does
not fit a model or send HTTP. It produced **one shared outcome / two SCORED grades
/ 14 categories**, preserving both original forecast bytes and all 19 parent
receipts; later-clock restart wrote nothing. Actual final-candidate measurements:
retention 2.062 s, normalization/grading 1.655 s, Git flush/readback **7.585 s**
(unchanged 60-s limit), fresh publication import 7.957 s, graded site build 12.098 s.
This is local synthetic timing, not timing of a genuine hosted operating cycle.
The final independent reviewer found no remaining material issue and reproduced
both optimized suites, diff checks and all 23 frozen source pins.

The full conservative plan is **155 records / 31,431,880 encoded bytes**:
19 original / 1,817,800 B, 60 first-cycle slots / 9,658,368 B, and 76 postgame slots
/ 19,955,712 B. Limits remain **512 / 33,554,432 B**. Runtime uses the actual recovered
ledger plus remaining postgame slots; the static plan is not a claim that those
records exist. New code/tests/measurements and source hashes are retained in
`evidence/operational/sdv-postgame-candidate-20261022.json`.

Source inspection remains **3/3 actual GETs**, 84 rows / 57 fields / 68 appearances
/ 16 explicit DNP across three earlier games, zero target-event rows and no model
scores. Independent fresh GitHub readback of exact source-evidence commit
`1f567e473dda779eddbaf62d0dc73217bb256013` passed at 03:19:39.461250 UTC; originals
are now durably recovered, as detailed in `docs/SDV_FINAL_SOURCE_REVIEW.md`.
No further sports-data request occurred during implementation/tests. The hash
index is refreshed separately for this completed checkpoint; its earlier stale
entries did not authorize restoring or changing newer source files.

### Actual operation, dependencies and next action

All 23 first-cycle producer files remain identical to reviewed producer
`0c37b30060c2dffb20226bd3efbedc65a75d04e3`, binding
`002419f25184496ccead9cf92556116872550e6f29ad6edfc60cc5846a00f733`.
The fixed four-player cohort, 36-hour publisher-age policy and windows are intact.
First workflow 392407623 remains installed/manual-only with **zero runs** on the
fresh readback. No future dispatch is installed, no native task was reactivated,
and first-cycle source usage remains **0/6**. Its separately approved owner launch
remains October 22, 22:00–strictly before22:30 UTC; capture 23:00–00:00, issuance
October 23 00:00–00:15. Use the exact command in the activation package only then.
Late/missing/stale/changed input must retain an inactive or partial result.

Current public counts remain **6 historical bundles / 6 historical grades**;
**0 genuine forecasts, 0 prospective outcomes/grades, 0 published offers,
0 qualified tickets and 0 financial settlements**. Actual final evidence stays
pending. No statistical comparison, qualification, return or future result was
manufactured. Finality remains provisional and future corrections are append-only.

Next concrete release step: push this separate candidate, independently recover
its exact head, open a review PR and run configured CI. Per-PR/current-head approval
is required before landing/deploying it and installing its bounded postgame
schedule/final-source path. This does not block the already-approved first manual
cycle. Its public publisher originals need no encryption-key installation or new
provider credentials. A hosted run and actual served grades remain unverified
until they occur. Later recurring pregame operation and broader coverage require
a separately versioned cycle after the protected first run; complete player-offer,
ticket and financial-settlement work also remains open. NFL/MLB and frozen
experiments were untouched.


## October 22 — PR #13 landed and public daily-snapshot release verified

Owner explicitly approved exact PR #13 head
`d67bd6c5486f1d6e76c5f396b7be515ab78f87c2`, its inactive PR #10/#12 dependency
ancestry, merge-commit landing and deployment. Fresh PR Completion readback
confirmed the same head, all checks green, no unresolved review threads, unchanged
all-checks policy and allowed merge method. Marked ready and used only the shipped
`pr_land.py`, with policy digest
`70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df`.
The exact-head watcher observed MERGED. Actual main merge commit:
**`4400be06183ac86082aa0b77dd2d93a0ac6ab88c`**, merged at 02:47:10 UTC.
No override, bypass or force push was used.

Pages run **39713282201** completed successfully, including actual deploy job
119612887201 at **02:59:45 UTC**. Public URL:
https://nicknicky19.github.io/Nicks-multisport-lab-project/ . Independent served-byte
verification confirmed build `4400be0`, manifest version 6, publication time
`2026-10-22T02:59:14.696547Z`, manifest SHA
`b5d5de2f1c0f7d8baa6cdef18be35402b90782c8160d511982a2cc7e0474f175`
and snapshot ID
`f93797bdb3bd570669361748ae47bf864957016609cfb7c35f334f2a20cebd33`.
All six referenced data assets matched their hashes; all 15 served static files
matched exact merge blobs. The original six forecast and grade bodies matched
retained records. Names, historical matchups/dates, source IDs, independent clocks,
History direct refresh, all 14 categories, and the 2–6-leg/direction/scope NO_ACTION
checks passed at desktop 1440 and mobile 390/320, without overflow or JS errors.

Browser limitation is explicit: direct Chromium HTTPS encountered the environment
proxy's untrusted CA. Browser rendering used TLS-verified public responses at the
public URL through a bounded request bridge; no certificate verification was
disabled. This is served-data/rendering evidence with that transport limit, not a
claim that native Chromium TLS succeeded. Complete deployment/readback facts:
`evidence/deployment/2026-10-22-pr13-pages.json`; local screenshots and original
readback report: `/tmp/nml-public-verification-4400be0/`.

Actual public counts: six historical bundles / six historical grades; **zero**
genuine forecasts, published offers, prospective outcomes, prospective grades,
qualified tickets, financial settlements or published DEV bundles. The daily
channel accurately remains INACTIVE. Offers do not block future research issuance.
OPS002, PROS004, S0, the expired pilot and frozen experiments remain unchanged.

### First-cycle approval is retained; it is not a schedule

The separately approved cycle remains
`NBA-SDV-DAILY-001-20261023-401909094`, producer
`0c37b30060c2dffb20226bd3efbedc65a75d04e3`. All 23 protected files match that
source across approved PR/main/working state. Actual installed GitHub workflow
**392407623** is active, manual-only, with zero runs at 02:53:31 UTC; main YAML
contains no cron. Nothing was dispatched or armed. First-cycle source usage is
**0/6**. The exact documented owner-authenticated command remains the launch path.
Start October 22 **22:00 through strictly before 22:30 UTC** (5:00–before5:30 p.m.
CDT), capture 23:00–00:00 UTC, issue/read back October 23 00:00–00:15 UTC.
No early dispatch, shifted window, new player or late partner is permitted.

A scheduled dispatcher with GITHUB_TOKEN would dispatch as github-actions[bot]
and fail the frozen owner-only workflow and independent API/runtime guards. Do
not spoof that actor or silently alter the first producer. The historical native
task remains paused. Later scheduling requires a separately reviewed trusted
scheduled entrypoint; an approved manual cycle is not an installed future job.

### Broader goal: isolated postgame work in progress

Created normal worktree `/workspace/nml-sdv-operations`, branch
`implementation/sdv-recurring-operations`, from actual merged main. The current
source-admission checkpoint is `5ab020a`; no later branch changes have landed.
Protected first-cycle files are unchanged. New source work used a **separate three
GET budget**, fully consumed: one release metadata request and one CSV request
with one explicit public-asset redirect; no retries, credentials or broader source
requests. Exact originals, clocks and audit receipts are retained under
`evidence/data/2026-10-22-sdv-final-*`. Metadata and CSV hash replay passed.

Actual final-source CSV: **43,806 bytes / 84 rows / 57 fields**; existing normalizer
and retained FINAL schedule join accepted all rows: **68 appearances / 16 explicit
DNP**, zero duplicate keys or rejected joins. All six team scores and player point
sums reconcile across three past games. Independent verification reproduced those
facts and admission references. This does not independently verify every non-scoring
count or all participants. Publisher/upstream/retrieval clocks remain separate;
upstream observation is UNKNOWN, finality provisional and corrections append.
Target event 401909094 is absent and remains pending. No outcome or grade was
appended and no model comparison was scored.

New source admission is narrow: this publisher-release CSV family, exact original
release binding, explicit finality/count/completeness checks and at most two bounded
postgame observations for the first cycle. It neither inherits direct ESPN access
nor silently grants unlimited league-wide storage/collection. Public licensed
originals need no encryption-key setup; old ESPN encryption remains untouched.

Next concrete implementation: additive genuine grading/provenance/restart wrapper,
publication admission gate and one coordinated postgame catch-up workflow on this
future branch, with focused failure-path tests and separate review before landing.
The broader project's recurring pregame issuance, league expansion, later grading,
future results and complete offer/ticket delivery are **not completed** by PR #13.

## October 22 — functioning daily-snapshot candidate; release and cycle approval pending

**Implemented and independently verified; no activation, merge or deployment.**
Review PR #13: https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/13 .
Branch `implementation/sdv-daily-forecast` began from retained evidence commit
`998840972bd21c5fd62a7491d3d2c9eb3af4d77d`. Re-fetched main remains
`411f904e4f9d577f97ca3a4ae6ba52fdb81ee130`. PR #10 remains draft at
`c0a7b4bc3205d723b13d0f70baf66f3806e731ee`; PR #12 remains draft at
`709c39e6ce3312663f2bd98457f5f46d63ae2124`. This main-targeted release includes
their existing inactive dependency ancestry; it requires approval of that
integration, not merely approval of one new adapter. Their branches were not
reset, rewritten, merged or activated. The final PR-head SHA is reported in the
PR/checkpoint response after committing this handoff; do not confuse it with the
fixed producer source below.

Fixed proposed genuine producer source:
**`0c37b30060c2dffb20226bd3efbedc65a75d04e3`**, 23 matching executed files,
binding `002419f25184496ccead9cf92556116872550e6f29ad6edfc60cc5846a00f733`.
UI wrapping correction is `797c69f0a007cb1f6c3270e0ad24414df8029af8`; later
documentation/preview-tool commits do not change those producer files. Freeze
this producer SHA for all retries; never substitute dynamic HEAD after writing
records. The exact first-cycle proposal and runnable dispatch command are in
[SDV_DAILY_ACTIVATION_PACKAGE.md](docs/SDV_DAILY_ACTIVATION_PACKAGE.md).

### Actual delivered implementation

`sdv_daily_inputs.py` normalizes the two real SportsDataverse CSV schemas, with
strict event/player/team/season/status/cohort and duplicate/missing-field checks.
It binds exact release identities, CSV/metadata bytes/hashes and separate source
clocks. It fabricates neither ESPN JSON responses nor an ESPN event revision.
`sdv_daily_cycle.py`, registered config and manual-only `sdv-daily.yml` establish
one separately versioned owner-dispatched cycle. Actual GitHub run/attempt/actor,
source bytes, common input and actual clocks are checked; a caller-created
authorization dictionary cannot activate the producer.

`sdv_daily_producer.py` uses unchanged R0/K0 laws and the complete 26,645-row
history. Every model has all 13 requested categories plus PA from its coherent
complete joint law. The historical availability/cutoff limitations remain;
the panel ends at `2026-04-14T00:30:00.000000Z`. Active roster membership does
not establish participation, health, starting status or minutes. Outputs remain
conditional on appearance; qualification is unavailable for every category.

Genuine issuance uses the original R0 T90 guard. The first early DEV attempt
correctly stopped at that guard before producing a forecast. A separate explicitly
non-issuing distribution carrier now supports early development calculation;
tiny synthetic checks prove exact R0/K0 input hashes, training counts, every
weighted atom and all 14 marginals against the frozen calculation. Development
records have null issue times and cannot serialize as original R0 issuance.
No clock was patched or target retimed for the actual-source preview.

`sdv_daily_store.py` / `sdv_daily_remote.py` provide exact compressed licensed
original retention, typed graph recovery, one-writer guards and real Git
checkpoint/readback. Parent history is authenticated and shared once. Local
persistence, remote checkpoint, independent recovery and eligibility are distinct.
Late/unacknowledged originals remain ineligible after restart. Existing peers
survive; missing peers are generated only while timely. Private exact-request
write/completion contexts prevent generic calls from asserting genuine issuance
or remote acknowledgments. A durable capture-start marker precedes source GETs;
fresh-host recovery cannot reset an uncertain/used request budget or silently
replace a partial input. Required windows are checked before each GET.

Full-path execution exposed repeated validation of the same original history.
The interrupted five-forecast DEV attempt remains at
`/tmp/nml-sdv-real-preview-6f36b98`, unchanged and ineligible. Scoped authenticated
memoization now clears after each operation and still checks changed/missing
bytes and clocks on the next operation. One profiled forecast read improved
11.671→3.902 seconds; five-forecast recovery took 1.540 seconds. No model parameter,
ledger ceiling, original byte or experiment was changed to solve this runtime risk.

`sdv_daily_publication.py`, manifest 6, `web/sdv-daily.mjs`, existing renderer and
Pages workflow connect the independent research channel. Development, genuine
daily snapshots, historical research, stale sources and missing data have distinct
labels. Readable identities, conditional meaning, model, issue/generation/input
clocks, source ages, forecast horizon and panel cutoff are visible; source IDs and
hashes remain in details. Raw sources stay outside Pages. Genuine eligible records
can be imported from the fixed records branch and published through the existing
Pages workflow without waiting for a future records PR to merge. Source/activation
checks remain specific to this protocol; OPS002/PROS004 guards are unchanged.

The real typed-import test caught a universal transport defect hidden by tiny
fixtures: an actual branch includes `records/README.md`. The import now selects
only configured ledger-kind subtrees while preserving strict JSON/path/size/byte
checks. The real-data mobile preview also caught long admission-reason overflow;
the renderer reuses existing wrapping styles. Both defects have focused regressions
and passed actual integrated verification.

`sdv_daily_outcomes.py` supplies offline final-CSV normalization and shared-outcome /
separate-statistical-grade linkage, with source-byte replay, DNP/missing/nonfinal/
postponed/unresolved handling and append-only corrections. Its final-source route
is tested synthetically. Genuine final-source admission must be reviewed when
actual final evidence exists; it is not inferred from this schedule/roster review.
Nothing here creates an outcome, financial settlement or qualified ticket.

### Actual-source development and durable recovery

Completed model/data run source was
**`86cbb6142e2ee24f3d8e5c9dc5043aca7b9f565a`**. Its immutable originals retain
that exact producer binding. Later candidate changes are genuine-capture controls
and the publication import fix; focused tests verify those changes without
repeating the completed model calculation.

The retained two actual CSVs and release metadata produced **eight DEV bundles**,
four selected players × unchanged R0/K0, all 14 categories and **26,645 joint atoms
per model**. Own-history counts: Caruso 56, Williams 56, DeRozan 77, Gordon 36.
No model comparison or outcome was scored. Full calculation/local persistence
took **80.946938 seconds**, peak **150,512 KiB**, while required tests also ran.
This is local non-issuance execution evidence, not hosted future-timing proof.

Normal Git push + independent fresh-object-database readback took **11.526203s**:

- Branch `diagnostics/sdv-daily-001-20261022-dev-86cbb61`.
- Archive commit `14d4dab3f6fc8a4125e472f8b1f7461f007a73e3`.
- Independent second fetch: `/tmp/nml-sdv-independent-14d4dab`.
- Snapshot SHA `c19780c085d900434db1c8153e501ec1f469f1f05294024c8689df7529ee5fdb`.
- **40 records / 2,295,625 bytes**, including all original 19 byte-identical
  receipts; both exact CSV bodies and exact release JSON independently recovered.
- Eight null-issuance DEVELOPMENT_ONLY bundles; **zero genuine forecasts,
  new outcomes or new grades**. This diagnostics branch cannot enter automatic
  genuine publication. The archive flush added no genuine issuance acknowledgments.

Actual private preview: `/tmp/nml-sdv-real-site`; asset SHA
`ecbc367310a651bde0b590a9d23c09e7481efb8c36487747b9050dc6f8ee566c`,
249,405 bytes. Largest forecast envelope 30,766 bytes (<64 KiB). Desktop/mobile
1440/390/320 passed all four names/matchup, 14 rows per bundle, expanded real
provenance without overflow, conditional participation, clocks/source age/history
cutoff, zero genuine Upcoming, six historical bundles/grades, direct History
refresh, sport scopes and every 2–6-leg/direction NO_ACTION check. No JS errors.
All 40 original records remained unchanged. `scripts/preview_sdv_daily.py` rebuilds
the current UI against independently recovered DEV originals without generation;
its successful real-data build/smoke and repository-overwrite rejection were checked.

The scoped publisher-release source-use receipt retains the actual README and
attribution/modification notice. CC BY applies here as the publisher's data-store
label, not a software-license inference or direct ESPN permission. This route
needs no private encryption key; the original ESPN encryption design is unchanged.
**Zero additional provider-source GETs** were made. The earlier retained source
audit's request ledger and observation clocks remain unchanged. Four read-only
requests to our own deployed website verified current public data; the first
local reporting attempt used the wrong grade-field name and the corrected report
reads `performance`, without changing any site or data.

### Operating policy, capacity and exact next action

Initial daily policy: **schedule and roster publisher ages ≤129,600s (36h)**;
24-hour documented cadence + 12-hour delay tolerance, not an optimized scientific
freshness claim. Publisher update, UNKNOWN upstream observation, retrieval,
normalization, actual generation/issue, game and historical-panel clocks stay
separate. Re-downloading old bytes cannot refresh content. Retrieve/normalize/
recover input and intent T150–T90; generate/persist/recover T90–T75, with ≤300s
per original. This does not satisfy the old fresh-observation T90 protocol.

Capacity includes current 19 / 1,817,800 bytes plus conservative **112 records /
27,615,232 bytes** for all planned source/input/auth/intent/forecast/completion,
outcome/grade revisions, correction links and bounded operational metadata:
**131 records / 29,433,032 bytes**, within unchanged **512 / 33,554,432** limits.
No repeated history or omitted probability atom is used to fit that budget.

Proposed cycle `NBA-SDV-DAILY-001-20261023-401909094` is registered separately,
digest `eab839d53f26623f1256ef09d64b617f6b6bbb96dd36a1ea65d534c3e1590f92`.
Fixed event/cohort/source routes are in the activation package. Manual hosted
start: **October 22, 22:00 through strictly before 22:30 UTC (5–before5:30 p.m.
CDT)**. Capture/input recovery: **23:00–00:00 UTC (6–7 p.m. CDT)**. Generation/
original recovery: **October 23, 00:00–00:15 UTC (7–7:15 p.m. CDT)**. Six source
GETs maximum, including redirects; no retries. Exact new asset revisions and
freshness remain unknown until that approved capture. A stale publisher file,
changed cohort or missed window must fail/retain partial state, never backfill.

The authenticated CLI identifies `NickNicky19`. Existing GitHub access supports
branch push/recovery and PR creation. Administrative workflow-setting inventory
returned HTTP403 and remains UNKNOWN; no secret inventory or hosted genuine-run
success is inferred. No new secret/key/signup/service is required by this route.
The new genuine entrypoint has not run. **No scheduler or task is armed.** A manual
dispatch must actually occur during the stated start window after approval; code
merge alone will not populate Upcoming. Owner-controlled next decision is one
consolidated exact-head PR/release plus this specific operating/publication cycle.

PR #13 remains draft. Automatic approval review rejected an attempted ready-for-
review status change: it would change release state before the consolidated
approval. No status mutation occurred and no alternate transport was used. The
final owner request must include marking this exact head ready as well as its
guarded merge/deployment and the separately named cycle. Authorized PR-description
editing and read-only checks continued independently.

### Commands and actual verification

- Hosted CI at `786a506` exposed a local-test origin defect: the depth-one PR
  checkout was bare-cloned as a shallow server. A tiny two-commit reproduction
  confirmed that Git can return zero from fetch while rejecting that shallow
  root, leaving `FETCH_HEAD` empty and the next checkout failing. The final
  typed-import fixture now seeds a complete, explicitly synthetic one-commit
  origin with the exact 23 current source files and original 19 receipts/README.
  It checks source-byte equality and non-shallowness; all production transport,
  typed validation and independent readback code remain real and unchanged.
  The proposed genuine producer remains `0c37b30060c2dffb20226bd3efbedc65a75d04e3`.
  The operating workflow already uses a full checkout. This test-only correction
  neither replays a model nor supplies operating admission. Final exact-head
  hosted checks are reported separately after this checkpoint is committed.
  Corrected real typed-import fixture: normal **1 passed / 98.490s**; optimized
  **1 passed / 94.712s**. The independent verifier rechecked the unchanged
  23-file producer binding and `git diff --check`.
- `python3 -m unittest discover -s tests -v`: **782 passed / 530.033s**, stable
  completed candidate; log `/tmp/nml-sdv-final-0c37b30-python.log`.
- `node --test --test-isolation=none web/tests/*.test.mjs`: **103 passed**.
- `python3 -m multisport_lab.demo`: **PASS**.
- Focused normal/optimized cycle/input/producer/runner/store/remote checks: **PASS**.
  The later preview-tool safety checks add **3 passed under optimized Python**:
  normalized/symlink aliases cannot overwrite originals, and unaccounted archive
  blobs are excluded from bounded copying. These do not repeat model calculation.
  Real typed local-Git import (no semantic-helper mock): **1 passed**, normal
  114.986s / optimized 99.604s; explicitly synthetic prospective wire fixtures,
  no source collection or model fit. Independent review found no remaining blocker.
- `python3 -m multisport_lab.sdv_daily_runner preview --store-root
  /tmp/nml-sdv-real-preview-86cbb61 --sample-root
  .local-data/sdv-input-audit-20261021/originals --producer-commit
  86cbb6142e2ee24f3d8e5c9dc5043aca7b9f565a`: completed through the equivalent
  Python resource/timing wrapper; **8 DEV / 0 genuine**. `/usr/bin/time` was absent;
  that wrapper launch exited127 before model execution and was replaced, not
  misclassified as a source/model failure.
- `DailyGitCheckpointWriter(... diagnostics/sdv-daily-001-20261022-dev-86cbb61).
  prepare(); flush()`: actual GitHub push/fresh recovery **PASS**; separate verifier
  independently fetched exact `14d4dab...` and matched all bytes.
- `python3 -m multisport_lab.publication --output /tmp/nml-sdv-inactive-release
  --build-commit 797c69f0a007cb1f6c3270e0ad24414df8029af8` and
  `node web/tests/site-smoke.mjs /tmp/nml-sdv-inactive-release`: **PASS**.
- `python3 scripts/preview_sdv_daily.py --records-root
  /tmp/nml-sdv-independent-14d4dab --output /tmp/nml-sdv-reproducible-preview`,
  followed by artifact smoke: **PASS**; original-data snapshot unchanged.
- `python3 /tmp/verify_sdv_daily_preview.py /tmp/nml-sdv-real-site`: actual-data
  Chromium desktop/mobile checks **PASS**, loopback only.
- `git diff --check`: **PASS**. GitHub PR checks are observed separately through
  the PR Completion watcher at the final pushed head; they are not a deployment.

Initial required-suite failures were three old synthetic-clock fixtures whose
real import clocks exceeded simulated October 21 phases after the calendar
changed. Only `tests/test_operating_diagnostic.py` and
`tests/test_pros004_readiness.py` fixture clocks changed; all three targeted cases
then passed. Intermediate overlapping source-pin checks correctly rejected
uncommitted file changes; the stable final suite above passed. No frozen runtime,
statistical comparison, pilot receipt or result was rewritten.

Changed implementation files are the eight `sdv_daily_*.py` modules, new manual
workflow/config, existing publication/Pages wiring and daily frontend module/app/
snapshot integration; focused new tests/fixture plus legacy manifest compatibility
and clock-fixture tests; current preview script and new source/e2e receipts,
protocol/activation docs, context and this handoff. `git diff
998840972bd21c5fd62a7491d3d2c9eb3af4d77d --name-only` provides the exact file list.

Public verification at `2026-10-22T01:59:24.416454Z` still serves **main411f904**,
manifest4 SHA `a9d38753fa721528e30fb7c4df8d9d43bec7bbf93baf221b8a17ea4f95d344c8`,
NBA asset SHA `2747629ef1bb9736f0dba4b75f94ea665368bb7b8758e4a31d1b82df6c48ad67`:
six RECONSTRUCTED_RESEARCH bundles, six historical grades, zero offers/candidates.
No new Pages deployment was attempted. **Genuine forecasts0; published offers0;
prospective outcomes/grades0; qualified tickets0; financial settlements0.**
DEV8 are separate software/real-input evidence, not future issuance or model
accuracy. PROS004/S0, OPS002, expired pilot and DEV005 remain inactive/frozen;
NFL and the separate MLB project remain untouched.

Next concrete action: review PR #13 and the activation package, then approve or
defer the single exact-head release and fixed manual cycle/publication actions.
After approval, merge through guarded PR Completion, verify the existing Pages
release, and dispatch only in the registered start window. Genuine outcomes stay
pending until verified final evidence is available and its source admission is
resolved; no odds, offer, settlement rule or ticket EV is a forecasting prerequisite.

Exact machine-readable evidence:
`evidence/operational/2026-10-22-sdv-daily-development-checkpoint.json`.

## October 21 — actual alternate-source schedule and cohort audit passed

Following the Covers decision, the owner inspected one SportsDataverse schedule
and roster CSV under the scoped publisher-CC-BY release basis. **Five sample
GETs of a six-request ceiling**, including two counted GitHub 302 responses and
their manual follows, produced one release-metadata body and two CSV bodies.
Combined with the preceding four-document check: **nine GETs / 3,425,016 bytes**,
zero retries/rejections, unchanged 2-MiB per-response ceiling. No provider key,
signup, payment, private endpoint, sportsbook request or new source was added.

Actual schedule: **1,206 rows / 1,206 unique event IDs**. Actual roster: **517 rows /
517 unique player IDs**. The selected event matches the registered ID, start,
teams and scheduled status. All four fixed player IDs/names/team assignments
match; the original two-lowest-numeric-active-IDs-per-team rule independently
reproduces that cohort. Active roster status is not an appearance guarantee.
Both CSV sizes/SHA256 match GitHub's separately retrieved publisher metadata.
An explicit-exception offline audit passed under `python -O`, followed by a
separate-process replay from a fresh local directory with identical semantic
results. This is actual-source row verification, not a synthetic forecast test.

The CSV observations were **23:12:58.588035** and **23:13:10.246987 UTC**. Publisher
file ages were **42,123.588035** and **42,075.246987 seconds**. The documented update
cadence is daily. Do not promote a new download into a newer publisher update,
claim T90-live inputs or bind these preparations to the existing OPS002 cycle.
No provider event revision was inferred from these different source files.

The concrete next implementation task is a small CSV-to-shared-input normalizer
and a separately reviewed daily-source input/plan version, including explicit
publisher-age/freshness semantics. Preserve unchanged R0/K0 laws, the full fixed
history, original OPS002 reservation/windows and current operating-key safeguards.
Missing offers/prices are not prerequisites. Current source observation is still
preparation: no activation, issuance, public website output, outcome or grade.

Exact source clocks, request inventory, hashes, audit-code hash and replay facts:
`evidence/data/2026-10-21-sdv-current-input-audit.json`. Original bytes, ledger,
scope decision and audit helper are locally retained under
`.local-data/sdv-input-audit-20261021/originals/`; remote durable raw recovery is
unverified. No application code/model changed or frozen evaluation/diagnostic
was rerun. PR #10/#12 and all inactive/project boundaries remain unchanged.

## October 21 — Covers assessed; alternate forecast-input route identified

At clean integration HEAD **00ed62a341ead7693c6d62bd162c42a7630c3313**, Nick asked
about Covers or another source. One owner performed a bounded **four GETs** for
documentation/release metadata, **zero sports-data GETs**, zero redirects/retries,
1,092,710 response bytes, unchanged 2-MiB per-response limit. The first guessed
Covers terms URL returned 404; its footer supplied the actual `/terms` URL, which
returned 200. No automatic-approval rejection or access bypass occurred.

Covers' terms, marked August 5, 2026, sections 2/11.j/19, restrict modification,
republication/distribution and public display absent prior written permission.
No applicable public-data/API exception was established. **Do not select Covers
as the current automated/public-product source** or assume its pages solve the
ESPN admission problem. No Covers player row, offer or category coverage was read.

**Prioritize SportsDataverse's public data releases for the next bounded input
sample.** Its re-fetched data-store README retains the explicit publisher CC BY 4.0
label and lists NBA schedules and rosters through season 2027. Public schedule
release metadata independently lists `nba_schedule_2027.parquet`, 95,824 bytes,
updated **2026-10-21 11:30:57 UTC**; this metadata was actually observed
**23:09:14.603848 UTC**, not at the publisher's earlier update time. This is a
publisher-documented keyless download route, still ESPN-derived, not a claim of
independent original data or blanket upstream clearance. No account, provider
key, signup, paid service or trial is required for the inspected public route.

Next concrete task: inspect current schedule/roster Parquet bytes, verify the
upcoming event/status/start and selected-player/team identities, and measure
freshness/version coverage. Retain publisher attribution, modification notice,
source hashes and distinct download/update clocks. The documented roster family
is not yet verified roster rows; the schedule asset is not yet a verified event.
Use a separately reviewed input/normalizer/plan version. The original four-ESPN-
response OPS002 reservation/windows are unchanged; this is not its activation.
This identifies a technical row-verification task under a published data-license
basis rather than requiring a universal bespoke provider-permission request.

Exact URLs/statuses/clocks/hashes and remaining fields are in
`evidence/data/2026-10-21-covers-sdv-source-choice.json`. Original document bodies
and request ledger have create-only local copy/readback under
`.local-data/source-alternatives-20261021/originals/`; remote durable raw archival
is not established. No behavior/model changes or diagnostic reruns; original
records, all 14 categories, PR #10/#12 drafts, PROS004/S0, NFL/MLB and public website
remain unchanged. Genuine issuance, published offers and new outcomes/grades
remain zero. Prices/offers remain separate from statistical forecast inputs.

## October 21 — forecast-delivery focus and deployed-main integration

The executor recovered. Existing PR #12 local/remote HEAD was verified clean at
**709c39e6ce3312663f2bd98457f5f46d63ae2124**; normal fetch confirmed main
**411f904e4f9d577f97ca3a4ae6ba52fdb81ee130** and draft PR #10
**c0a7b4bc3205d723b13d0f70baf66f3806e731ee** unchanged. A separate review branch,
**implementation/ops002-site-integration**, integrates that main with PR #12 by
normal merge ancestry. Its commit is the ordinary merge commit containing this
checkpoint; neither PR is landed or activated by it.

Eight publication/display/manifest overlaps were resolved by retaining the
already-integrated manifest-v5 implementation from 709c. All executable code,
tests, fixtures, frozen research and 19 original records (1,817,800 bytes) remain
byte-identical. The deployed historical display catalog is also byte-identical
to main. The merge preserves main's deployment checkpoint in this handoff.
This removes the candidate's main-integration conflict, without claiming new
forecast capability, a new operating producer or a deployed website change.

Focused checks: **8 publication-channel Python tests / 75.384 s**, **11 display
Python tests / 62.885 s**, **31 frontend tests**, demo and static artifact smoke
passed. Optimized-Python Chromium passed 1440/390/320, six names/matchups/dates,
direct History/refresh, all 14 categories, separate clocks, safe display fallback,
scopes and 2–6-leg/direction/NO_ACTION behavior. The first browser attempt could
not bind loopback in the default sandbox; the same command passed with supported
network permission. No automatic-approval rejection, provider GET or alternative
source transport occurred. Exact commands/log hashes and scope are recorded in
`evidence/verification/2026-10-21-ops002-main-integration.json`. The unchanged full
670-Python/93-frontend source checks and successful CI 39606717365 are reused;
there was no behavior change requiring another full run or model diagnostic.

The read-only delivery preparation command retained its **31-file verified
6777025deca7c03636f5cb6739cfcc77cb0b5e49** binding and returned exit 2,
**BLOCKED_NOT_ACTIVATED**. The existing paired exporter and browser deliberately
reject activated eligibility; merging inactive software alone cannot populate
Upcoming. A valid future release must connect actual reviewed activation and
timely recoverable originals, then explicitly include them in the main build.
Offers/prices are not prerequisites for that statistical path.

**The first operating blocker remains source admission.** The retained review
does not establish an allowance for the four fixed ESPN reads, public-repository
ciphertext retention/location/duration and necessary derived publication. Nick's
affirmative continuation reply is retained as such; the requested exact existing
authorization/document reference has not yet been supplied or admitted. No key,
secret, provider permission or activation is inferred. Owner backup/recovery,
authenticated hosted raw/key readback and trusted entrypoint remain subsequent
dependencies. Secret presence remains UNKNOWN. The next concrete action is to
review that exact existing source-use evidence before more downstream work.
If it cannot cover this plan, keep OPS002 inactive and version a later permitted
source/import reservation separately. The October 22 23:40 UTC activation deadline
and capture/generation windows remain unchanged.

Polymarket is parked. Nick reports that a subsequent Markets/resolution review
still found no applicable NBA correction rule. That is a user-reported documentary
finding, not a new source-body receipt or admitted rule. Originals, partial v2,
private preview and missing fields remain unchanged; no further search/capture.

Public main still contains six historical bundles/six historical grades, with
zero genuine forecasts, published offers, prospective outcomes/grades, qualified
tickets or financial settlements. This checkpoint does not deploy or publish
anything. PR #10/#12 remain draft; PROS004/S0, the expired pilot and its records,
frozen experiments, NFL and MLB remain untouched.

## October 21 — bounded exact-condition CLOB inspection and semantic offer v2

**Actual result: one retained NBA contract enriched into a typed, incomplete
local semantic record; zero complete contracts.** Native YES/NO token mapping is
now verified. No NBA correction/regrading rule was established. The private
single-card preview is updated, with all fourteen categories retained as scope.
The original 28 partial player-stat rows remain PTS10/REB10/AST8; no new event or
player cohort was collected and no previous incomplete observation was backdated.

Branch: `implementation/one-event-paired-pilot`. Starting local/remote HEAD:
**9a7bdcb019697d972990f81ff31913b75dd44e24**, clean; normal fetch confirmed the
same remote and main **411f904e4f9d577f97ca3a4ae6ba52fdb81ee130**. Implementation:
**b8347b152e6e0bd07e18cba38d4e4fb93fd2f0d3**. Later metadata HEAD does not replace this source pin. PR #10/#12
remain draft, PROS004/S0 inactive. The prior exact-head recovery and successful CI
39596602230 are preserved in the archived prior PR body. Final pushed-head
readback and configured CI results are retained in the current PR #12 description
rather than changing an already-verified head to insert its own hash.

### Actual four-request result

Nick authorized four additional read-only source/documentation GETs, redirects
and retries included, for the exact retained condition. ROOT was the only HTTP
requester; all agents used zero requests. The separate supplement pins the earlier
12-request ledger's exact bytes. **4/4 used, 651,274 bytes, one counted 302 and
its separately counted follow, zero retries or automatic-approval rejections**;
each response remained below the unchanged 2 MiB cap. No source request followed
exhaustion. Earlier originals and their clocks/ledger are unchanged.

1. Official Get CLOB market info documentation: 200 / 578,287 bytes, observed
   **12:36:02.581777 UTC**; exact production `GET /clob-markets/{condition_id}`,
   `security: []`, credentialless examples, token ID/outcome-label meanings.
2. Official Help Center root: 302 / zero bytes, **12:36:38.940819 UTC**; automatic
   follow disabled; returned `/en/` location retained.
3. Returned English Help Center: 200 / 72,511 bytes, **12:36:50.030627 UTC**;
   category links, without an applicable NBA player-stat correction rule.
4. Exact retained-condition CLOB response: 200 / 476 bytes,
   **12:39:13.542467 UTC**; condition/start/token set agree with retained Gamma,
   with explicit YES/NO token associations.

The pre-data CLOB decision is separate from the Gamma decision. Its API-specific
basis combines the newly inspected exact no-auth operation, retained official
Market Data Overview application/read workflow and personal informational-use/
copy terms. It is a narrow interpretation for one personal/local informational
read/retention/private review, not a blanket API, trading, recurring/bulk collector,
account/wallet or public data-distribution admission. HTTP 200 and checksum claims
are not substitutes for that review or provider authenticity. No provider key,
signup, payment, trial, subscription or operational encryption key was needed.

The CLOB response describes tokens/order-book parameters, without NBA statistical
correction/regrading meaning. Generic NBA correction documentation, generic
oracle challenge/finality and an uninterpreted `customLiveness` literal do not fill
that field. No claim is made that every venue policy/clarification is absent.
**Recommendation: retain this source as partial; its currently retained routes
cannot satisfy the complete-contract requirement. Do not request more events or
prices to solve a settlement gap.** The exact next returned documentary lead is
`https://help.polymarket.com/en/collections/17859586-markets`; any later review
must find a correction statement applicable to this same international
Polymarket/A1 NBA player-stat contract. Polymarket US, another sport or generic
oracle language is insufficient. ESPN/DraftKings and Sleeper remain preferred.
No further source request is authorized by this exhausted allowance.

### Offline implementation and actual replay

New **`nba-local-semantic-offer-v2`** preserves existing v1 files/contracts and
original records. It represents the independently verified external canonical
player without fabricating a native provider person ID, and declares selection
identity as `(market ID, outcome label)`. Native IDs/tokens, prices and execution
flags are not universal semantic-completeness requirements. The actual native
token is populated only from the new labeled CLOB witness. Earlier price arrays
remain literal/unassigned; **PRICE_UNAVAILABLE** and a separate price-binding gap
remain. No sportsbook odds, multiplier, probability, EV or compatible parlay leg
is inferred.

Actual computed semantic gaps: **PLAYER_TEAM, PLAYER_OPPONENT, EVENT_VERSION,
SETTLEMENT_STAT_CORRECTIONS**. Source teams establish a matchup, not the player's
affiliation. The source version literal is preserved without becoming a verified
event revision/snapshot. `semantic_status: INCOMPLETE`, `completed_at: null`;
execution, public and ticket admission remain false. The complete price-free,
null-native-ID control is explicitly **synthetic**.

The original contract was observed **11:26:31.749940 UTC**; latest linked knowledge
**12:39:13.542467 UTC**; actual initial v2 normalization **12:50:08.291254 UTC**.
The retained record independently replays **eight originals / 31 bindings**.
Retries recover that same receipt and clock without regeneration; interrupted
persistence finishes missing local artifacts and rejects conflicts. Subsequent
draft validation fixes were verified against the same unchanged record.
No prospective issuance or new historical reconstruction is claimed.

Private originals: `.local-data/keyless-contract-007/originals/` (ten create-only
files). Earlier source-use witnesses copied without requests:
`.local-data/keyless-contract-007/source-use/`. Original package006 remains intact.
Private preview: **`.local-data/keyless-contract-007/preview-v2/standalone.html`**.
This is **local recovery, not verified durable remote raw archival**. Operating
key backup/recovery and authenticated production retention remain separate,
unchanged dependencies; they do not block this offline parser.

The card shows the readable player/matchup/date, canonical/composite/native IDs,
separate clocks, known settlement rules and four explicit semantic gaps. Price,
execution and public admission are separate; all fourteen categories are visible
as scope and the builder remains **NO_ACTION**. Provided-HTML-byte rendering
passed **1440/390/320px**, details expanded, no overflow/errors and zero HTTP.
Root visually reviewed desktop/mobile screenshots. Direct managed `file://`
navigation returned **net::ERR_BLOCKED_BY_ADMINISTRATOR** and stopped without
policy changes. The successful receipt explicitly says
`rendering_mode: PROVIDED_LOCAL_HTML_BYTES`, `file_url_navigation_verified: false`.
This is rendering verification, not a claimed successful file route. The initial
failure is retained under qa-v2; successful private evidence is under qa-v3.

### Files, review and actual commands/results

New software: `multisport_lab/semantic_offer.py`, `gamma_semantic_review.py`,
`web/semantic-offer-review.mjs`, `scripts/render_semantic_offer_review.mjs`,
`tests/test_semantic_offer.py`, `test_gamma_semantic_review.py`,
`tests/fixtures/semantic_offer_v2.json`, `web/tests/semantic-offer-review.test.mjs`
and `semantic-offer-browser.py`. New docs: `docs/OFFER_SEMANTIC_V2.md`,
`KEYLESS_CONTRACT_007.md`. Sanitized evidence: source result007, independent
review, integrated checks and archived prior PR description under `evidence/`.
Context, this handoff and MANIFEST are metadata updates. Actual source bodies,
individual offer facts, private cards and screenshots are not committed.

Independent review reproduced/fixed generic source alias/field-role bypasses,
event-membership/coherence gaps, a generic-correction-word false positive,
query-bearing CLOB route acceptance and Python/JS ASCII/numeric/URL-bound parity.
Known source pointers/transforms are strict; actual settlement quotes bind to
primary market meaning. A lexical policy guard never establishes applicability.
New integrity code uses explicit exceptions under `python -O`.

```bash
python3 -m unittest discover -s tests -p 'test*semantic*.py' -v
python3 -O -m unittest discover -s tests -p 'test*semantic*.py' -v
node --test --test-isolation=none web/tests/semantic-offer-review.test.mjs
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -m multisport_lab.gamma_semantic_review --prior-bundle .local-data/keyless-contract-006/originals --supplement .local-data/keyless-contract-007/originals --output .local-data/keyless-contract-007/preview-v2
node scripts/render_semantic_offer_review.mjs .local-data/keyless-contract-007/preview-v2/contract.json .local-data/keyless-contract-007/preview-v2/standalone.html
python3 -O web/tests/semantic-offer-browser.py .local-data/keyless-contract-007/preview-v2/standalone.html .local-data/keyless-contract-007/qa-v3
python3 -m multisport_lab.publication --build-commit b8347b152e6e0bd07e18cba38d4e4fb93fd2f0d3 --output /tmp/nml-gamma007-public-artifact
node web/tests/site-smoke.mjs /tmp/nml-gamma007-public-artifact
sha256sum --check MANIFEST.sha256
git diff --check
```

Final full Python: **670 tests / 344.352 s, PASS** on the nine frozen software/
fixture pins. All **93 frontend tests** and demo passed. Focused **20 Python
normal / 20 optimized / 7 frontend** passed; independent **14 Python and 7 JS**
negative cases reject, with the synthetic complete price-free control passing.
An earlier full **670 / 378.151 s** passed before the final ASCII-policy/URL guards;
its log is preserved separately, without representing it as final-source proof.
No frozen comparison or full-history diagnostic was run.

Local public artifact build/smoke passed: six historical bundles/six grades,
zero offers/qualified tickets, no selected private source facts/tokens. This is
an offline artifact, not publication/deployment. Receipts:
`evidence/verification/gamma007-independent-review-20261021.json` and
`gamma007-integrated-checks-20261021.json`. Independent raw review SHA256:
**f176fc0a86c5af70573d54ae38a1ff11a64bcced40940e0ec49fca23291efa5b**.
At review all **396 parent tracked files** were byte-identical; only later allowed
handoff/context/manifest metadata changes differ. All v1 software, **37 reviewed
sources, 40 frozen research files and 19 ledger records / 1,817,800 bytes** remain
unchanged. Final exact-head GitHub recovery and required CI are separately
recorded in the PR description after push, not anticipated here.

### Publication, operation and next concrete task

Public main remains **411f904e4f9d577f97ca3a4ae6ba52fdb81ee130**, last verified
Pages **39573648815**, six historical bundles/six historical grades. Genuine
forecasts **0**, published offers **0**, prospective outcomes/grades **0**,
qualified tickets **0**, financial settlements **0**. There is no merge,
deployment, scheduler, activation, trading or comparative evaluation.
PR #10/#12 stay draft, PROS004/S0 inactive. Operating source6777025, frozen
producer/experiments, full-history protocol, expired pilot/PR #8, all categories,
2–6-leg/scope/direction/smaller-ticket/NO_ACTION behavior, NFL and MLB are preserved.

The next source task is the **specific applicable NBA correction rule** and its
venue/product applicability, followed by actual affiliation/version evidence;
keep Gamma partial if unavailable. No more event/price collection should be
substituted for that rule. Public offer admission and durable private raw archival
remain separate. Price-independent statistical-forecast preparation remains
usable under its existing input/activation gates; missing offers/odds introduce
no new forecast requirement. This package does not activate or issue that path.

## October 21 — final identity/selection clarification and remote recovery

This forward documentation checkpoint follows **8b46608dcbab4b9487db6922b6aaf6ab3ddb2a35**;
implementation remains **730f4ea58c7e3c3a08eb44d8d7f33d6f5108d501**. No producer,
parser, original response, frozen receipt or preview was changed by this addendum.
The factual result remains **28 observed / 28 parsed / zero complete contracts**.

The source already explicitly binds YES and NO to their threshold predicates.
A missing token-to-outcome mapping does **not** inherently make a price-free
semantic offer incomplete. A separately versioned adapter could declare the
source selection as `(market ID, outcome label)` and retain the independently
verified canonical player crosswalk, without inventing a native player/token ID.
The existing v1 normalized contract requires provider player and selection IDs,
player team/opponent bindings and an event-version binding; that representation
has not been extended here. Source event teams verify the matchup, but do not
by themselves bind a player to either team. No player affiliation is inferred. Assigning a reported price requires
verified price-to-selection correspondence; an executable token quote additionally
requires token binding. Neither array correspondence is established here.
Restricted/readiness/context flags are preserved; they do not prove permanent
contract absence. None of these facts supplies the still-missing applicable
**NBA statistical correction/regrading rule**. This canonical crosswalk is verified for four selected-subject observations;
the other 24 observations still lack independent player identity enrichment.
The private preview remains partial.

The precise retained next documentation lead is **Get CLOB market info**:
`https://docs.polymarket.com/api-reference/markets/get-clob-market-info`,
registered in the retained official navigation as
`/api-spec/clob-openapi.yaml get /clob-markets/{condition_id}`. Verify its stated
server/auth/response contract before any later data request. The often-assumed
`/markets/{condition_id}` token shape is not established by our retained documents.
This is a next request, **not a request already performed**. The shared 12-GET
allowance remains exhausted. A further bounded investigation must also locate an
official correction/finality rule applicable to this exact NBA market; generic
oracle challenge durations cannot fill that settlement field. No new provider
credentials or private-key decision are required for the local source task.

Independent fresh GitHub clone/readback recovered exact **8b46608d** with all
**394 manifest entries**, seven code pins, four new public receipts and archived
prior PR-description hash verified. All **37 reviewed sources, 40 frozen research
files and 19 original records / 1,817,800 bytes** matched. The checkout was clean;
no actual private raw response, individual offer facts or preview was tracked.
Receipt: `evidence/verification/gamma-final-remote-recovery-20261021.json`, raw SHA256
**47af0cf84ec12f74fea44112fc74eace8dfd6b9b16e46ad2f1076de0f59bf1ee**.
This verifies committed code/evidence recovery, not remote archival of the twelve
private originals. No source requests, new model diagnostics or issuance occurred.

GitHub check **39595640216** was in progress for 8b46608d at this checkpoint;
its actual final result and this documentation head's independent recovery/check
result will be retained in PR #12's concise review description. The previous
near-limit description is preserved byte-for-byte in the committed archive.
Local required checks remain the measured **650 Python / 86 frontend**, demo,
focused normal/optimized checks and six Chromium route/viewport checks below.
Documentation-only verification: manifest coverage/hashes, new receipt seal,
whitespace and exact source-byte preservation. Public deployment remains unchanged.
No activation, scheduler, forecast, grade, public offer, qualified ticket,
financial settlement, merge or deployment is authorized or performed.

## October 21 — actual keyless Gamma source replay and private website preview

**Actual result: 28 player rows observed, 28 parsed, zero complete contracts.**
The private local preview works on desktop/mobile, displaying partial source
observations with explicit gaps. Zero complete normalized offers or public offers
were produced. This is real-source feasibility evidence, not synthetic-only
success or a completed-contract claim.

Branch: `implementation/one-event-paired-pilot`. Implementation source:
**730f4ea58c7e3c3a08eb44d8d7f33d6f5108d501**. Starting local/remote HEAD was
**d0f2da9a21bb0bd712cbe189bf5fe1d0e7b3bb9a**, clean; normal fetches preserved
all work. GitHub run **39588803255** was actually rechecked: completed/success,
exact head d0f2da9a, updated October 21 at **11:10:40 UTC**. This is the prior
head's CI, not an anticipated result for this new implementation. PR #10/#12
remain draft; no landing or activation approval applies. The operating producer
source **6777025deca7c03636f5cb6739cfcc77cb0b5e49** and its bindings remain
unchanged; this separate source-review module is not wired into genuine operation.

### Source decision and actual bounded evidence

The preferred ESPN/Sleeper routes keep their existing scoped source-use gaps.
ESPN004's six nonplayer rows do not imply permanent absence. One alternative,
**Polymarket Gamma API**, was selected under a new narrow published-allowance
interpretation: documented unauthenticated integrations, informational Content
Features and personal use/copy support this bounded API inspection, local original
retention and private preview. No site scraping, bulk/recurring collection,
trading/wallet/account, public raw/offer redistribution or broader production
admission follows. No universal bespoke written consent was required. The earlier
unresolved review remains frozen; this new decision and its exact retained
document hashes were recorded before the first data request.

**Exactly 12/12 additional GETs**, shared by all agents and executed by one owner:
8 data/identity, 4 documentation/schema, **zero redirects/retries/rejections**.
Source requests ran **11:24:44.695528–11:32:18.771983 UTC**, returning
**1,591,978 bytes**; each response stayed below the existing **2 MiB** bound.
No further source request was made after exhaustion. Prior rejected Manifold
requests were not retried. GitHub repository-administration queries and the
loopback browser's static-asset reads are separate from source collection.

The documented NBA listing initially returned futures/roster propositions. A
documented player-stat type filter led to an actual market and linked NBA event:
60 total markets, **28 unique player-stat markets / 14 source name labels**.
Current sample: **PTS 10, REB 10, AST 8**; the other eleven of thirteen+PA are
unobserved here, not permanently unsupported. Recognized returned 3PM/PRA/DD
families without rules parsers now count as observed/unsupported parser cases,
rather than silently disappearing. All fourteen category rows are retained.
One canonical basketball-player identity was independently disambiguated from
Wikidata CC0 entity data; property definitions also verified NBA/ESPN ID meanings.
It appears in four observations. No current roster affiliation was inferred.
Wikidata identity is not substituted for a nonexistent Gamma player ID.

Exact individual source facts, original URLs, rules, prices and raw bytes remain
private/local. The public checkpoint contains structural counts/hashes/clocks:
`evidence/offers/2026-10-21-keyless-contract-006.json`. Full method, actual request
sequence, fourteen-category table and next field-specific task:
`docs/KEYLESS_CONTRACT_006.md`.

### Contract and normalization outcome

The source supplies named-player/stat/threshold predicates, YES/NO labels,
source event/market identity, matchup/start, full-game/overtime meaning, DNP,
postponement/cancellation rules and official NBA box-score source. Supplied
price arrays and bare bid/ask fields remain literal, without sportsbook odds,
pick'em multiplier, model-probability, EV or executable-quote conversion.
Standalone sportsbook status remains **PRICE_UNAVAILABLE**; missing prices alone
are not a complete-contract blocker.

Complete admission is blocked by **specific facts/representation**, not a generic
permission question: native provider person ID is absent; outcome-to-token binding
is not established by retained documentation; exact NBA stat-correction/regrading
meaning remains unspecified. A literal `customLiveness` value is not assigned units
or replaced by the generic documentation's two-hour period. Source context and
executable-status flags are preserved without claiming availability. The local
normalization readiness receipt stages verified facts against the existing
settlement-field contract, with `BLOCKED_INCOMPLETE_CONTRACT`,
`selection_id: null` and `normalized_capture: null`. No fake complete record or
public-admission bypass was used to obtain a card.

### Retention and local website verification

Originals/sidecars/ledger/decision: **`.local-data/keyless-contract-006/originals/`**,
26 create-only files, independently copied and replayed with all twelve hashes
matching. Temporary capture originals also remain in `/tmp/nml-keyless-contract-006/`.
This demonstrates **local recovery, not durable remote raw archival**. No private
encryption key was generated/replaced/required; operating backup/retention remain
separate and unchanged.

Ready preview: **`.local-data/keyless-contract-006/preview-v3/standalone.html`**.
It opens without scripts/server and renders 28 partial cards, readable player and
matchup labels/dates, canonical/source IDs in details, separate source capture,
update and review-generation clocks, literal price arrays, missing-price status,
gaps, all fourteen categories and **NO_ACTION**. Actual source data and screenshots
stay ignored locally. Public app/registries and the builder were not changed.

Real Chromium passed **1440/390/320px**, standalone and module routes: six route/
viewport checks, 28 cards, fourteen categories, accessible source details, visible
gaps and no horizontal overflow. **External browser requests: 0**. Root visually
reviewed desktop/320px screenshots. The optional harness needed loopback socket
permission and corrected a CSS-capitalization check before its passing run;
these initial failures are not represented as product/test passes. Private QA:
`.local-data/keyless-contract-006/qa-v3/browser.receipt.json` and PNGs.

### Source files, checks and review

New code: `multisport_lab/gamma_offer_review.py`,
`scripts/render_local_offer_review.mjs`, `web/local-offer-review.{mjs,css}`,
`tests/test_gamma_offer_review.py`, `web/tests/local-offer-review.test.mjs`,
`web/tests/local_offer_browser_smoke.py`. Documentation/evidence:
`docs/KEYLESS_CONTRACT_006.md`, the source checkpoint above,
`evidence/verification/gamma-local-review-independent-20261021.json`,
and `evidence/verification/pr12-description-before-gamma-006.json`. The latter
preserves the entire prior near-limit PR description and embedded exact-head
evidence before a concise current description replaces it. Context, handoff and
MANIFEST are updated separately after the implementation commit.

```bash
python3 -m unittest discover -s tests -p test_gamma_offer_review.py -v
python3 -O -m unittest discover -s tests -p test_gamma_offer_review.py -v
node --test --test-isolation=none web/tests/local-offer-review.test.mjs
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -m multisport_lab.gamma_offer_review --bundle .local-data/keyless-contract-006/originals --preview .local-data/keyless-contract-006/preview-v3
node scripts/render_local_offer_review.mjs .local-data/keyless-contract-006/preview-v3/review.json .local-data/keyless-contract-006/preview-v3/standalone.html
python3 -O web/tests/local_offer_browser_smoke.py .local-data/keyless-contract-006/preview-v3 --evidence .local-data/keyless-contract-006/qa-v3
sha256sum --check MANIFEST.sha256
git diff --check
```

Focused **8 Python normal / 8 optimized / 8 frontend** passed; all **86 frontend**
tests and demo passed. Initial full local run **649 / 341.141 s** preceded the final
unsupported-family regression and is preserved separately. Final implementation full run: **650 tests / 352.405 s**, PASS. Its exact seven
code/verifier bytes match source730f4ea; integrated receipt:
`evidence/verification/gamma-local-review-integrated-20261021.json`.
The independent reviewer verified all twelve originals, fresh-copy replay,
source flags/arrays, local static readback/public-path rejection, and unchanged
**37 reviewed source/helper paths, 40 frozen research paths, 19 original records /
1,817,800 bytes**. Receipt SHA:
`80134e2fa9775947736efeb318501a2c1810a625edd87b8d7d3e6f2e8242db37`.
Review fixed exact high-precision binary-price bounds, unsupported observed-family
counting and symlink confinement. No statistical experiment or full-history
diagnostic was rerun. New verifiers use explicit integrity exceptions under -O.

### Public facts and next concrete task

Public deployment remains **411f904e4f9d577f97ca3a4ae6ba52fdb81ee130**, last verified
Pages **39573648815**, six historical bundles/six historical statistical grades.
Genuine forecasts **0**, published offers **0**, prospective outcomes **0**,
prospective grades **0**, qualified tickets **0**, financial settlements **0**.
No scheduler, genuine operation, public offer, new grade, merge or deployment.
PR #10/#12 stay draft; PROS004/S0, expired pilot/PR #8, model definitions, frozen
experiments, all categories, scope/direction/2–6-leg policies, NFL and MLB remain
unchanged. Missing offers/odds do not gate independent price-free forecasting;
its existing genuine-input/activation requirements are unchanged.

**Next task:** with a new bounded request allowance, obtain a documented response
explicitly binding outcome labels to token/selection IDs for the selected
condition and an applicable official NBA correction/finality rule for that same
market. If the rule remains unspecified, keep Gamma partial for this contract.
A versioned canonical-name identity crosswalk can preserve verified identity
without forging a native provider ID; it must be reviewed separately. New linked
evidence keeps its own capture clock: never backdate completion into today's
earlier incomplete observation. No provider API key/signup or private-key backup
decision is needed for that source investigation.

## October 21 — bounded credentialless NBA offer feasibility and offline parser

Branch: `implementation/one-event-paired-pilot`; new parser implementation source
**71527c59753f2f1a6c1c42c359048d33165320bc**. Starting local/remote HEAD was
**74a7914ab7499cfb6963e326bf9c3c4543a0c8c0**, clean before this package; a normal
fetch preserved all newer legitimate work and the earlier ChatGPT commits.
This is a forward, independent parser package, not an operating producer revision.
The reviewed operating source remains **6777025deca7c03636f5cb6739cfcc77cb0b5e49**;
no 31-file source binding, clock/window or mathematical law was changed.
PR #12 and its PR #10 base remain draft; PROS004 and S0 remain inactive.

The clarified collection requirement is **free, with no provider API key,
signup, account login, subscription or trial**. The native inspector has no
HTTP client, credential or private-key prerequisite. The operational private
encryption-key backup/recovery decision remains separate and unchanged; it did
not block this source review, retained-byte replay or parser implementation.

### Actual sources and request accounting

- **New sports-data requests: 0.** Replayed retained ESPN OFFER-PILOT-004 originals
  from `/tmp/nml-offer-pilot-004/`, without refreshing their capture clocks.
  The exact inherited NBA `propBets` route for event 401909094 yielded six rows:
  four Team Total Points, two Will There Be Overtime?, zero athletes. Bound
  provider-100 original explicitly names DraftKings. ESPN is the data source;
  provider attribution is response-backed, not inferred from ESPN or ID 100.
- The 4,167-byte offer body SHA is
  `dcee4d4f8fb16617f6ff46e52489165101e02fe1fc532d3a9e2886056e6ccb29`,
  capture completed `2026-10-21T01:39:45.791491Z`. The 160-byte provider body SHA is
  `101448a5e2bf365ae79efff5e7355e8e1193324014386df04b66afa82e974fa2`,
  capture completed `2026-10-21T01:40:19.564083Z`. Their exact metadata and URLs
  remain in the sidecars. Local originals are not claimed remotely archived.
- **Nine official-document HTTP GETs**, including one redirect, reviewed Kalshi
  and Polymarket. Both explicitly document unauthenticated market APIs. Reviewed
  extraction/software/retention restrictions remain unreconciled; no new source
  admitted and no data GET made. Polymarket's US informational Content Features
  allowance is distinguished from trading restrictions. This is not a conclusion
  that all keyless sources are unavailable. ESPN/Sleeper keep their prior scoped
  source-use blockers; Sleeper's fantasy API allowance is not a Picks-feed grant.
- **Six read-only NFL GitHub GETs** pinned main
  `57c84dea3e7211356e04e201e11cd7090e14adaa`, tree and three immutable code blobs.
  No provider request, inherited collector copy, active checkout/session contact,
  workflow or NFL write. Reuse lessons concern HTTP bounds, explicit exceptions,
  provenance and stable IDs; they do not establish NBA access or contracts.
- Separate read-only NML administration queries confirmed PR #10/#12 draft and
  main **411f904e4f9d577f97ca3a4ae6ba52fdb81ee130**. Git fetch/push/readback are
  repository transport, not sports-provider collection.

### Implementation, real replay and full-category distinctions

`multisport_lab/offer_feasibility.py` adds an offline native ESPN original-byte
inspector. It enforces bounded bodies/rows, raw count/hash matching, strict JSON,
NBA event/competition/provider/athlete identities, source/capture/import clocks,
exact `propBets` casing and pagination metadata. A separate matching provider
original is required for a provider name. Original numeric line/price lexemes
avoid float rounding. Unknown subjects, invalid identities and contradictory
thresholds remain diagnoses. Side is never inferred by row order. Missing price
is **PRICE_UNAVAILABLE**, separately from missing contract terms. This inspector
emits partial observations only; existing normalized/offer-only validation still
allows an otherwise complete price-free contract. No quote, EV or admission is
created from an incomplete row.

Actual CLI replay: **0 player observations / 6 nonplayer rows / 0 diagnostics /
0 complete player contracts / 0 usable quotes**, all fourteen player categories
UNOBSERVED_IN_SAMPLE. Earlier 002/003 raw directories and local Sleeper import
report are absent. Historical 003 summary counts remain evidence of observations,
not reproducible individual contracts: ESPN thirteen primary families including
PA, TOV absent; Sleeper 2,472 recognized partial side observations plus 248
unmapped quarter options, TD absent. Native ESPN player handlers are synthetic-
tested only; Total Turnovers is an expected, unobserved alias. No Sleeper TD alias
is invented. Milestone/quarter variants remain unsupported by primary mappings.
Kalshi/Polymarket categories are NOT_INSPECTED_SOURCE_USE_GATE, not sample zeros.
The complete fourteen-category table is in `docs/KEYLESS_PARSER_READINESS.md`.

Files added: `multisport_lab/offer_feasibility.py`,
`tests/test_offer_feasibility.py`, `docs/KEYLESS_PARSER_READINESS.md`,
`docs/KEYLESS_SOURCE_FEASIBILITY.md`, `docs/NFL_KEYLESS_REFERENCE.md`,
`evidence/offers/2026-10-21-keyless-retained-inventory.json`,
`evidence/offers/2026-10-21-keyless-source-use-review.json`,
`evidence/verification/nfl-readonly-keyless-reference-20261021.json`, and
`evidence/verification/keyless-parser-independent-20261021{,-v2}.json`.
`PROJECT_CONTEXT.md`, this handoff and MANIFEST document the clarification/status.
No original research/ledger/protocol/producer/workflow/frontend file changed.

### Commands and actual verification

```bash
python3 -m unittest discover -s tests -p test_offer_feasibility.py -v
python3 -O -m unittest discover -s tests -p test_offer_feasibility.py -v
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
sha256sum --check MANIFEST.sha256
git diff --check
```

The exact four-file actual CLI invocation and existing local report path appear
in `docs/KEYLESS_PARSER_READINESS.md`; report readback passed. It is create-only,
with its actual import clock, not an idempotent recapture command. Independent
replay matched every field except each verifier's actual import clock.
Eleven final focused tests passed normally and under optimized Python. The
initial full run passed 641 tests / 357.620 s before the last missing-subject
classification guard; its measurement is preserved, not relabeled as final.
Final source full run: **642 tests passed / 352.482 s**. The exact parser/test
bytes match source 71527c5; the integrated check receipt is
`evidence/verification/keyless-integrated-checkpoint-20261021.json`.
Frontend **78 tests passed**, demo exit 0, and checksum/whitespace checks passed.
The independent initial receipt and appended v2 receipt preserve both reviewed
source hashes and checks; v2 SHA is
`322406a5a28d0fb1dd460986c0fa66a8862743f003258a25845946e1d8595bcb`.
Eight document originals, three NFL source blobs, 37 reviewed execution/helper
paths and 40 frozen research/diagnostic paths matched their pins. Final subject
classification review distinguishes missing identity from verified nonplayers.
No full-history timing diagnostic or frozen model comparison was rerun.

### Publication, limits and next concrete task

No merge, deployment, scheduler, activation, source admission, genuine issuance,
new outcome/grade or public offer occurred. Last verified public release remains
**411f904e**, Pages run **39573648815**: six historical bundles / six historical
grades; genuine forecasts **0**, published offers **0**, prospective outcomes
**0**, prospective grades **0**, qualified tickets **0**, financial settlements
**0**. Existing scopes, 2–6 legs, three directions, smaller tickets and NO_ACTION
are unchanged. NFL, separate MLB, original expired pilot/PR #8, DEV005 and all
other frozen experiments/receipts are preserved.

Next: resolve one documented public informational API's exact allowance for one
credentialless NBA player-market inspection and local original-byte retention,
separately from public redistribution. Then register a tiny request/byte budget
and inspect one actual player contract plus necessary linked identity/event/rules
references. Required gaps remain a recoverable original **player** row, verified
name/stable IDs/event, exact side/line/period/OT/variant/product and applicable
settlement meaning. No API key or signup is proposed. Odds can remain
PRICE_UNAVAILABLE; neither absent offers nor odds block independent statistical
forecast preparation. Source retention/operational private-key recovery remain
separate future operating dependencies, not prerequisites for this local parser.

Automatic approval review rejected two proposed additional documentation GETs
on its stated request-budget concern. Neither ran; no alternate transport/retry
followed. The task ledger records nine actual documentation GETs and makes no
claim about the uninspected third source.

## October 21 — exact forward source remotely recovered; preparation stays blocked

Implementation source: **6777025deca7c03636f5cb6739cfcc77cb0b5e49**. Branch:
`implementation/one-event-paired-pilot`; PR #12 stays draft, based on unchanged
draft PR #10. This following checkpoint changes documentation/evidence only.
Its eventual Git HEAD does not replace the source pin above. Both e5eb1a2 and
714630dd remain ancestors. Source and mathematical laws are frozen for review,
not approved for operating use.

Independent fresh-Git recovery matched the exact pushed source: MANIFEST covered
367 files, all 37 reviewed source/helper hashes matched, all nine original pilot
files and 19 original records/1,817,800 bytes matched, and all 40 prior frozen
research/protocol/diagnostic paths matched the original 06dbb492 Git objects.
Actual GitHub readback confirms main 411f904e, approved PR #11 merged, PR #10/#12
draft and expired workflow 390126745 disabled. No capture, issuance, key or workflow
mutation was performed by the verifier. Receipt:
`evidence/verification/ops002-forward-exact-source-6777025.json`, 22,623 bytes,
raw SHA256 `7c17635e2fce14e70934307100f4878d43746c3008dbca537ad802f1451f2405`.

Both actual read-only CLI commands at the fixed source returned expected exit 2:

```bash
python3 -m multisport_lab.operational_delivery \
  --source-root . \
  --producer-commit 6777025deca7c03636f5cb6739cfcc77cb0b5e49 \
  --records-branch records/nba-paired-ops-002-20261022

python3 -m multisport_lab.operational_preflight \
  --plan evidence/operational/ops002-plan.json \
  --producer-commit 6777025deca7c03636f5cb6739cfcc77cb0b5e49 \
  --output /tmp/nml-ops002-reviewed-forward-preflight-6777025.json
```

The delivery binding verifies 31 exact files; binding ID
`f0dbf50e0ae1f509b9e4bf17e0e1954b124f08fc201d95ac7776e355222ccca0`.
Status remains BLOCKED_NOT_ACTIVATED with local preparation integrity PASS.
No actual raw/backend/key admission or genuine execution follows. Actual CLI
outputs/clocks and capacity 124 / 4,848,840 are retained in the two new source
preparation/CLI receipts. The preflight output path above already exists in this
workspace; use a distinct path when deliberately recording another read-only
preparation check, preserving its original contents.

Required local 631 Python/78 frontend/demo and focused optimized checks passed;
source/test hashes stayed unchanged. The subsequent metadata-head GitHub check
and exact final HEAD are reported in PR #12 after completion, avoiding a circular
self-referential commit pin. This source's initial automatic software CI may be
superseded by that metadata-only head; no frozen diagnostic is rerun or cancelled.

Public release remains **411f904e4f9d577f97ca3a4ae6ba52fdb81ee130**, Pages
39573648815, verified manifest/hash/live-response UI. Historical 6 bundles/6 grades
are distinct from genuine forecasts 0, published offers 0, prospective outcomes 0,
prospective grades 0, qualified tickets 0 and financial settlements 0. The original
06dbb492 timing does not apply to this new candidate. All blockers, unchanged
windows and next tasks are in the detailed checkpoint below and
`docs/OPS002_ACTIVATION_PACKAGE.md`. No scheduler or activation was installed.

## October 21 — approved website deployed; connected candidate reviewed and corrected

The implementation owner verified a clean local PR #12 branch at fe09956 and
fetched the actual remote. A normal fast-forward preserved both ChatGPT-added
commits **e5eb1a24ee779cdec819bd239ccbc5a9d33e93f7** and
**714630dd2b99e04ac5574d5c56f7cadbd934c126**. No reset, force push, ZIP restore
or duplicate implementation. Current branch remains
`implementation/one-event-paired-pilot`, stacked on unchanged draft PR #10.
The following forward source commit is a new **unapproved operating candidate**;
its exact pin and remote readback are recorded in the subsequent checkpoint.
The older producer 06dbb492 and all of its actual diagnostic results stay frozen.

### Website release: merged and publicly verified

Nick's approval applied only to PR #11 head
**326e354650aef57c3b965711abf071b2fc4205eb**. This Codex executor has a working
GitHub CLI; the separate ChatGPT environment's CLI failure did not apply here.
The canonical PR Completion watcher reported ready at 09:00 UTC with that exact
head, green build, no unresolved threads and a clean merge state. The unchanged
shipped `pr_land.py` planned/rechecked the same all-check policy and merge method;
its confirmed normal protected request was followed by watcher state **merged**.
No alternate/admin/force merge path was used.

Actual merge and served commit: **411f904e4f9d577f97ca3a4ae6ba52fdb81ee130**.
Pages run **39573648815** succeeded: build 09:00:51–09:02:39 UTC,
deploy 09:02:42–09:03:00 UTC. Public manifest 4 snapshot
`e17369539b72b639f3b8675830e79bcf7d67c25e217bcd45f682dcde5df255c9`;
NBA SHA256 `2747629ef1bb9736f0dba4b75f94ea665368bb7b8758e4a31d1b82df6c48ad67`;
display SHA256 `4a18eda1f84889c1133f81a1b78193b92453cd961ff163408f883f90254e9fb8`.
Index and all seven referenced static assets match exact merged Git bytes.
All 19 original records / 1,817,800 bytes are identical to approved head and prior
main; public six forecast bundles and six statistical grades equal originals.

Actual public-byte Chromium rendering passed 1440/390/320 widths: six verified
names, historical matchups/dates, source IDs, separate publication/preparation/
genuine-issuance clocks, clear independent empty states, direct
`#/props/history` and refresh, all 14 categories / 84 PMFs, six grade receipts,
135 builder combinations and empty sport scope with accurate NO_ACTION.
Root visually inspected desktop/mobile History and 320px Builder screenshots.
No model input, probability, source timestamp or historical team was regenerated.

Direct native Chromium TLS failed ERR_CERT_AUTHORITY_INVALID for the environment
proxy. Automatic approval review rejected a persistent CA import because it would
broaden browser trust; no trust change occurred. The safe verification instead
fetched actual same-site public responses with unchanged system TLS validation
and existing proxy, then fulfilled browser requests with those exact verified
bytes. No certificate-ignore flag or TLS bypass. This verifies live-byte UI,
routes/reload and layout, and explicitly does not claim native Chromium TLS
success. Complete 49,528-byte independent receipt:
`evidence/deployment/2026-10-21-pr11-pages.json`; root visual receipt is adjacent.

### Review and forward fixes to the added code

Presence on the remote branch or earlier passing CI was not treated as approval.
Bounded reviewers and the integration owner inspected the added source/admission,
original-byte, encrypted delivery, key and offer paths. Reproduced defects:

- Standalone binding recovery accepted a resealed receipt predating its event and
  source references. It now independently checks their creation-clock ordering.
- A capture manifest copied under a different valid-looking hash filename could
  recover/count twice. Both direct archive recovery and outer delivery now bind
  each actual filename to its original capture identity; invalid originals remain
  preserved and reject recovery rather than being silently removed.
- OpenSSL parsed a first certificate while ignoring appended keys/certificates
  or hidden trailing DER. The shared loader now accepts exactly one standalone
  PEM or DER certificate, preserving valid existing standalone formats. The local
  key helper has the corresponding strict PEM-only check. No real key disclosure
  occurred; all reproductions used synthetic material.

New `operational_key_recovery.py` verifies caller-supplied original and restored
owner-only keys outside Git against the same public certificate and registered
public canary. Distinct inodes, pinned no-follow descriptors, file-stability,
cryptographic suite, public fingerprints, actual clocks and helper source hash
are checked. It emits neither key bytes nor private paths. Local success leaves
backup-origin, hosted-secret, source-admission and genuine-operation flags false.
It creates or installs no operational key. `docs/OPS002_KEY_RECOVERY.md` provides
create-only preparation commands; private keys must never enter chat or Git.

The already implemented four-input normalizer binding, authenticated raw reader,
reference resolver, encrypted prefix-preserving transport and independent public
channels are reused. Review found no further verified admission/offer validator
defect. Consistency with a retained review inventory is not approval authority.
Neither the synthetic offer fixture nor local key test supplies actual evidence.

### Actual checks and resource accounting

Required `python3 -m unittest discover -s tests -v`: **631 tests passed in 345.763s**.
`python3 -m multisport_lab.demo`: passed. Frontend `node --test
--test-isolation=none web/tests/*.test.mjs`: **78 actual tests passed**.
The source/test byte map remained unchanged throughout. Receipt
`ops002-forward-required-checks-20261021.json` records exact commands and log hashes.

Focused normal and optimized checks passed: 43 source-link/delivery/transport;
31 raw/delivery follow-up; final 19 raw tests; 10 local key-recovery tests;
22 admission tests;8 original-text,18 offer and1 encrypted-offer bridge tests;
10 offer frontend subtests. Separate verifier passed 19 targeted optimized checks
and found no further integrity defect. Earlier pre-fix failures and each stage's
actual hashes/results remain in the separate forward review receipts; counts
refer to those actual runs, not additional unique model evidence.

Original nine pilot files, all 19 records and 40 prior research/protocol/old-host
report paths remain byte-identical. No new statistical comparison or hosted
full-history measurement was run. Old producer 06dbb492/run39536525048 retained
its original eight synthetic forecasts, eight timing-eligible and final
T90+289.817868s. That timing does not cover the newer connected components.

The unchanged v4 proposal reserves 124 files / 4,848,840 bytes against 512 files/
33,554,432bytes, including required source links, outcomes/grades/corrections and
bounded metadata. Owner key-recovery evidence fits an existing 16-KiB metadata
slot; no per-forecast receipt or cap increase. Raw reserve remains 44,728,320 bytes /
21 captures under 64 MiB / 128 caps. All 26,645 history rows and probability atoms remain.

### Operating status, exact blockers and next task

Read-only GitHub matching-ref queries found no proposed
`records/nba-paired-ops-002-20261022` branch. Secret metadata queries returned 403;
current secret existence is **UNKNOWN**, not established absent. No key/secret,
branch, native automation or pilot workflow was changed by those queries.
`ops002-owner-readiness-context-20261021.json` records actual query clocks/results.

`docs/OPS002_ACTIVATION_PACKAGE.md` identifies the candidate, fixed event/cohort,
source-use review, key/raw evidence, proposed destination/runner, complete recovery
sequence and outstanding gates. The genuine entrypoint remains disabled and
uninstalled; the existing synthetic diagnostic workflow must not be relabeled a
genuine worker. Source-use remains NO_OPERATIONAL_ADMISSION. An applicable
existing allowance/authorization must cover the exact four input requests,
public-repository encrypted retention and necessary derived facts. Ordinary
owner approval, HTTP200 or encryption does not establish provider rights.

The proposed key arrangement still needs the owner's existing private durable
backup/retrieval choice, actual restore of the original and authenticated trusted
host readback. Recommend an already-used secure-file password manager, otherwise
an existing encrypted offline backup; only name the arrangement. Once source/key
requirements close, review and verify the actual trusted entrypoint/destination
and its overhead at a separately pinned source before separate activation.
No genuine worker, scheduler or activation is installed by this preparation.

Fixed event 401909094 DEN at OKC and cohort 2991350/3133626/3978/3064290 remain.
Activation evidence must be independently recovered **strictly before October 22,
23:40 UTC** (6:40 p.m. CDT); fresh capture/persistence/readback 23:40–23:50 UTC;
generation and all required readback October 23, 00:00–00:05 UTC. The 120/300-second
gates remain. Those windows have not been shifted. If unmet, retain inactive/
actual partial evidence and reserve any later event separately. Original PROS004
remains inactive with its incomplete UTC inventory/first cutoff uncertainty intact.

Actual offer review independently replayed the two surviving ESPN originals
without GETs: six team/overtime markets, zero player contracts; provider 100 is
DraftKings. Earlier Sleeper summaries cannot reconstruct absent originals or
missing period/product/rules/crosswalk. Next offer task: one permitted complete
actual player contract plus its applicable settlement rules and authenticated raw
recovery, then reviewed public admission. Price may remain unavailable; a missing
offer or odds does not block an otherwise admitted statistical forecast cycle.

**Counts:** genuine new forecasts 0; published offers 0; prospective outcomes 0;
prospective statistical grades 0; qualified tickets 0; financial settlements 0.
Public historical bundles 6 and historical statistical grades 6 remain separate.
All 13 requested categories plus PA, sport scopes, 2–6 legs, directions, smaller-ticket
and NO_ACTION behavior are preserved. PR #10 / PR #12 remain draft and unapproved for
landing/activation. NFL, MLB, S0/DEV005, frozen experiments, expired pilot evidence
and disabled workflow 390126745 remain untouched.

## October 21 — connected source committed; exact remote recovery and CI passed

The new implementation source is **`e5eb1a24ee779cdec819bd239ccbc5a9d33e93f7`**
on draft PR #12, `implementation/one-event-paired-pilot`. Its Git tree is
`4949b8bd06926921a18d067df663d7f20a9a7133`, with sole parent
`fe09956ac5708d3e2df65ebb6c833a3fbafdd73d`. This following checkpoint changes only
documentation and verification evidence; it does not replace that source pin or
the separately frozen old diagnostic producer. Resolve the branch HEAD for the
final documentation review commit. Fetch this branch before resuming work from
the older `fe09956` checkpoint; preserve the new legitimate commits.

**GitHub CI [39568982026](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39568982026)
passed for the implementation head.** The job log records **616 Python tests in
339.702s**, **78 frontend tests**, the demo and artifact smoke check passing.
The operating diagnostic and deployment jobs were skipped. This is software CI,
not a new hosted full-history operating/timing measurement or website release.

Independent authenticated GitHub readback verified the complete recursive tree:
**376 entries, comprising 352 blobs and 24 directories**, with every path, mode,
type and object hash equal to the committed local tree. All **24 changed blobs**
were separately downloaded and compared byte-for-byte, by length, Git blob SHA1
and SHA256. Their total was 543,594 bytes. Original 19-record and frozen
nine-source-file preservation was checked against historical local Git objects,
the remote blob identities and the independently retrieved verification receipt.
Unchanged blobs were not unnecessarily downloaded again. This verifies repository
source/evidence recovery; it does **not** demonstrate genuine provider-source or
operating-record recovery.

The read-only delivery preparation now verifies all **31 execution files** against
that exact source commit. Its binding ID is
`f2778e8baf81b28043fd939c1578dcaf920c1e82382a6393bfe907f279b8ca52`;
`VERIFIED_COMMIT` still returns **`BLOCKED_NOT_ACTIVATED`**, expected exit 2.
An exact-source local artifact build and smoke check passed with snapshot
`3a496125703ffc3e0c8e9426225dedbbefc61e412b93f95455b4985f21f405b5`, one sport and
no qualified rows. Neither check establishes a browser deployment or model
accuracy. Machine-readable evidence is
`evidence/verification/ops002-connected-remote-recovery-v1.json`; the earlier
connected-components receipt and all original diagnostic results remain intact.

The remote checkpoint again observed PR #11 open/unmerged at the approved
`326e354650aef57c3b965711abf071b2fc4205eb`, PR #12 open/draft with unchanged PR #10
base `c0a7b4bc3205d723b13d0f70baf66f3806e731ee`, and main
`735a464e9e8718303ef481abf711a8969de56694`. **No merge or deployment occurred.**
The PR Completion helper remains blocked by the missing authenticated GitHub CLI;
Nick's already-given exact-head website approval remains valid. No alternative
merge path was used. Complete that approved release in the existing authenticated
Codex environment, then verify the public names, matchups, clocks, direct History
route and mobile layout. Do not ask for the same approval again if the head is
unchanged.

Remaining operation requirements are unchanged: a permitted source-use basis,
installed private raw/key retention with durable owner-controlled recovery,
verified genuine hosted input/writer operation, and separate reviewed activation.
The offered destination and key-custody procedure are concrete preparation, not
an installed secret, created records branch or armed scheduler. One owner-only
decision remains: identify an existing private durable backup/recovery location
for the encryption key; an already-used secure-file password manager or encrypted
offline backup is recommended. Selecting it does not resolve source admission or
authorize activation. Never send the key in chat.

The separate offer route still needs one permitted actual player contract, rules
and original source bytes. Its synthetic complete `PRICE_UNAVAILABLE` fixture
does not count as a published offer. Statistical forecast publication remains
independent of missing offers or odds. **New genuine forecasts, published offers,
prospective outcomes/grades, qualified tickets and financial settlements are all
zero.** Six historical bundles and six historical grades remain the only public
research records. PROS004 remains inactive; PR #10/#12 remain draft and unapproved;
all 13 categories plus PA, 2–6 legs, directions and `NO_ACTION` remain intact.
NFL, MLB, frozen experiments and the expired pilot were not changed.

## October 21 — authenticated source/delivery connections; website release blocked by local CLI

Nick explicitly approved **only PR #11 at
`326e354650aef57c3b965711abf071b2fc4205eb`** for merge and Pages deployment.
The GitHub readback still shows that exact head, open/non-draft, mergeable/clean,
with successful build **39514677552**. Deployment on that PR check is correctly
skipped. Main remains `735a464e9e8718303ef481abf711a8969de56694`.

**No merge or deployment was performed.** The applied PR Completion skill requires
its shipped guarded watcher/landing helper as the sole merge-state mutation.
The unmodified watcher returned `blocked`, `required command not found: gh`
at 06:37:27 UTC. This environment has no GitHub CLI, standard CLI authentication
configuration or CLI token. The connected GitHub API remains usable for ordinary
PR #12 branch work; it is not used to bypass the landing helper. Nick's approval
remains valid for the unchanged PR #11 head. The existing authenticated Codex
environment can complete the already-approved release after its normal recheck;
do not request the same approval again.

Public browser inspection, recorded at **07:05:40 UTC**, confirms the existing
build `735a464e9e`. The direct `#/props/history` route reports Page unavailable;
History still opens through the Props view and uses `ESPN player <ID>` headings.
It reports 84 category distributions over the six historical bundles, zero
upcoming distributions and zero published offers. The approved readable-name,
direct-History and revised clock/empty-state changes are therefore **not public**.
No new public mobile-layout or asset-hash release verification is claimed.

### PR #12 implementation completed at this checkpoint

Work continues on `implementation/one-event-paired-pilot`, based on unchanged
`fe09956ac5708d3e2df65ebb6c833a3fbafdd73d`. PR #12 and PR #10 remain draft and
unapproved for landing/activation; PROS004 remains inactive.

- `operational_source_links.py` authenticates original encrypted bytes, compares
  exact URL/event/mode/hash/length/clocks, and links the four source responses to
  the exact normalized event and fixed cohort. Recovery repeats normalization
  against those bytes and the explicit dated/season-qualified source inventory.
- `operational_admission.py` resolves five activation and three raw-backend
  references against bounded retained receipts, using no-follow descriptor reads,
  exact payload hashes, role/context checks and final readback. It verifies
  consistency with a review inventory; it does not establish rights or authority.
  Every success remains `REVIEWABLE_CANDIDATE / NOT_ACTIVATED` with authority,
  rights, actual key/host execution and timeliness flags false.
- `operational_delivery.py` includes ledger and encrypted archive in preserved
  checkpoints, authenticates source links/bindings after independent recovery and
  prepares the exact records destination. Its genuine constructor remains hard
  closed. Tests use actual encryption and temporary local bare Git repositories,
  not GitHub-hosted genuine execution. Destination/push-URL changes, archive-only
  replacement and plaintext/invalid-CMS orphan files are rejected before transfer.
- `source_evidence.py`, the offer backend and browser validator now replay exact
  HTML/plain-text RULES quotations from original bytes, with explicit extraction
  version and UTF-8 byte spans. Existing JSON bindings stay compatible. The real
  publication admission registries remain empty.
- One cross-component fixture passes encrypted JSON identity/contract and HTML
  rules through the actual raw reader into a complete synthetic
  `PRICE_UNAVAILABLE` offer. Tampered/missing offer sources reject that offer while
  the separately bound statistical-input and forecast-export path remains usable.

Independent review found and corrected the delivery-destination, partial-archive,
orphan-ciphertext and receipt-path race defects before this checkpoint. No model
law, cutoff, category, original ledger record or frozen experiment was changed.

### Checks and source identity

Required local full suite: **616 Python tests passed in 399.612s**. Frontend:
**78 tests passed**. Demo passed. Focused normal/optimized checks passed for the
source links, admission resolver, encrypted delivery, original-text replay and
offer bridge; existing transport regressions also passed. A final focused
five-test capacity check passed in normal and optimized Python after adding the
explicit final-summary/correction raw reservation during the full-suite run.
Exact-head CI and artifact results are recorded in the following checkpoint.

The read-only delivery CLI returned expected exit **2**,
`BLOCKED_NOT_ACTIVATED`, an explicitly `LOCAL_UNREVIEWED` inventory of **31
execution files**, zero provider requests and zero genuine issuance. The expanded
binding includes new dependencies without changing the old producer's file list.
The subsequent source commit, not the older producer SHA, identifies these new
bytes. The exact implementation and remote readback are recorded below after
publication; no candidate has been reviewed for activation.

All **19 original ledger receipts** and **nine frozen October 20 producer files**
were independently compared through their authentic historical Git objects and
remain byte-identical. Existing experiment/evidence bytes are preserved. The
completed full-history hosted synthetic run **39536525048** and producer
**`06dbb492dda5d0043ec7a3a6c97ce9c46201edc8`** remain untouched. Its eight originals
and T90+289.817868s result describe that old path only. **No additional full-history
hosted measurement was performed.**

### Concrete activation package and remaining requirements

[OPS002_DELIVERY_READINESS.md](docs/OPS002_DELIVERY_READINESS.md) identifies the
fixed event/cohort/plan, original measured producer, new delivery binding,
four exact pregame sources, proposed destination
`records/nba-paired-ops-002-20261022`, local/test execution limits, key custody
procedure and unchanged operating windows. Capacity v4 reserves **124
ledger/metadata files / 4,848,840 bytes**. Separate raw reserve **44,728,320 bytes /
21 captures** includes pregame, offer, final-summary and bounded correction
captures. Original 512-file/32-MiB ledger and 64-MiB raw limits are unchanged.

[OPS002_SOURCE_USE_REVIEW.md](docs/OPS002_SOURCE_USE_REVIEW.md) completes the scoped
official-document review with **NO_OPERATIONAL_ADMISSION**: the reviewed evidence
does not establish the intended fresh ESPN/Sleeper collection, retention and
publication basis. It preserves the existing bounded historical-data acceptance
and the independent approved PR #11 release. No provider-data request or new
source grant was made.

The operational private key/certificate, owner-controlled durable backup,
`NML_OP002_RAW_PRIVATE_KEY` Actions secret and authenticated hosted readback are
**not installed or demonstrated**. The concrete custody/recovery procedure is
prepared; the owner must identify an existing private durable backup and recovery
method. Recommended: an already-used password manager with secure-file storage,
or an existing encrypted offline backup. Never send key material in chat or Git.

Genuine source use, installed key/backend, actual hosted capture/writer validation
and separate exact-source activation remain unresolved. Complete activation must
be independently recovered strictly before **October 22, 23:40 UTC**; capture is
23:40–23:50, generation/final recovery October 23, 00:00–00:05. No scheduler is
armed. The proposal remains inactive if those requirements cannot be met; do not
shift the event or backdate inputs. Any further full-history hosted check must
address a specific documented remaining risk with a bounded scope.

Separately, the first actual offer still needs a permitted complete player
contract, exact applicable settlement rules and recoverable originals. Missing
price may remain explicit; absence of an offer does not block an independently
admitted statistical forecast cycle. There are **0 new genuine forecasts,
0 published offers, 0 prospective outcomes/grades, 0 qualified tickets and
0 financial settlements**. Six historical bundles, six historical grades,
all 13 categories plus PA, 2–6 legs, direction/sport options and `NO_ACTION`
remain. NFL, MLB, PR #8, the expired pilot and frozen comparisons stay untouched.

## October 21 — paired hosted diagnostic and independent recovery complete; genuine operation blocked

The current implementation remains separate draft [PR #12](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/12), branch
`implementation/one-event-paired-pilot`, stacked on unchanged draft PR #10 at
`c0a7b4bc3205d723b13d0f70baf66f3806e731ee`. The exact executed producer is
**`06dbb492dda5d0043ec7a3a6c97ce9c46201edc8`** (source E). This following
checkpoint changes documentation/evidence only; its HEAD must not replace that
producer pin. `evidence/verification/ops002-checkpoint-file-inventory.json`
lists the source-package and checkpoint files. MANIFEST covers their exact bytes.
Earlier observations, failures, source pins and original receipts below remain
unchanged. No activation, scheduler, genuine capture, issuance, merge or deployment
has occurred.

The independent final metadata review found one ambiguous current-source sentence
in PROJECT_CONTEXT.md that still named source C. It now explicitly names E as the
current producer and C as the prior failed source. This documentation correction
changes no executed source, measurement or record. Exact checkpoint commits are
`47e8d34a3b60a5ebc2ad8ed133bae3e652606ec4` plus the following documentation-only
clarification; resolve branch HEAD for the final review commit.

**Software correctness.** Source E GitHub CI run **39536260329** passed; build
03:01:30–03:06:41 UTC, diagnostic/deploy skipped. Required local commands against
the same source passed: `python3 -m unittest discover -s tests -v` **555 tests**
(335.961s); `python3 -O -m unittest discover -s tests -p 'test_pros004*.py' -v`
**175** (120.849s); optimized `test_operational*.py` **63** (25.310s);
optimized `test_operating_diagnostic.py` **5** (24.996s); optimized offer tests
**15** (0.432s); `python3 -m multisport_lab.demo`; and `node --test
--test-isolation=none --test-reporter=spec web/tests/*.test.mjs` **76 actual tests**.
The v3 software receipt retains command/log/source hashes. Independent fresh-Git
exact-source review also passed focused optimized rejection/recovery checks,
MANIFEST, all 27 bound helpers, the frozen nine producer files and all 19 original
ledger receipts. See `ops002-independent-source-review-06dbb492.json`.

**Actual hosted non-issuance diagnostic.** The single registered new measurement
ran as **39536525048**, actual October 21 **03:04:29.208809–03:10:44.443233 UTC**,
with build/deploy skipped. It used the complete 26,645-row retained history,
invented event/rosters and advancing simulated admission clocks. Result:
**PASS_FULL_COHORT_OPERATIONAL_DIAGNOSTIC**, eight retained synthetic originals,
eight timing-eligible after fresh independent recovery, no missing peers,
**zero genuine issuance**. All eight complete joint laws and all 13 requested
categories plus PA replayed exactly. This is timing/recovery software evidence,
not prospective capture, forecasting accuracy, model qualification or a study
comparison.

Input phase took 27.318636s. Cohort including final retention took 284.818275s
from a simulated T90+5 start. Actual final retained proof clock was
**T90+289.817868s**, leaving **10.182132s** under 300; maximum original generation
through required proof was **66.372487s** under 120. Total run wall 375.229280s,
CPU 339.140537s, peak RSS 263,712 KiB. Eleven actual Git transfer operations and
four two-reference callbacks preserved separate original acknowledgments;
`atomic_pair_issuance=false`. One run with this narrow margin does not establish
a delivery guarantee or test actual selected-player capture/raw-key integration.
No further full-history measurement is authorized by this completed one-shot
policy.

The durable branch is `diagnostics/ops002-paired-batch-20261021`, exact head
**`e2d4ef41c3262d4733b8a64223171224b801bb73`**, snapshot
`4218e65a078e104338929f52785de1eb2e61daaa3ae7173f80ab5219b245fcc0`:
30 ledger JSON records / 36 total files / 2,115,350 encoded bytes. Final completion
metadata has 24 entries (10 LOCAL, 9 REMOTE, 5 PROOF_LOCAL). Maximum forecast
32,202 bytes, event pack 6,281, history pack 3,772; all individual ceilings pass.
A separate fresh Git fetch and Python `-O` strict recovery replayed all eight
laws in 40.377s with writer/generation paths disabled. Original 19 receipts are
byte-identical. Independent receipt:
`evidence/verification/ops002-independent-host-recovery-39536525048.json`
(33,694 bytes, raw SHA256
`c025563eb3d0611b3e0733feb7043ada9d2da1b011fe68bf68ffedaecefbe84c`).

The original host report is retained without rewriting at
`evidence/operational/hosted-diagnostic-39536525048.json` (24,666 bytes), raw
SHA256 `1837fd8b6db179189da9c211d6ad6abb21887492b8df3ca1d46967c12acf4dc2`.
Artifact 12318236501 ZIP SHA256
`b3cf565bacb7cad4842345e3d08931f3e6121562be6de6fa87d5fe9204870224`
was recovered through the existing authorized GitHub connector after CLI signed
artifact downloads returned 403. No producer rerun, new service or permission
change was needed. `ops002-paired-hosted-run-recovery.json` retains actual run,
job, artifact and raw-log hashes. The earlier source-C failure (run39533281196,
remote4c3e3eb4, eight retained/seven timely) remains frozen and still recovers its
late original as ineligible under the new verifier.

**Resource limits and readiness.** The exact-source read-only command is:

```bash
python3 -m multisport_lab.operational_preflight \
  --plan evidence/operational/ops002-plan.json \
  --producer-commit 06dbb492dda5d0043ec7a3a6c97ce9c46201edc8 \
  --output /tmp/ops002-reviewed-preflight-v3.json
```

Observed exit 2 `BLOCKED_NOT_ACTIVATED`, local integrity PASS. Its immutable
03:01:18 receipt predates the now-completed host measurement; the checklist
records that dependency as satisfied for this synthetic path only. Planned
maximum **117 files / 4,758,728 bytes**, including existing records, outcomes,
grades, corrections, one offer, eight raw links, completion metadata, seven
16-KiB admissions, one 1-MiB host report and two 64-KiB independent audits,
remains below **512 files / 33,554,432 bytes**. No history truncation, probability
atom removal, repeated full history or cap increase. The separately bounded
private raw archive remains an uninstalled candidate, not durable source evidence.
Full original PROS004-study timing and complete UTC inventory remain unestablished.

**Current actual sources, not fresh operating inputs.** The preparation retains
nine bounded scoreboard/summary/roster/profile GETs for the fixed future event
401909094 DEN at OKC and four predeclared subjects. The two offer GETs retain the
correct inherited ESPN `propBets` route and provider-100 evidence: six team or
overtime markets, zero complete player contracts; provider label DraftKings.
No new source GET was made by either hosted diagnostic. These preparation clocks
are not timely October 22 capture clocks. See fixed-event/cohort/player receipts
and `evidence/offers/2026-10-21-offer-source-followup-v1.json`. Recognized source
restrictions remain unresolved; HTTP 200 and encryption do not grant collection
or redistribution permission. No new actual offers, price/EV claims or tickets.

**Website and public delivery.** Exact-E artifact build, site smoke, and Chromium
1440/390/320 checks passed; manifest5 snapshot
`ca97ca8e3524f21df59b9c56cd8fe486659a44c45d3351577751217e9bb3a57e`.
All web source bytes are unchanged from source C. The preview shows six verified
player names, historical matchups/dates, IDs in details, all 14 categories and
separate ordinary-language empty states with publication/capture/issuance clocks.
Scopes, 2–6 legs, OVER_ONLY/UNDER_ONLY/MIXED and NO_ACTION pass. The separate
main-based website PR #11 remains ready, reviewed, unmerged and undeployed at
`326e354650aef57c3b965711abf071b2fc4205eb`, awaiting its exact-head landing approval.
Last public readback at 02:41:13 UTC still served main
`735a464e9e8718303ef481abf711a8969de56694`, manifest2, six historical bundles,
six statistical grades, zero offers/candidates/tickets and no genuine issuance.
Sport asset SHA256 remains
`22e04b7a68fde0a9a639af9a71512a5a149fd3326e5ee1491a0f5f26f7a46f2b`.
Local artifacts, diagnostic branches and successful CI are not deployments.

A further read-only GitHub preservation check at 03:19:50–03:19:52 UTC confirms
main735a464, PR #8 draft dec5cc9f, PR #9 draft d6801577, PR #10 draft c0a7b4bc,
PR #11 ready/unmerged326e3546 and PR #12 draft at source E. Workflow390126745
remains `disabled_manually`. Exact fields are retained in
`evidence/verification/ops002-final-preservation-20261021.json`. No pilot
workflow, records branch, native task or external project was written.

**Remaining blockers and next concrete work.** Genuine source operation/admission,
installed primary private raw retention with authenticated hosted key/readback,
actual four-input raw linkage, and the reviewed genuine destination/entrypoint
remain unresolved. The current genuine path is hard closed. Close those concrete
dependencies and verify the complete admitted execution path within unchanged
120/300-second gates before asking for separate activation. Reviewed activation
must be independently recovered **strictly before October 22, 23:40 UTC**
(6:40 p.m. CDT); fresh capture/persistence/readback is 23:40–23:50 UTC, generation
and all required persistence/readback October 23 00:00–00:05 UTC. No scheduler is
armed. Preparation bytes cannot substitute for the same fresh input ID. If a
requirement or window is missed, retain inactive/actual partial evidence and use
a new reservation for any later event. Original PROS004 remains inactive/not
started, without shifting its reservation or inventing its unknown first cutoff.

For one verified published offer, obtain a permitted exact player/event/side/line
contract and its actual period/OT, participation/DNP, postponement, tie/push and
correction rules, durably recover original bytes and pin reviewed derived-fact
admission in both validators. Price may stay unavailable for offer-only display;
quotes, value and ticket qualification require additional evidence. Actual new
outcomes/statistical grades remain zero and pending genuine originals plus
verified final evidence. No financial settlement or predictive qualification.
Expired pilot, PR #8, draft PR #10, PR #9/DEV005, K0/S0 and all frozen research
remain untouched. NFL, separate MLB and paused native automation are untouched.

## October 21 — paired-transfer checks complete; new hosted measurement pending

The same isolated PR #12 branch preserves source C and its actual failed host
receipt in checkpoint commit `b014178`. The following source revision changes
only four operating/preflight modules and their four regression files, plus
documentation/evidence. It does not alter a mathematical law, category, input
history, original record, registered window, genuine activation or public site.
Its exact executed staged hashes are retained in
`evidence/verification/ops002-software-checks-v3.json`; a subsequent commit freezes
the new source SHA before independent remote recovery and measurement.

The optional paired checkpoint verifies both same-player R0/K0 originals through
one full strict source check and independently fetched strict snapshot. Separate
immutable acknowledgments truthfully name the same original LOCAL prefix. A real
subsequent final-prefix proof still completes each original separately. Recovery
cross-checks exact references, raw hashes, inputs, producer, common commit/snapshot
and actual operation/readback clocks. An interrupted second witness remains
partial; retries do not regenerate originals or invent atomic success. Every new
write has an actual window/120-second check. All post-write proof/300-second and
input-admission gates remain in place. Genuine execution stays hard closed.

Actual v3 checks, 02:51:51–03:00:22 UTC, passed against unchanged source:
full Python555 tests/335.961s; optimized PROS004175/120.849s;
optimized operating63/25.310s; optimized complete diagnostic5/24.996s;
optimized offer15/0.432s; demo; frontend76 tests. Focused normal/optimized
producer28 and actual temporary-Git transport14 tests also passed. The four-row
driver recovers all eight originals using eleven transfers and four two-reference
callbacks. These are software tests, not the full-history hosted timing result.

Capacity v3 adds two independent 64-KiB audits to the seven small admissions and
full 1-MiB host report: planned maximum117files/4,758,728bytes under the same
512files/32MiB. Earlier capacity and failure receipts remain unchanged. The new
host destination must be `diagnostics/ops002-paired-batch-20261021`, report v2;
the first diagnostic branch must not be reused or replaced. At most one new
full-history non-issuance measurement is registered. Next: freeze/push the source,
independently fetch/check its exact bytes, then execute and retain that measurement.
No new actual forecasts, outcomes, grades, offers or tickets are claimed.

## October 21 — exact-source recovery passes; hosted timing fails

The separate draft is [PR #12](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/12),
branch `implementation/one-event-paired-pilot`, stacked on unchanged draft PR #10
head `c0a7b4bc3205d723b13d0f70baf66f3806e731ee`. Its first exact software source is
**`c535c7851382eb3d7a8701229bc4dd7094086c70`**. Documentation/evidence commits do
not replace this producer pin. The independent source review lists all 81 changed
paths and verifies MANIFEST, all 27 executed helper hashes, the frozen nine
producer files and all 19 original ledger receipts (1,817,800 bytes). No original
probability, timestamp, outcome, grade, protocol or frozen experiment changed.

Required checks on unchanged source passed: `python3 -m unittest discover -s
tests -v` 537 tests/321.300s; optimized `test_pros004*.py` 175/125.795s;
optimized `test_operational*.py` 45/10.557s; optimized offer tests 15/0.444s;
`python3 -m multisport_lab.demo`; frontend `node --test --test-isolation=none
--test-reporter=spec web/tests/*.test.mjs` 76 actual tests. The create-only
`ops002-software-checks-v2.json` pins executed bytes and raw log hashes. The
earlier536-test failure and corrected fixture remain recorded above/below.
Independent fresh-Git source review additionally passed optimized producer 18,
remote 7, driver 5 and focused frontend 22 checks. Source CI 39533018349 passed
build 02:35:22 UTC; diagnostic/deploy skipped. This is software evidence only.

Exactly one source-C diagnostic was dispatched: workflow run **39533281196**,
actual 02:29:23.735386–02:36:20.905863 UTC. Its invented event/rosters and advancing
simulated admission clocks are explicitly non-issuance; all actual elapsed time
is retained. Full 26,645-row history was used without truncation. Result:
**PARTIAL_OR_FAILED_DIAGNOSTIC**, eight synthetic originals retained, seven
timing-eligible after independent restart, no missing original peers, zero
genuine issuance. All eight complete joint laws and all 14 marginal distributions
replay correctly. This is not forecasting accuracy or a prospective study result.

The eighth synthetic original, player 3195/K0, generated 23:03:30.109660–
23:03:39.490178, verified/issued 23:03:41.293746, LOCAL 23:04:22.832813,
REMOTE 23:04:45.859028, PROOF_LOCAL 23:05:10.633119 (simulated clocks). Its
100.523459-second original latency meets 120s but proof completion exceeds
T90+300 by 10.633119s. It survives restart as ineligible; its R0 peer remains
eligible. Retention is not an atomic pair-success claim. Nothing is retimed.

Actual input phase 23.417549s; cohort including final retention 338.647366s
(generation startsT90+5s); final fresh whole-law replay 41.589289s;
total 417.165566s / CPU 358.121491s; peak 238,188KiB. All 19 transfer operations total
300.380874s wall/243.910460s CPU; four paired generation calls 44.329389s wall.
This supports investigating repeated strict validation/transfer work, not a
claim that network latency alone caused failure. No gate or deadline is relaxed.

The exact immutable diagnostic head is
**`4c3e3eb4c0e4cfdaa36f10a84918ccbbd28921ee`**, branch
`diagnostics/ops002-timing-20261021`. Fresh independent Git recovery under
Python `-O` passed all typed/reference/hash checks and eight-law replay in 35.609s.
Snapshot7148c555dfdf6277c09bae355539c1bdecd287fcfa43a8b239a0cf9f2a0c366e
contains 31 ledger records/41 total files/2,123,201 encoded bytes. Original 19
receipt byte comparisons pass. The independent review is
`evidence/verification/ops002-independent-host-recovery-39533281196.json`.

The original host report is retained byte-for-byte at
`evidence/operational/hosted-diagnostic-39533281196.json`, 29,167 bytes,
raw SHA256 `5d6ec82564922760559186e1972d6099c36ee3ae791967ed1832ef5eda2fb8c4`,
payload `16a346bffad5b2a5504a91184fe01ff126547155602df841e6f71e110040ad26`.
Artifact 12316387426 ZIP SHA256 2a2dd0f1f42cd3e488e8569bfb7d03af102fb581da41fd64b908c964e82c2b79
matches GitHub. CLI signed-download redirects returned 403; the existing GitHub
connector recovered the same ZIP. No producer rerun, new service or workflow
change was needed. `ops002-hosted-run-recovery.json` retains actual run/jobs/log
hashes and download/readback details.

The exact-source preflight remains exit 2 `BLOCKED_NOT_ACTIVATED`, local integrity
PASS. Its v2 budget reserves 115files/4,627,656bytes, including one 1-MiB full host
report, under 512 files / 32 MiB. The diagnostic's invented source fixture adds one 20th
baseline record / 4,628 bytes to its own projection; this is not hidden in the real
19-record starting budget. A further allocation will explicitly reserve two
larger independent audit receipts rather than treating them as 16-KiB admissions.
No original capacity receipt is rewritten. Full-study 512-record timing remains
unmeasured and PROS004 remains inactive/not started with unknown complete UTC
inventory/actual first selected cutoff.

The bounded next transport change is registered before a new measurement in
`ops002-paired-checkpoint-diagnostic-policy.json`: one strict fresh snapshot may
verify both exact same-player R0/K0 originals; their separate original completion
clocks, local/remote witnesses, final proof, 120s/300s gates and partial recovery
remain mandatory. The original source-C branch/report is frozen. A new source pin
and distinct `diagnostics/ops002-paired-batch-20261021` destination are required
before at most one new full-history diagnostic. No result is claimed for that
under-implementation change.

Website artifact at exact C built manifest 5 / snapshot 9169f0d3104cccb3b0b6c190560101cab3aa8ffcfac31ca921cc42bcf2c36364;
site-smoke and Chromium 1440/390/320 passed, with root visual inspection. Visitors
to that local artifact see six verified names, historical matchups/dates, IDs in
details, all 14 categories and independent plain-language forecast/offer/ticket
states. Builder scopes,2–6 legs,directions and NO_ACTION remain. SourceC does not
change the separate website PR #11 head 326e354650aef57c3b965711abf071b2fc4205eb.
It is reviewed/ready with checks passed, but exact-head landing approval is still
pending; no merge/deployment occurred. Public readback at 02:41:13 UTC still serves
main 735a464e9e8718303ef481abf711a8969de56694 / manifest 2, six historical bundles and
six grades, zero offers/candidates/tickets and no genuine issuance. Its sport hash
remains 22e04b7a68fde0a9a639af9a71512a5a149fd3326e5ee1491a0f5f26f7a46f2b.

Actual current preparation evidence remains nine bounded event/player GETs and
two separate offer GETs. No preparation byte is a timely future input. The ESPN
offer page has six non-player team/overtime markets, no complete athlete contract;
provider 100 is DraftKings. No permanent-absence inference or invented price/rule.
The next offer task is a permitted exact player contract plus actual settlement
rules, raw retention and reviewed public admission. A price may be unavailable;
that alone does not prevent otherwise admitted offer-only display. EV, quotes and
ticket qualification remain separate and unavailable.

Current preservation receipt re-observes main 735a464, draft PR #8 dec5cc9fa397332244985bea8815bd9a89ea264e,
frozen PR #9 d68015778ab452c94db0385c471de663e830efec, draft PR #10 c0a7b4bc and disabled
workflow 390126745. The expired pilot remains actual late guarded abort,
run 39493005199, zero provider requests/forecasts/no fresh binding. Its late
creation cause remains unestablished; native automation is untouched/last paused.

Next concrete task: finish the separately tested paired-transfer revision, freeze
and independently recover its exact source, then measure the unchanged gates on
the intended host once. Genuine publication also requires permitted sources,
installed primary private raw/key readback, actual four-input linkage, reviewed
genuine destination/entrypoint and explicit independently recovered activation
before October 22, 23:40UTC. No scheduler, capture or genuine issuance is installed.
Actual capture 23:40–23:50UTC and generation October 23, 00:00–00:05UTC cannot be
backdated or replaced. No new actual outcomes/grades exist; future outcomes stay
pending. Financial settlement, product qualification and qualified tickets are
unavailable. NFL/MLB, S0 and all frozen experiments remain untouched.

## October 21 — separate operating package; first integrated check retained

Work continues in the existing repository on isolated branch
`implementation/one-event-paired-pilot`, based on draft PR #10 head
`c0a7b4bc3205d723b13d0f70baf66f3806e731ee`. Main was independently observed as
`735a464e9e8718303ef481abf711a8969de56694`; no branch reset, unrelated worktree
write, merge or deployment occurred. PR #10 remains draft and unchanged.
PR #11 remains independently ready at
`326e354650aef57c3b965711abf071b2fc4205eb`, awaiting its exact-head landing
approval. Its source records and reviewed implementation are untouched.

This source-preparation checkpoint precedes the final producer commit and hosted
measurement. The executed worktree hashes are in the create-only command and
integration receipts; a base SHA is not relabeled as these modified source bytes.
The following completed checkpoint will record the frozen exact new source pin.

The bounded before-edit checkpoint profile found six strict whole-store passes
consuming about 99% of a 31.125-second repeated checkpoint. The after-profile
measured 12.005 seconds with two mandatory strict passes plus scoped fresh exact
local transfer checks. Both use the retained 30-file / 3,680,132-byte full-history
diagnostic state. The receipts distinguish final prefix/layout hardening from the
actually measured source. Eleven new normal/-O transfer tests and existing strict
snapshot/record/remote tests pass. This is transport profiling, not a full eight
original hosted operating pass or a maximum 512-record timing proof.

New separate `NBA-PAIRED-OPS-002` producers preserve unchanged R0/K0 and the
complete 26,645-row history, all 13 categories plus PA, causal cutoffs, complete
joint-law replay and original marginal probabilities. Both laws are preflighted
before a pair starts. Typed event/input/forecast/outcome/grade/correction records,
actual local/remote/post-fsync proof completions, missing peers and finite
completion witnesses preserve late and unacknowledged originals across restart.
Independent verification reproduced and closed 299→301-second,121-second original
latency and input-close delayed-proof admission errors. Unknown/contradictory
known typed records fail even with repaired checksums. Public counts, clocks,
fixed input/cohort, active corrections and missing-peer sets cross-check in
Python and JavaScript. Genuine writes remain unconditional
`NO_REVIEWED_ACTIVATION_INSTALLED`; arbitrary activation dictionaries cannot
enable or qualify forecasts.

The create-only new preparation policy preceded nine bounded manual GETs.
Scoreboard and summary agree on DEN at OKC, ESPN 401909094, start
2026-10-23T01:30Z, version
`698609650c6e8d5cf87e19933d4ae5fc6808aa006a023ef0d91617a5738f0a90`.
Two lowest numeric active roster IDs per team were frozen before forecasts or
outcomes, then independently cross-checked through ESPN athlete profiles:
Alex Caruso 2991350 and Kenrich Williams 3133626 (OKC 25), DeMar DeRozan 3978 and
Aaron Gordon 3064290 (DEN 7). These source facts are not corrected using a familiar
past roster; the routes are not independent upstream providers. Actual request/
observation clocks/hashes remain separate from unknown source update clocks.
These early preparation bodies are not timely future input records or primary
remote raw retention.

The new inactive plan 41b219cb141824131166b0b50a5f08d5942a56bf63c8670a2143b2cad8a57410
requires reviewed activation before October 22, 23:40 UTC; actual capture/input
remote admission 23:40–23:50UTC and generation/verification/persistence
October 23, 00:00–00:05 UTC. Each original remains bounded by 120 seconds. The original
PROS004 reservation is inactive/not started with unknown complete UTC inventory/
actual first cutoff; no midnight assumption, shift, backfill or replacement was
made. It is not reactivated by the new one-game registration.

The offer-only contract is separate from sport-v2's still-empty restricted
offer/candidate/ticket arrays. It permits a missing price only after explicit
player/event/side/line/period/OT/statistical/settlement meanings and source
admission. Actual admission registries are empty. Retained Sleeper partial rows
remain incomplete contracts. Two bounded new ESPN GETs found six non-player
markets (four team totals, two overtime) and independently verified provider 100
as DraftKings; no athlete/detail/rules reference was returned. Absence applies
to that snapshot only. No prices, permission, usable quote, EV or ticket was
invented. Software 15 normal/-O tests, 8 frontend cases and synthetic card browser
checks 1440/390/320 passed; actual source receipts are separate.

Manifest 5 integrates strict independent legacy research/PROS004, verified display,
offer-only and separate paired channels, keeping legacy 1–4 readers and scoped
NO_ACTION behavior. A composite envelope bridge fixes valid mixed-input ledgers
without editing frozen Ledger. Full remote recovery still validates every known
typed lane; publication isolates foreign new-channel semantic failure. Frozen
legacy semantic validation remains global for complete-store integrity.
Focused joint tests preserve six historical bundles/grades/names/all 14 over full
shared-history inputs, separate clocks and 2–6 directions/scopes. They also check
invalid asset paths/hashes, optional metadata failure and independent offer/
research errors. All 19 original receipts remain byte-identical, 1,817,800 bytes.

The encrypted raw archive candidate is bounded and tested under normal/-O with
fresh independent Git-clone decrypt recovery. No operational key, certificate,
secret or backend is installed. Encryption does not establish source rights.
Actual four-input raw linkage, source/retention admission, genuine destination/
entrypoint, hosted complete eight-original timing and exact reviewed activation
remain unmet. Combined capacity v2 reserves 115 files / 4,627,656 bytes including one
complete 1-MiB hosted report, one offer and source links, under unchanged 512-file / 32-MiB
ledger limits. The older initial preflight v1's smaller metadata allocation is
retained and explicitly superseded by v2. Raw archive limits remain separate and
unchanged; no raw provider body is committed or copied to Pages.

First required integrated command, actual 02:10:36–02:15:41 UTC:
`python3 -m unittest discover -s tests -v` ran 536 tests, 535 passed / 1 error. The error
was a display regression fixture reusing a predecessor manifest after intentional
asset pruning, reaching a missing old sport asset before the intended optional
metadata check. Root changed that fixture to use the currently admitted manifest;
the exact targeted test passed in 27.843 seconds. The first log/raw hash and source
map are retained in `evidence/verification/ops002-software-checks-v1.json`.
This was a software-test failure, not altered or corrupted original research.
Final required integrated checks are running against the subsequently held source;
no final PASS or hosted timing is claimed here.

Current public HTTP/readback at 01:59 UTC still served main 735a464, manifest 2,
sport SHA256 22e04b7a68fde0a9a639af9a71512a5a149fd3326e5ee1491a0f5f26f7a46f2b:
six historical bundles, six grades, all 14, 0 offers/candidates/tickets and no
genuine issuance. The site has not deployed these new changes.
The expired pilot remains `ACTUAL_PARTIAL_EXECUTION / LATE_GUARDED_ABORT`,
run 39493005199, PR #8/records dec5cc9fa397332244985bea8815bd9a89ea264e,
provider requests 0 / forecasts 0/no fresh binding. Workflow 390126745 was re-observed
disabled; the native task was not modified. The cause of GitHub's late creation
remains unestablished. No retry, re-enable, dispatch or rebind of that pilot.

Next concrete task: finish held-source software checks, freeze/push the exact
source commit, independently recover it, then dispatch the explicitly guarded
non-issuance full-history operating diagnostic on the intended host. The prepared
Pages workflow diagnostic mode skips build/deploy, adds no cron and enables only
the diagnostic writer. Afterwards retain actual complete/partial results and
update this handoff with the exact source and publication states. No real model
comparison, future forecast/outcome/grade, financial settlement, qualification,
activation or scheduler is created. NFL/MLB, PR #9/DEV005 and all frozen evidence
remain untouched.

## October 20, 23:19 UTC — strict callback proof verified; full cohort still blocked

This checkpoint continues draft PR #10 on
`implementation/pros004-paired-readiness`, preserving main
`735a464e9e8718303ef481abf711a8969de56694` and all newer legitimate pilot records.
Reviewed/executed producer and diagnostic source is exactly
**`5a1b16edf84e0d765e20accc242f00597d0c749c`**. Later evidence/documentation HEAD
must not become a new producer pin. PROS004 and S0 remain inactive; no scheduler,
capture, genuine forecast, aggregate evaluation, merge or deployment was activated.

The only new runtime changes since e469a589 are
`multisport_lab/pros004_records.py` and `pros004_snapshot.py`: full strict typed
verification before a callback creates a private one-operation exact-byte proof.
After it, fresh checksums, canonical decoding, original references/chronology,
correction graph, current clocks, source/root identities, journal and final raw
seals still run. Only duplicate pure semantic validation of identical bytes is
reused. Independent remote recovery remains fully typed. Actual completion is
sampled after proof verification. There is no cached timing/admission result,
new retained record or changed limit. New regressions are in
`tests/test_pros004_records.py` and `tests/test_pros004_snapshot.py`.

Independent focused normal/-O mutation/interruption checks passed. Changed-meaning
receipts with valid checksums, changed parent/claim/journal/inventory/root/source,
proof reuse, backward clocks, delayed post-proof completion and interruption are
rejected. A forecast completing at126s remains retained/unadmitted on restart.
The earlier c305 late-write reproductions, all original receipts and frozen pilot
ledger code remain unchanged.

Actual new non-issuance command:

```bash
python3 -m multisport_lab.pros004_readiness \
  --producer-commit 5a1b16edf84e0d765e20accc242f00597d0c749c \
  --store-root /tmp/nml-pros004-diagnostic-5a1b16edf84e \
  --output evidence/research/pros004-readiness-measurement-v4.json
```

It ran23:02:39.268429–23:10:47.536377 UTC, **PARTIAL_OR_FAILED_TIMING**:
cohort319.840583s exceeds300, input76.774496s, total488.269030s,
peak213,892KiB. Six of eight synthetic originals survive, all local persistence
timely. The sixth (3012/K0) remote readback atT90+303.744002s and post-proof
completion at+304.064700s are late; it remains unadmitted on restart. Only five
have timely remote proof. The final prefix was not fully published, two model
originals are absent, genuine issuance0 and eligible0. This differs from v3's
timely sixth original/unpublished last ACK; neither receipt was rewritten.

All26,645 rows remain; two full-law replays recover26,645 atoms and all14 PMFs
exactly. Actual30files/3,680,132bytes; history1,639,440,event10,972,
claim5,786/8,192,maxforecast31,110/65,536bytes. Transient proof adds no ledger
file/field/line. Full plan remains499+13reserve/512 and24,576,000/33,554,432bytes.
Maximum typed512-record/hosted full-cohort timing remains unverified. Earlier
generic transport/profile results are not substituted for this failed timing run.

Actual current software commands/results, source5a1b16e:

| Command | Observed result |
| --- | --- |
| `python3 -m unittest discover -s tests -v` |442 PASS,195.077s |
| `python3 -O -m unittest discover -s tests -p 'test_pros004*.py' -v` |164 PASS,178.274s |
| `python3 -m multisport_lab.demo` |PASS |
| `node --test --test-isolation=none web/tests/*.test.mjs` |46 PASS |
| `python3 -m multisport_lab.publication --build-commit 5a1b16edf84e0d765e20accc242f00597d0c749c` |PASS, local schema3 artifact |
| `node web/tests/site-smoke.mjs output` |PASS |
| `python3 -O web/tests/pros004_browser_smoke.py` |PASS desktop1440/mobile390, typed pairs/individual grades/scopes/builder; synthetic only |

Independent standalone verification under normal/-O accepts retained strict typed
store bytes but rejects the failed readiness report. Fresh restart confirms
6local-timely/5remote-timely/5timing-complete/0eligible. Independent reconstruction
of the exact during-run fetched prefix matches its original manifest; the
temporary bare remote was already cleaned, so that later review does not claim
another fresh fetch. No missing peer, clock or probability was rewritten.

Actual GitHub idempotent checkpoint/readback using source5a1b16e ran
23:11:46.398539–23:11:56.346523 UTC (9.948s), same diagnostic head
8684aed08382d6be6c7e83ff93ee833888608d55. Zero new records/commits/stored ACKs;
a separate fresh Git object database recovered identical bytes/clocks. It ran
during software tests and is not a worst-case latency benchmark. A separate
clean fresh fetch of source5a1b16e passed MANIFEST, all20 source pins,
nine frozen pilot files, original19records, R0/K0 and protocol checks.

New durable evidence: research `pros004-readiness-measurement-v4.json` and
`pros004-github-idempotent-restart-v4.json`; verification
`pros004-callback-proof-review-v4.json`,
`pros004-diagnostic-readback-review-v4.json`, `pros004-software-checks-v4.json`,
`pros004-browser-and-optimized-integrity-v4.json` and
`pros004-source-remote-recovery-v4.json`. Supporting docs are
`docs/PROS004_COMPLETION.md` and `docs/PROS004_READINESS.md`; MANIFEST is refreshed.
Exact source maps, raw hashes, commands, actual clocks, partial state and the
reviewer's corrected temporary helper typo are retained without overwriting v3.
The13 changed/new Python production/verifier files contain no disappearing
assert nodes; frozen DEV005 verification remains untouched.

Actual exact-source hosted run39513969948 completed success23:21:21 UTC on
5a1b16edf84e0d765e20accc242f00597d0c749c; build succeeded, deploy skipped and
PR #10 remains draft. `pros004-source-ci-v4.json` retains the actual run/jobs,
step clocks and PR state. This is source/software CI, not timely operation.
The final documentation/evidence head receives its own post-push readback/checks.

The latest pilot finding remains **ACTUAL_PARTIAL_EXECUTION / LATE_GUARDED_ABORT**:
run39493005199, PR #8/records dec5cc9fa397332244985bea8815bd9a89ea264e,
provider requests0/forecasts0/no fresh binding; workflow390126745 observed
disabled, native task paused. Current read-only queries reconfirmed those heads
and workflow state. Why GitHub created that run late remains unestablished.
No dispatch, retry, re-enable, rebind or original-pilot write occurred here.

Actual first selected T90 is still **unknown**: complete admitted UTC-date
inventory/count proof is missing. The earliest theoretical22:30 UTC bound has
passed, which does not prove the actual first cutoff passed; candidate midnight
is not a safe deadline. Retain this reservation inactive/not started. No shift,
backfill or replacement is permitted; any later window needs a separate
reservation if timely original activation cannot be established.

Next concrete task: resolve complete permitted UTC inventory/actual first cutoff
and operating-source admission, and investigate typed-checkpoint latency without
changing the laws or deadlines. Private primary raw outcome retention/full budget,
reviewed genuine entrypoint/destination, maximum typed/hosted timing and exact
remotely recovered activation evidence also remain unmet. Genuine writes stay
hard-disabled. The separately isolated website readability work is draft PR #11;
its manifest4 must be explicitly integrated with this branch's manifest3 before
both can land. Website implementation is not deployed. NFL/MLB, PR #9/DEV005,
all frozen experiments and original19records remain unchanged.


## October 20, 21:00 UTC — exact remote checkpoint and GitHub checks verified

Exact integrated checkpoint: **61d4032c759813a8818f8b8b3a9c9619d0e63e77**,
independently fetched into a fresh Git object database, clean with MANIFEST PASS.
All 20 diagnostic/producer source pins still match 71329d184f3857c9e75ee6cf12bbe841c6e4cccb;
all nine frozen pilot files, original 19 raw records, protocol, laws, runbook and
workflow bytes match. Independent receipt:
`evidence/verification/pros004-final-head-recovery-v3.json`, raw SHA256
**f0960e9575e62ca6bd70b5031a44eacbb5984361aec3efec8782077b8df1b681**.
It also records the newly advanced PR #8/records head dec5cc9f and keeps the older
observations separate. Main 735a464 and PR #9 d680157 remain unchanged; PR #10 is draft.

Actual GitHub workflow **39496046715**, event pull_request, exact head 61d4032c,
created 20:54:59, completed success 20:59:10 UTC. Build job 118881239910 succeeded;
deploy job 118883201934 was **skipped**. Exact queries/responses/clocks/hashes and
PR draft status are retained in
`evidence/verification/pros004-checkpoint-a-ci-v3.json`. Local 434/156/46 and browser
results below are separate from this hosted build and from actual pilot execution.
`gh pr edit` hit the old CLI's deprecated projectCards GraphQL query; the same
reviewable title/body update succeeded through structured REST PATCH, retaining
draft status. No merge or deployment occurred.

This following documentation/evidence-only checkpoint adds the newly observed
late pilot facts, independent exact-head receipt and hosted check receipt, then
refreshes MANIFEST. It changes no runtime/source pin, original record, model,
probability, timing gate, workflow or schedule. Its eventual exact HEAD and final
GitHub check/readback status are reported in PR #10 and the final session report.

## October 20, 20:55–20:59 UTC — late pilot execution became visible; guarded abort recovered

**Current pilot classification: ACTUAL_PARTIAL_EXECUTION / LATE_GUARDED_ABORT.**
This supersedes the earlier no-observed-run classification with a new dated
checkpoint; the 19:35 and 20:30 observations remain unchanged and were accurate
before this run was visible. This session performed read-only inspection/recovery.
It did not dispatch, retry, re-enable, capture, issue, rebind or mutate the pilot.

Actual GitHub scheduled run **39493005199**, attempt 1, default main
**735a464e9e8718303ef481abf711a8969de56694**, was created/started
**20:33:35 UTC** and completed failure **20:36:37 UTC**. Its actual runner report
starts 20:34:24.536822 and ends 20:34:33.119840 UTC: **EXPIRED_INCOMPLETE**, exit 1,
issuance window expired; no source capture, **provider requests 0, forecasts 0,
fresh input/binding absent, selected retained forecasts 0, all four subjects missing**.
The guard ran after both 17:20–17:30 capture and 17:30–17:35 generation windows.
Logs establish that guarded abort; **why GitHub created the run late is still
NOT_ESTABLISHED**. No source/access failure is inferred.

The legitimate bot records branch/draft PR #8 is now
**dec5cc9fa397332244985bea8815bd9a89ea264e**, authored 20:35:49 UTC.
It retains the original cycle/producer 58530309cf384425e15f02fd9fa980899a4dc0bc,
claim, factual failure report and draft-PR publication result. An independent
fresh clone at `/tmp/nml-pilot-current-dec5cc9f` is clean before/after documented
read-only `python3 -m multisport_lab.manual_cycle recover --plan
 evidence/cycles/2026-10-20-nba-401909088-plan.json`: exit0, closed/NOT_READY,
null input, no forecasts, no pending grades, all four missing, provider 0/generation 0.
All **19 original ledger records / 1,817,800 bytes** match the original frozen plan;
there is no fresh binding, capture/generation intent or new forecast record.
The original local protected worktree remains untouched; its older local HEAD
must not be reset over this newer remote work.

`PUBLICATION_VERIFIED` here means the factual records/draft PR #8 checkpoint was
updated and verified, **not** completed forecasting or GitHub Pages deployment.
Current workflow 390126745 is independently observed **disabled_manually**,
updated 20:33:43 UTC; its source YAML and nine producer files remain unchanged.
Native automation was last observed paused and was not touched. No outcome should
be graded for a nonexistent original forecast; the six historical grades stay frozen.

Evidence: `evidence/cycles/2026-10-20-pilot-late-observation.json`, 34,634 bytes,
raw SHA256 **be524327d6b0abd649239291e642e7e0bbfa06e5353834d2d1239d04367d6203**.
It binds actual API/job/log-archive evidence, exact executor report agreement,
new isolated checkout/raw record inventory and read-only recovery output. The
older audit and 20:30 follow-up receipts remain unchanged. Pilot operational
execution is now observed, but **genuine issuance remains 0**, no fresh input was
captured, no new real grades/financial settlement/tickets/deployment occurred.

PROS004 remains inactive and draft PR #10 remains separate. Its integrated package
checkpoint **61d4032c759813a8818f8b8b3a9c9619d0e63e77** contains the fixed
producer source pin **71329d184f3857c9e75ee6cf12bbe841c6e4cccb**, final local
434/156/46 checks and browser correction, preserved failed 312.366-second timing
receipt and actual diagnostic readback. Main 735a464 and PR #9/DEV005 remain unchanged.
This later pilot evidence does not activate, shift or backfill PROS004. Remaining
source-completeness/private-retention/operating-admission/latency dependencies and
next concrete optimization task are unchanged from the software checkpoint below.


## October 20, 20:51 UTC — final local checks and independently checked partial recovery

This completes the local correction package on draft [PR #10](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/10).
Producer/driver source stays **71329d184f3857c9e75ee6cf12bbe841c6e4cccb**;
Python/frontend test revision is **80f17e12d78406f8ac38d7b319ac2e051ecccf59**.
The subsequent browser-test-only correction waits for destination headings after
hash navigation; no UI, fixture, model, input, frozen pilot or source pin changed.
Final remote-head/check-run evidence is recorded after pushing this checkpoint.
No activation, scheduler, genuine issuance, merge or deployment is requested.

Commands and actual results:

| Command | Observed result |
| --- | --- |
| `python3 -m unittest discover -s tests -v` | **434 PASS**, 216.286s |
| `python3 -O -m unittest discover -s tests -p 'test_pros004*.py' -v` | **156 PASS**, 214.149s |
| `node --test --test-isolation=none web/tests/*.test.mjs` | **46 PASS** |
| `python3 -m multisport_lab.demo` | PASS |
| `python3 -m multisport_lab.publication --build-commit 80f17e12d78406f8ac38d7b319ac2e051ecccf59` | PASS; local schema3 artifact |
| `node web/tests/site-smoke.mjs output` | PASS; relative assets and strict hash/schema readback |
| `python3 -O web/tests/pros004_browser_smoke.py` | PASS twice after test-only route wait; desktop1440/mobile390, paired all14/PA, individual DNP, no reserved aggregate, scopes, 2–6/all directions/NO_ACTION |
| `node /tmp/nml-pros004-artifact-inventory-v3.mjs` | PASS;13 local artifact files hashed,6 unchanged historical bundles/grades with all14; actual PROS004 records0; accurate unavailable Upcoming reasons |

The initial browser invocation failed because it inspected the previous Props DOM
before asynchronous Performance navigation finished. Its failed receipt/log is
retained, not overwritten. The follow-up final software receipt links all six
unchanged passing checks and the successful optimized browser retry, including
exact verifier hash. New PROS004/verifier/browser Python has zero disappearing
assert nodes. This establishes software behavior, not predictive quality.

Independent normal/optimized verification accepts the partial store's byte/hash/
reference/typed semantics, rejects its failed report as readiness, and confirms
late recovery creates nothing. Precise local-versus-remote clarification: all six
originals have timely local/original-remote proof; the independently reconstructed
last fetched prefix proves only five, missing the final1,399-byte ACK entry.
The sixth original's embedded remote readback completed at T90+291.127777s,
post-verification completion+296.424543s, journal observation+296.638528s: it is
**timely**, not a late original. Later bookkeeping/window check prevents model7.
The diagnostic driver performed the actual fresh Git fetch; the separate reviewer
reconstructed its exact prefix after that temporary bare remote was cleaned and
does not claim an additional fresh remote fetch. No missing peer is regenerated.

Actual GitHub idempotent restart used the new source against the retained writer:

```bash
PYTHONPATH=. python3 /tmp/nml-pros004-github-restart-probe.py \
  71329d184f3857c9e75ee6cf12bbe841c6e4cccb \
  evidence/research/pros004-github-idempotent-restart-v3.json
python3 -m multisport_lab.pros004_load_diagnostic \
  --output evidence/research/pros004-transport-load-20261020-v2.json \
  --work-root /tmp/nml-pros004-generic-load-71329d18
```

GitHub restart/readback **12.123s**, same diagnostic head
**8684aed08382d6be6c7e83ff93ee833888608d55**,21 files/1,820,865 bytes;
**zero new records, commits or stored acknowledgments**. Every original byte and
clock survived. Generic local-bare-Git load:499 explicitly synthetic receipts /
25,165,824 bytes,7.435s checkpoint,8.810s total. This excludes typed study/model
execution and hosted worst-case latency. The actual full-history typed result
remains **PARTIAL_OR_FAILED_TIMING**,312.366s against300s; no old passing/fixed-clock
result replaces it. Complete allocation stays499+13/512,24,576,000/33,554,432 bytes.

Durable evidence under `evidence/verification/`: `pros004-software-checks-v3.json`
(initial mixed result), `pros004-software-checks-v3-final.json`,
`pros004-local-artifact-v3.json`, `pros004-independent-review-v3.json`.
New research receipts are `pros004-readiness-measurement-v3.json`,
`pros004-transport-load-20261020-v2.json`, and
`pros004-github-idempotent-restart-v3.json`. Prior v1/v2 receipts remain unchanged.
Exact source/file inventories and commands are bound in these receipts, source
commit71329d1, test commit80f17e1 and the final manifest. The additional changed
browser file is `web/tests/pros004_browser_smoke.py`; no runtime source changed
since the timing pin. Detailed contracts/checklist: `docs/PROS004_COMPLETION.md`,
`docs/PROS004_PUBLIC_EXPORT.md`, `docs/PROS004_READINESS.md`.

Operational pilot finding remains **MISSED_OR_UNOBSERVED_EXECUTION**, cause
**NOT_ESTABLISHED**, as of the20:30 read-only follow-up. Original PR8/records,
workflow/producer, paused native task, PR9/DEV005 and NFL/MLB boundaries remain
preserved. Three earlier permitted metadata GETs did not establish complete UTC
inventory; actual firstT90 is **unknown**. The theoretical earliest22:30UTC /
17:30CDT and conditional midnight candidate are not interchangeable deadlines.

Remaining activation dependencies: cohort and maximum typed/hosted timing;
complete permitted UTC inventory/actual cutoff and source operational admission;
private primary raw outcome retention/full budget/outcome linkage; reviewed genuine
entrypoint final-admission-publication proof and destination; exact reviewed remote
activation evidence. The original reservation stays inactive and will not move or
backfill. If its actual first cutoff passes, any later study needs a new reservation.

**Next concrete action:** review this inactive draft, then a bounded optimization
of repeated strict history/prefix verification with a new exact source pin and
new non-issuance timing receipt. Separately resolve source completeness and private
retention before any genuine activation review. Genuine issuance0, new real
statistical grades0, comparative study evaluations0, financial settlements0,
qualified tickets0, deployments0. Existing six historical bundles/grades remain
historical research; synthetic diagnostic outputs are not public prospective picks.


## October 20, 20:41 UTC — v3 input admission recovered; cohort timing still blocked

Producer/driver source pin: `71329d184f3857c9e75ee6cf12bbe841c6e4cccb`.
Current local test revision: `80f17e12d78406f8ac38d7b319ac2e051ecccf59`
(test-only unused-date correction and manifest). Same PR #10 branch/worktree;
main `735a464e9e8718303ef481abf711a8969de56694`, pilot records/draft PR #8
`df446eee302fd6662ef82184e2c733f5d6e2d2dd` unchanged. PR #10 stays draft;
PROS004/S0 remain inactive. No source pin follows later documentation HEAD.

Producer/binding v3 retains the original input-finalization proof inside the
existing event-claim-v2 slot. Capture-phase claim local persistence, original
remote acknowledgment and final prefix publication finish before selection close.
Independent restart recovers the exact claim/proof without a temporary report.
Originals under v1/v2 remain readable and are not promoted to the new policy.
Truthful schema inventories now distinguish v1/v2 claims; only capacity groups
combine their shared allocation. No new ledger slot or limit increase was added.

Actual non-issuance diagnostic, **20:33:05.889159–20:41:04.450416 UTC**:

```bash
python3 -m multisport_lab.pros004_readiness \
  --output evidence/research/pros004-readiness-measurement-v3.json \
  --store-root /tmp/nml-pros004-diagnostic-71329d184f38 \
  --producer-commit 71329d184f3857c9e75ee6cf12bbe841c6e4cccb
```

**PARTIAL_OR_FAILED_TIMING**, total 478.562s; input persistence/checkpoint/finalization
85.530s; cohort generation/verification/persistence 312.366s, exceeding 300s.
Six originals survive. All six have timely local/original remote-operation
proof in the retained local journal, but fresh remote recovery has only five
complete proofs because its last acknowledgment entry was not published. Zero
are comparison-eligible; two planned model originals remain absent. The next
model is not generated after the window. The final original acknowledgment prefix
was not fully published; exact full remote recovery is false. Fresh local-bare-Git
fetch retains six originals and their original probabilities/clocks, explicitly
unacknowledged state, and the original durable input claim. The sixth original itself is timely; its missing published acknowledgment
must not be described as a late original. No partial state is replaced or
relabeled as successful issuance.

All 26,645 rows / 1,231 events / 14,720,351 normalized bytes were used, unchanged
panel SHA-256 `489b7148db26cc68e3096cacc1c6960d2b7652d0a82755c215efbd6a96876c8c`; zero rows dropped. Each model's replay recovers 26,645 atoms
and all 14 PMFs exactly, with no outcomes or comparison score. Measured local
state 30 files / 3,680,132 bytes; fetched prefix 3,678,733 bytes. History 1,639,440;
event 10,972; claim 5,786; maximum forecast 31,110; journal 18 entries / 18,457 bytes.
Peak RSS 212,000 KiB. Actual first T90 remains unknown; earliest theoretical 22:30 UTC
is distinct from conditional midnight. No genuine prospective input capture or issuance followed.

Changed source/contracts: `multisport_lab/pros004_{producer,records,readiness,
snapshot,publication}.py`, `scripts/verify_pros004_readiness.py`, matching
producer/records/readiness/snapshot/verifier/publication tests, `web/pros004.mjs`
and its fixtures/tests; completion/public/readiness/decision documents. Exact
22-file source commit inventory: `git show --stat 71329d1`; test-only correction:
`git show --stat 80f17e1`. The 20:30 read-only pilot follow-up remains
MISSED_OR_UNOBSERVED_EXECUTION / cause NOT_ESTABLISHED, schedule filters 0;
its dated evidence and earlier full audit are preserved separately.

Independent review confirms original-claim remote durability differs from final
acknowledgment-prefix publication. The complete diagnostic driver/report enforces
both. The direct paired API does not establish the complete operating phase from
claim timing alone; admission of a genuine entrypoint must require independently
recovered original finalization evidence or a reviewed equivalent. All genuine
paths are hard-disabled. Private raw primary retention, source completeness and
operation admission, exact activation/readback and maximum typed/hosted timing
remain dependencies. The fixed reservation is not shifted or backfilled.

Next concrete work is in progress: final stable-source normal/optimized/frontend
checks, idempotent actual-GitHub diagnostic restart and independent strict review.
The failed v2 and new partial v3 receipts remain immutable. Software tests,
operational execution, genuine issuance, statistical evaluation and deployment
are distinct: this checkpoint has no genuine forecasts, new real grades,
comparative study result, financial settlement, qualified ticket or deployment.

## October 20, 20:07 UTC — completion fixes verified; full-history timing failed safely

Exact implementation source commit: `c18809f2fc7752d8f48c4749024623f5f4d73eb6`
on `implementation/pros004-paired-readiness`, draft PR #10. Source bindings cover
19 producer dependencies and the diagnostic adds its driver as the 20th pin.
Independent fresh GitHub recovery verified those exact bytes, all nine frozen
pilot files, unchanged R0/K0 laws/protocol and all original 19 receipts. Main
remains `735a464e9e8718303ef481abf711a8969de56694`; the pilot records branch/PR #8
remain `df446eee302fd6662ef82184e2c733f5d6e2d2dd`. PROS004/S0 remain inactive.

The persistence fixes preserve pre-write `received_at`, observe actual post-write
completion, require exact structured remote readback, publish the final original
ACK prefix, and distinguish timing, evidence publication and comparison admission.
Missing generation requires the original strict input-finalization report; its
genuine durable operating-state admission remains unresolved. Typed recovery now
validates every supported contract and relationship. Explicit integrity exceptions
survive optimized Python. The 20-case normal/optimized old/new reproduction receipt
preserves both reviewed c305 defects and the fixed behavior.

Actual final software commands at this source: `python3 -m unittest discover -s
tests -v` **416 PASS / 152.963s**; `python3 -O -m unittest discover -s tests -p
"test_pros004*.py" -v` **138 PASS / 127.721s**; `node --test
--test-isolation=none web/tests/*.test.mjs` **45 PASS**; `python3 -m
multisport_lab.demo` PASS. Earlier source-drift stops during coordinated editing
remain recorded separately. They were followed by these stable-source passes.

Actual GitHub diagnostic writer/readback succeeded at
`8684aed08382d6be6c7e83ff93ee833888608d55` on
`diagnostics/pros004-checkpoint-20261020`: **21 files (20 ledger + 1 journal),
1,820,865 bytes, 25.387s total**, with actual UTC clocks and fresh independent
fetches. The only new record is explicitly synthetic transport status, not an
actual study selection failure. All 19 original receipts remain byte-identical.
No provider request, forecast generation, activation or pilot mutation was involved.

The separate generic high-entropy load retained **499 synthetic receipts /
25,165,824 bytes**, local bare-Git push/fresh-fetch **5.763s**, total **6.666s**.
It verifies transport load, not full typed-study execution or GitHub latency.
The complete conservative study allocation remains **499 + 13 slots / 512**,
**24,576,000 bytes**, under unchanged 32-MiB limits. One 2-MiB journal replaces
one existing metadata slot; no per-forecast record or probability truncation.

The complete retained 26,645-row path ran with explicitly advancing synthetic
clocks and actual local Git checkpoints:

```bash
python3 -m multisport_lab.pros004_readiness \
  --output evidence/research/pros004-readiness-measurement-v2.json \
  --store-root /tmp/nml-pros004-diagnostic-c188 \
  --producer-commit c18809f2fc7752d8f48c4749024623f5f4d73eb6
```

**PARTIAL_OR_FAILED_TIMING**, actual 19:59:09.051962–20:07:01.835522 UTC.
Cohort generation/verification/persistence took **339.438s**; five model generations
used only **29.745s**. Required checkpoint completion crossed the 300-second gate.
Five original diagnostic forecasts survive, four have complete timely local/remote
original-completion proof, and **zero are comparison-eligible**. Three model peers remain
missing. The last ACK journal entry was not published after failure, so exact full
remote-prefix recovery is false; this is not a complete paired cycle. The fetched
prefix/readback retained five originals and explicit missing/unacknowledged state.
Two integrity replays recovered every **26,645** joint atom and all **14** original
category PMFs exactly; no outcomes or comparative scores were used. Local state is
29 files / **3,645,510 bytes**, fetched prefix 3,644,111 bytes, peak RSS **185,396 KiB**.
The create-only failed receipt is preserved unchanged, not replaced by old v1 timing.

Research UI/export implementation and synthetic desktop/mobile checks passed;
no website deployment occurred. No genuine prospective issuance, new real outcome
grading, reserved comparative evaluation, financial settlement or qualified ticket
was produced. Six historical forecast bundles/grades remain their original lane.

Evidence: `evidence/research/pros004-readiness-measurement-v2.json`,
`pros004-transport-load-20261020-v1.json`,
`pros004-actual-github-checkpoint-20261020-v2.json`,
`evidence/verification/pros004-software-checks-v2.json`,
`pros004-independent-review-v2.json`, and the dated completion reproduction.
Detailed new contracts are `docs/PROS004_COMPLETION.md` and
`docs/PROS004_PUBLIC_EXPORT.md`; source files/commands are recoverable from
`git show --stat c18809f2` and the receipts' exact source inventories.

Remaining activation dependencies: complete permitted first UTC-date inventory
(actual first T90 still unknown), source operational admission, private primary raw
outcome retention/permission/full raw budget/linkage, reviewed durable operating
phase-report admission, exact remotely recovered activation evidence, full typed
late-study/hosted timing and sufficient cohort latency. The original reservation
stays inactive and will not shift/backfill if its actual cutoff passes.

Next concrete task already in progress: one bounded content-verified validation
optimization, retaining all independent byte/hash/reference and typed checks,
followed by a new exact source pin and separately named non-issuance timing receipt.
R0/K0 mathematics, gates, capacities and all frozen experiments remain unchanged.

## October 20, 19:29–19:40 UTC — expired pilot audit and PR #10 corrections

This is a new checkpoint; earlier operating observations below remain unchanged.
Review starting point and remote PR #10 head are
`c305a6360c175413b5871170bcb23a1b7f7820ee` on
`implementation/pros004-paired-readiness`. Initial tree was clean; local/remote
branch matched and main remains `735a464e9e8718303ef481abf711a8969de56694`.
PR #10 remains draft. The current package authorizes fixes and inactive operating
preparation, not PROS004 activation, scheduling, genuine issuance, merge or deploy.

**Expired pilot: MISSED_OR_UNOBSERVED_EXECUTION; cause NOT_ESTABLISHED.** Fresh
read-only observations through **19:35:30 UTC** found 72 repository runs and
18 runs for workflow 390126745, with zero schedule-event runs in both inventories.
All 18 workflow runs were earlier PR setup activity; metadata/jobs and six actual
job-log archives were inspected. No execution log establishes a reason for the
unobserved scheduled run. Workflow metadata is still active, with its original
default-branch YAML; that state does not prove execution.

An independent records-branch clone remains clean at
`df446eee302fd6662ef82184e2c733f5d6e2d2dd`; PR #8 is still draft at that exact
head. All **19 original ledger records / 1,817,800 bytes** match the frozen plan.
No execution claim, capture/generation intent, fresh binding or execution report
was observed. The documented read-only `manual_cycle recover` returned closed
window / NOT_READY, no bound input, zero retained selected forecasts and all four
subjects missing. It made zero provider requests and generated zero forecasts.
The native task was observed disabled with no next run at 19:34:17–18 UTC and was
not changed. No dispatch, rerun, workflow-state write, capture, issue or rebind was
performed. Original pilot deadlines/identities and all earlier evidence survive.

Exact queries, response hashes, clocks, inventories and recovery output are in
`evidence/cycles/2026-10-20-pilot-operational-recovery.json` and
`docs/PILOT_OPERATIONAL_DIAGNOSIS.md`. The evidence receipt raw SHA-256 is
`1f0b6a609c3ad057e275c5ada6ffb43a90b134d2818bda7d77fb646925d4a760`.

Separately authorized current metadata inspection made exactly three bounded
ESPN scoreboard requests at **19:32:07.895099–19:32:08.968371 UTC**, receiving
HTTP 200 / 204,880 bytes, with 3/11/2 events in the adjacent routes. Six observed
events start on UTC October 21. All responses lack the registered pagination/count
proof; `UNKNOWN_SCHEDULE_COMPLETENESS` remains a blocker. The actual first T90 is
**unknown**. Candidate 401909090 would have T90 October 21 00:00 UTC if first and
unchanged, which is conditional rather than deadline proof. The theoretical
earliest October 20 22:30 UTC / 17:30 CDT is distinct. No selected-player capture,
model run or forecast followed. Safe evidence is in
`evidence/data/2026-10-20-pros004-current-schedule.json` and
`docs/PROS004_SCHEDULE_AUDIT.md`; raw response bodies remain outside Git/Pages.

Persistence completion and all-type semantic recovery corrections are in progress
on this same branch under one integration owner. Frozen `ledger.py`, pilot code,
R0/K0 laws, PR #9/DEV005 and original records are unchanged. The new completion
design retains originals even when late/unacknowledged and requires durable
post-operation clocks before admitting timing. A bounded shared journal uses one
already reserved metadata slot; no per-forecast ledger record is assumed to fit.
Final tests, revised source pins, measured capacity/timing and independent recovery
will be recorded as a separate completed implementation checkpoint.

## PROS004 paired readiness — isolated review package

Current integration owner works in `/workspace/nml-pros004-readiness`, branch
`implementation/pros004-paired-readiness`, based on current main
`735a464e9e8718303ef481abf711a8969de56694`. This supersedes the setup-pending
status below: PR #7 is merged and its one-time pilot remains armed. Read-only
GitHub checks on October 20 confirmed main unchanged, workflow 390126745 active,
draft PR #8 at `df446eee302fd6662ef82184e2c733f5d6e2d2dd`, and draft PR #9 at
`d68015778ab452c94db0385c471de663e830efec`. Their worktrees remain clean. No pilot
workflow, producer, original records or native task was altered or retriggered.
PR #9 / DEV005 is retained as completed frozen research; S0 remains inactive.

This separate package implements prospective wrappers for unchanged R0/K0,
full-history/shared-event input contracts, paired timing/recovery controls and
shared-outcome statistical grading. Genuine operation is deliberately disabled.
There are no live source captures, genuine forecasts, real statistical grades,
reserved aggregate comparisons, financial settlements or qualified tickets from
this package. No merge, deployment or PROS004 activation is authorized.

Independent row-lineage reproduction from the original local Parquet bytes
matches all 26,645 rows / 1,231 games / 14,720,351 bytes and original panel SHA-256,
including all 8,238 exclusions. Evidence is
`evidence/research/pros004-readiness-lineage.json`. A diagnostic source-drift stop
before forecasting is retained in `pros004-readiness-attempt-01.json`. Full-history
synthetic runtime and independent readback are recorded at the completed
readiness checkpoint below. The integrated local suite passed 338 Python tests
in 19.286s, 60 PROS004 tests under optimized Python in 7.667s, 35 frontend tests,
the demo and research artifact smoke check. No model evaluation is being rerun.

The first selected T90 remains **unknown**: retained October 20 local-date source
bytes do not prove complete UTC-October-21 schedule coverage. Midnight is not a
safe assumed deadline. The reservation permits a theoretical earliest T90 of
October 20 22:30 UTC / 17:30 CDT, without establishing an actual event. Complete
permitted current schedule evidence and source-bound remotely recovered activation
must precede the actual first cutoff. See `docs/PROS004_READINESS.md` for the
completed and unresolved activation checklist; the reservation remains inactive.

### Completed implementation and measured checkpoint

Draft [PR #10](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/10)
is open. Executed implementation commit is
**`6e08b405d79d0fe7fde7299b3407504b35ef128f`**, normally committed/pushed on this
branch. Subsequent evidence/documentation commits retain these same source bytes.
One integration owner coordinated input, producer, records, offline snapshot and
separate verification agents. No agent wrote to the protected pilot/DEV005 trees.

Implemented files:

- `multisport_lab/pros004_inputs.py`: versioned full-history and compact event
  packs, source-byte normalization, complete UTC-date inventory/selection,
  exact evidence lanes and observation/update/import/receipt clocks. Bounded
  content-addressed caches retain immutable rows while all dynamic clocks,
  checksums, provenance, source receipts and exclusions are revalidated.
- `multisport_lab/pros004_producer.py`: separate `pros004-r0-producer-v1` and
  `pros004-k0-producer-v1`; unchanged laws and causal contexts; all 14 complete
  PMFs plus reported minutes; full joint replay recipe/hash; common T90,
  five-minute window, 120-second latency gate, exact source/runtime/input pins,
  pair preflight, fixed original identities and timely missing-peer recovery.
- `multisport_lab/pros004_records.py`: new facade/private research-input validator
  extension over the unchanged ledger; 499+13 record budget, immutable originals,
  one writer, strict calendar/admission records, source-byte outcome normalization,
  one shared outcome, separate statistical grades and traceable corrections.
  A paired correction preflights all six needed revision/link slots and recovers
  interruptions without replacing original probabilities or clocks.
- `multisport_lab/pros004_snapshot.py`: deterministic bounded receipt manifests,
  verified fresh-root copy/readback, exact raw/payload hashes and references,
  interruption refusal and preservation of partial peers. This is offline
  recovery code, not a live GitHub checkpoint or activation proof.
- `multisport_lab/pros004_readiness.py`: source-pinned, explicitly non-issuance
  full-history diagnostic; copies all existing receipts before synthetic work,
  retains eight diagnostic forecasts and verifies baseline/snapshot/replay.
- `scripts/verify_pros004_readiness.py` and six `tests/test_pros004_*.py` modules:
  independent integrity, timing, identity, arithmetic, limit and recovery checks.
  All new integrity guards remain active under optimized Python. DEV005's
  original verifier is untouched.
- `docs/PROS004_READINESS.md`, `docs/DECISIONS.md`, `PROJECT_CONTEXT.md`, this
  handoff, `MANIFEST.sha256` and the `evidence/research/pros004-readiness-*`
  receipts record scope, source recovery, lineage, measurements and limitations.

Actual commands/results:

```bash
python3 -m unittest discover -s tests -v
# 338 tests PASS, 19.286 seconds
python3 -O -m unittest discover -s tests -p 'test_pros004*.py' -v
# 60 focused tests PASS, 7.667 seconds
python3 -m multisport_lab.demo
# PASS
node --test --test-isolation=none web/tests/*.test.mjs
# 35 tests PASS
python3 -m multisport_lab.publication --build-commit 735a464e9e8718303ef481abf711a8969de56694
node web/tests/site-smoke.mjs output
# PASS: bounded local research artifact, all-13 inventory and NO_ACTION
PYTHONPATH=/tmp/nml-nba-audit/deps python3 scripts/prepare_nba_panel.py \
  --players /tmp/nml-nba-audit/sdv_player_box_2026.parquet \
  --schedule /tmp/nml-nba-audit/sdv_schedule_2026.parquet \
  --output /tmp/nml-pros004-readiness/independent-renormalized.jsonl
# PASS: exact original 26,645 rows / 1,231 events / 14,720,351 bytes and exclusions
python3 -m multisport_lab.pros004_readiness \
  --producer-commit 6e08b405d79d0fe7fde7299b3407504b35ef128f \
  --store-root /tmp/nml-pros004-final-store \
  --output /tmp/nml-pros004-final-report.json
# PASS: explicit non-issuance diagnostic; actual clocks 12:16:53.909964–12:21:35.133660Z
git clone --single-branch --branch implementation/pros004-paired-readiness \
  https://github.com/NickNicky19/Nicks-multisport-lab-project.git \
  /tmp/nml-pros004-independent-remote
# PASS: independent exact source commit, clean tree, original 19 records
python3 scripts/verify_pros004_readiness.py \
  --report evidence/research/pros004-readiness-measurement.json --root .
# Independent equivalent from fresh GitHub clone, with --store-root, passes normal and -O
```

The measured ledger contains **31 records / 3,716,686 bytes**: original 19 retained
byte-for-byte plus 12 diagnostic records. History envelope is **1,639,440 bytes**;
event **10,972**; R0 maximum **30,347**; K0 **30,488**; event admission **3,774**;
manifest **1,616**. All are within registered complete-envelope ceilings.
Eight retained forecasts include every original category and minute probability.
One full **26,645-atom law per model** was regenerated for integrity only and
matched every original atom/weight hash and marginal exactly. No real outcome
entered this diagnostic and no predictive score or aggregate comparison was run.

Actual four-subject cohort generation/verification/persistence cost was
**196.303935 seconds**; complete diagnostic including baseline recovery and
replay **281.225514 seconds**; peak RSS **185,296 KiB**. These are measured local
resource results with explicitly simulated source/issuance clocks, not genuine
timeliness or hosted latency evidence. The maximum conservative full-study plan
is **512 records / 22,487,040 bytes**, including all 499 planned records and
13 correction/failure reserve slots. Byte headroom is 11,067,392; no record slots
remain outside the reserve. Bounds were not raised and no atoms/history dropped.

A further size-only synthetic stress used the retained full PMFs, with fitting
and forecast generation patched to raise. Exact executed command:
`PYTHONPATH=/workspace/nml-pros004-readiness python3 /tmp/nml-pros004-size-stress.py`.
The script is retained byte-for-byte in
`evidence/research/pros004-readiness-size-stress.py`; exact paths/rerun refusal are
in its adjacent `pros004-readiness-full-pmf-size.json` receipt. Two invented outcome
revisions, four synthetic individual grade contracts and three supersession links
expanded a separate copy from 31 to **40 records / 3,746,774 bytes**, consuming six
reserve slots. Maximum outcome was **2,649 bytes**, grade **5,164**, correction link
**1,406**. Restart/copied readback, idempotent retry and all 14 existing forecast
byte hashes passed. The original final 31-record store/report were unchanged.
No real outcome or comparative metric was inspected. A first stress preparation
rejected an incorrect diagnostic-lane expectation before appending; its actual
failure/copy was retained, and the fresh retry used the original exact lane.

Independent review fixed lane consistency, strict admission metadata, interrupted
correction linking/capacity and inclusion of the old ledger in the runtime path.
The independent verifier's initial K0 version spelling/fixture was corrected to
the unchanged law; no model source was changed. It then confirmed all 16 executed
source files, 12 frozen pins, 19 original receipts and all eight new diagnostic
contracts under normal and optimized Python. Final report raw SHA-256 is
`76cc9c0e9fb00d2786fc8cab7bfdb7dda79f5bf7c0953becab94dc55c175188c`.
`pros004-readiness-independent-verification.json` retains exact commands/results.
The initial source-drift stop, intermediate empty-ledger measurement and malformed
literal source-pin rejection remain separately retained; none is hidden or
relabeled as prospective evidence.

Activation remains **INACTIVE**. Still required: permitted complete current UTC
schedule evidence/actual first cutoff; actual fresh selection/input capture;
reviewed operational activation and GitHub writer/readback admission; new public
input/forecast/history pagination support for the full study; durable raw outcome
evidence; exact admission for unused private generic failure metadata. The current
genuine-write guard deliberately rejects all activation flags. The reserved
aggregate evaluation has not been executed or benchmarked; its original
November 25 gate and 900-second/512-MiB budget remain. The local tests and resource
measurements establish software behavior only. New genuine issuance, real grades,
financial settlements, qualified tickets, deployment and model evaluation are all
**zero** for this package. Existing historical records retain their original lane.

Next concrete task: review the draft implementation and resolve the explicit
source/operational/publication dependencies before any separately authorized
activation. If they cannot be completed before the actual first selected cutoff,
retain PROS004's original reservation as inactive. A later window needs a new
reservation; do not replace subjects, backfill or relax gates.

## October 20, 23:21 UTC — website source independently verified; draft PR #11

Implemented source is **7e33da5af7037008b2cee92ae2a5f51dfd8edf14**, following
original display source d7273144bdf75dc93866cb8ef770373f2bccd359. Branch
`website/readable-history-status`, base main735a464e9e8718303ef481abf711a8969de56694,
[draft PR #11](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/11).
The subsequent evidence/handoff commit changes no runtime behavior. Final branch
HEAD, exact-head CI and independent remote readback are reported in the PR after
push; these source pins never follow later documentation HEAD.

Actual final local commands on7e33da5,23:19:24.894187–23:20:27.908396 UTC:

| Command | Observed result |
| --- | --- |
| `python3 -m unittest discover -s tests -v` |289 PASS,57.224s |
| `python3 -m multisport_lab.demo` |PASS |
| `node --test --test-isolation=none web/tests/*.test.mjs` |43 PASS |
| `python3 -m multisport_lab.publication --build-commit 7e33da5af7037008b2cee92ae2a5f51dfd8edf14` |PASS; local manifest4/display asset6565bytes |
| `node web/tests/site-smoke.mjs output` |PASS;3validated data files |

Independent final source7e33da5 build/hash/readback and
`python3 -O web/tests/display_browser_smoke.py <independent-artifact>` passed
desktop1440/mobile390/320: all6readable names,3historical matchups/dates,
all14categories, original IDs/issue clocks, separate publication/preparation/
genuine-issuance clocks, keyboard/bookmark History, missing metadata IDfallback,
retained metadata's older dates, scopes and2–6/all directions/NO_ACTION.
The final offer-copy assertions explicitly separate complete permitted contracts,
missing checked export, optional offer-only prices, observed source prices and
further quote/value/ticket gates. No actual offer is admitted.

The review found and fixed two real display issues: invalid optional descriptor
semantics could hide valid forecasts; retained valid labels could be described
as unavailable. Metadata errors are now isolated before any unsafe fetch, valid
sports remain visible, and retained labels keep their original clocks/warning.
Final root integration also removed ambiguous price-as-offer-blocker wording.
The initial synthetic fixture ordering failure and loopback sandbox EPERM/retry
are documented separately; neither was evidence of invalid source records.

Runtime/config files: `multisport_lab/display_metadata.py`, `publication.py`,
`config/display_metadata_nba_v1.json`, `web/display.mjs`, `app.mjs`, `snapshot.mjs`,
`styles.css`. Verification files: `tests/test_display_metadata.py`,
`web/tests/display.test.mjs`, `web/tests/display_browser_smoke.py`. Docs:
`PUBLICATION_SCHEMA.md`, `WEBSITE_DISPLAY_READINESS.md`,
`OFFER_PUBLICATION_READINESS.md` and this handoff; MANIFEST is refreshed.
Evidence under`evidence/display/` retains the original public readback, all19
original byte hashes, three raw-source verification bindings, initial/final
implementation checks, independent review v1/v2/v3, root visual inspection and
fresh remote recovery of the earlier d727 source. All earlier receipts remain.
Full final command evidence is`2026-10-20-full-integration-checks-v2.json`;
final independent code/asset proof is`2026-10-20-independent-display-review-v3.json`.

What a visitor can see in the checked preview: six historical bundles and six
statistical grades, verified player/matchup labels and dates, accessible IDs,
all13requested categories plusPA, independent plain-language empty states and
clear clocks. Upcoming has no genuine record; offers0/candidates0/tickets0,
builderNO_ACTION. The public site still serves735a464 with the older labels;
**none of these website changes is merged or deployed**. Prior d727 CI
39514006977 succeeded23:19:20 UTC; that validates the earlier source only.
Current final-head CI is a separate post-push observation, never assumed here.

Next genuine-forecast task: establish the admitted complete UTC-date inventory
and actual firstT90, resolve PR #10's failed full-cohort timing and remaining
input/retention/activation gates, and obtain separately reviewed timely
activation for an eligible reservation. Do not reuse/replace the expired pilot,
shift PROS004, backfill or issue early. Prices do not gate statistical research.
Next offer task: independently verify one complete permitted player contract,
then add a separate jointly validated Python/JS offer-only export/rendering path
with explicit price-null handling. See`OFFER_PUBLICATION_READINESS.md` for exact
identity/clock/rule and subsequent quote/value/ticket gates.

PR #10 stays draft/inactive; its manifest3 and this manifest4 require a reviewed
combined integration before both can land. The latest actual pilot result and
all original records, PR #9/DEV005, R0/K0, S0inactive, NFL and MLB remain untouched.
No new genuine issuance, outcome grading, model evaluation, financial settlement,
qualified ticket, source scheduler, merge or deployment occurred.

## October 20, 23:08 UTC — isolated website readability checkpoint

This new dated checkpoint preserves the earlier observations below. Work is on
`website/readable-history-status`, based on current main
`735a464e9e8718303ef481abf711a8969de56694`, in
`/workspace/nml-website-readability`. It is separate from draft PR #10, whose
PROS004 reservation remains inactive. No merge or deployment is authorized here.

Implemented source-backed display lookup for all six published historical
subjects and three matchups, preserving exact historical team/opponent/start
identities. Archived FINAL ESPN summaries support every name; an independent
raw-byte replay verified all six mappings and nineteen unchanged original ledger
files. No forecast, outcome, grade, probability or original timestamp was replaced.
The all-thirteen-plus-PA category inventory remains unchanged.

Props/History and Performance now resolve readable names and matchup/date labels,
with source IDs still in details and explicit fallback labels. Overview/Props
separate upcoming research, published offers and qualified tickets, with direct
History access and distinct site-publication, retained-input-preparation and
genuine-issuance clocks. Metadata failure cannot hide valid research or trigger
an unsafe path fetch. Prices do not gate valid future research display.

The optional bounded display asset uses manifest 4 over unchanged research sport
2. Draft PR #10 independently reserves manifest 3. Their overlapping publication
paths need a reviewed combined integration and both test suites before both can
coexist on main; neither shape may silently overwrite/reinterpret the other.

Actual public readback on October 20 still serves main735a464, published
05:59:32.398269 UTC, schema2, six historical bundles/six statistical grades and
zero offers/candidates/tickets. This package has not changed that live site.
Current retained forecast-input preparation capture is01:51:55.889290 UTC;
it establishes no timely October20 pilot capture. Last genuine issuance is null.
Display-source observations at22:54:53.663885–22:54:54.387521 UTC do not refresh
those forecast inputs. See the new `evidence/display/` receipts.

The expired original pilot was actually observed later: scheduled run39493005199
started20:33:35 UTC, guarded EXPIRED_INCOMPLETE after its17:20–17:35 windows,
provider requests0/forecasts0/no fresh binding. Current original records/draft
PR #8 headdec5cc9fa397332244985bea8815bd9a89ea264e retains factual failure
metadata and unchanged19records. Workflow390126745 is observed disabled.
This website branch does not alter the pilot, workflow, records branch or paused
native task. Why GitHub created that run late remains unestablished. Earlier
scheduling/preflight observations below retain their original meaning and clocks.

Independent source/offer review confirms two separate offer blockers: current
actual captures remain incomplete/unadmitted, and Python/JS research sport-v2
exports explicitly reject nonempty offers/candidates/tickets. The offline
normalized importer can retain a supplied complete price-null contract, without
a quote or qualification. Missing price alone need not bar a complete permitted
offer-only display. The separate validated publication task is specified in
`docs/OFFER_PUBLICATION_READINESS.md`; this package does not admit any offers.

Changed behavior and schema are documented in `docs/WEBSITE_DISPLAY_READINESS.md`
and `docs/PUBLICATION_SCHEMA.md`. Focused and full integration verification,
exact implementation commits and final draft-PR status are recorded in the
following completed checkpoint once observed. Statistical model evaluation,
genuine future issuance, new outcome grades, financial settlement and qualified
tickets remain zero. NFL/MLB and frozen experiments are untouched.

**Checkpoint: BOOTSTRAP complete; bounded Milestone 0 audit and full-category
reference implemented; early research website deployed and publicly verified.
Source/product and confirmation gates remain
open. This is a development checkpoint, not a completed validated model.**

## Current operating preparation — October 20, 2026 UTC

The user explicitly authorized ONE unattended execution of the existing October
20 pilot, superseding manual-only/no-scheduling wording for this cycle only.
Current integration branch is `automation/nba-20261020-pilot`, preserving main
`cde77cbaa0908c2ed49d26140110dea5493b54b7` and post-deployment documentation
`b498867a03b7c2d583383ff94d887ddd18cb2e42`. No reset or alternate repository.
The original producer remains `58530309cf384425e15f02fd9fa980899a4dc0bc`.

**Scheduling is not yet verified/activated.** Native automation entry
`6ad6e46f754c81918f190eff2fdc248c` accepted the exact one-time schedule but is
confirmed **paused**, with null next-run time. Its restricted read-only immediate
diagnostic returned HTTP 404 before invocation; no native worker was verified.
The earlier immediate full-prompt test was rejected by automatic approval review
because it could execute mutations outside the approved window. The paused entry
must remain paused so there is only one prospective executor.

The prepared alternative uses this repository's existing GitHub Actions host,
built-in token and ONE fixed records branch
`records/nba-20261020-401909088-t90`. A computer or ChatGPT app need not stay open.
Feature-branch cron alone is not a schedule: hosted runner capability verification,
exact-head setup-PR approval/merge, active default-branch workflow readback and
records-branch integration/readback are prerequisites. Start is October 20,
12:15 p.m. CDT / 17:15 UTC; unchanged capture is 17:20–17:30 UTC and issuance is
17:30–17:35 UTC. GitHub dispatch is best effort; late work must fail closed.

New files are `.github/workflows/nba-20261020-pilot.yml`,
`multisport_lab/scheduled_cycle.py`, `multisport_lab/pilot_github.py`, their two
focused test modules, `docs/SCHEDULED_PILOT.md` and
`evidence/cycles/2026-10-20-scheduling-preparation.json`. Runbook/decisions/context/
verification/handoff/manifest record this authorized exception. The wrapper calls
the unchanged guarded manual cycle, retains full history and the original cohort,
and remotely journals capture/input/generation/original checkpoints. Ambiguous
interruption cannot silently recapture or regenerate. The one workflow verifies
and disables only itself before live work, with an exact-date gate; a different
run cannot take over the immutable claim. Outcome grading remains a later task.

Actual local checks: `python3 -m unittest discover -s tests -v` passed
278 tests (13 phase-runner / 31 GitHub boundary tests); `python3 -m
multisport_lab.demo` passed; `node --test --test-isolation=none
web/tests/*.test.mjs` passed 35 tests. `python3 -m multisport_lab.publication
--build-commit b498867a03b7c2d583383ff94d887ddd18cb2e42` and
`node web/tests/site-smoke.mjs output` passed. YAML parsing and all three embedded
Bash blocks passed, as did Python compilation and `git diff --check`. These are
software/offline artifact checks, not hosted access or future evidence.
`python3 -m multisport_lab.manual_cycle preflight --plan
evidence/cycles/2026-10-20-nba-401909088-plan.json` actually reported
CAPTURE_NOT_YET_OPEN/NOT_READY at 04:09:40.000231Z, null binding and zero originals;
no provider request or model generation occurred. Native capability evidence is
in the preparation receipt. Independent preservation proof is
`evidence/cycles/2026-10-20-scheduled-preservation-audit.json`: all nine producer
files, 19 original records, 34 frozen references and exact plan passed; full
26,645-row/1,231-event/14,720,351-byte history and original clocks recovered with
16 capture/generation/write operations forbidden and zero such calls. Hosted
runner proof and the exact setup head will be added after the actual workflow.
Actual hosted setup run [39368387144](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39368387144)
on setup commit `3b81e958ca36a223907028d74ad1883402b64cf5` passed executor,
275 Python/35 frontend tests, demo/export/smoke and manifest steps. The four ESPN
routes returned HTTP 200 at 04:13:24.142112–04:13:24.712621Z (40,482 / 101,504 /
87,740 / 85,732 bytes). Workflow **390126745** verified its own disable/readback/
restore; normal records-branch push and fresh fetch/readback passed. These are
early setup observations with source update clocks unknown, not timely inputs.
First records checkpoint `31e46d0620c1f1dcaf4ef3ccd55cb02b0e02e657` independently
recovers the source/capability and actual 403 receipts. Native entry remains paused.

The run failed at draft creation: GitHub Actions cannot create/approve PRs under
the existing owner setting (HTTP 403). Using already authorized integration access,
we opened the ONE readiness-only draft [PR #8](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/8)
from the fixed records branch. Actual runner update of that existing draft and
Pages branch dispatch are being verified; no owner setting is presumed changed.
The next wrapper revision distinguishes CREATED from UPDATED_EXISTING, keeps the
original 403 and still runs validation after a blocked PR request. Opening the
records PR also triggered a redundant safe preflight; cancellation completed and workflow 390126745 remains active;
the workflow now excludes that fixed records PR from its setup job. It cannot
issue in PR mode. `evidence/cycles/2026-10-20-hosted-pilot-preflight.json` retains
exact source metadata, receipt hashes, run identity and draft origin. Scheduling
is not activated by the API's feature-workflow active state.

The corrected hosted run [39368941819](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39368941819)
**passed every step** on exact setup `86a79d520434647d3d7410269a7e745b100b88c2`:
277 Python tests, 35 frontend tests, demo/export/smoke, retained probe reuse,
normal source integration/push/fresh readback, and actual PR #8 PATCH. Publication
receipt payload `c1fc19fcea9570797d387ecaf0ea4e4ebec3dbda7e17db32a79de7b789e31886`
truthfully records UPDATED_EXISTING, not bot creation. The cancelled duplicate did write an earlier publication receipt incorrectly
labelled `pull_request_creation=VERIFIED` after updating the already open draft.
That original is retained; `evidence/cycles/2026-10-20-publication-proof-correction.json`
explicitly corrects its meaning to UPDATED_EXISTING and cross-references the
original hash and accurate later proof. It establishes no bot creation permission.
The built-in token dispatched
[Pages validation 39369096848](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39369096848)
on exact records head `783ac5622297a742e79ea539d885dade541744bd`; it passed and
deployment was skipped off main. **No owner permission setting change is needed
while the existing draft stays open.** The earlier request to enable PR creation
is superseded by this verified update path. Proof:
`evidence/cycles/2026-10-20-hosted-update-verification.json`. No second source probe
was needed; the original four actual route observations retain their own clocks.
The final expiry-only regression additionally ensures that bad producer/plan pins
still expire the trusted one-run workflow before stopping all branch/data work.
Local final full suite passed **278 tests in 8.713s**; the nine source files remain
unchanged. The final setup revision needs its own hosted checks before approval.

Final code commit **`2499a0075be6f854416d50b6c7b01f06bf1885f4`** was published
through the existing connected GitHub app as a normal fast-forward from 86a79d5,
with expected-parent and exact local/API tree SHA checks. Local Git recovered the
exact API commit object by its verified SHA and advanced by fast-forward; no reset
or history rewrite. Hosted setup workflow **39369616942** and Pages check
**39369616935** both passed. Actual logs show **278 Python tests** plus the
35 frontend tests, preflight and existing PR #8 update passed; exact records
`24e298cd62743153d8886dc6b73e0ebd798ac32f` passed explicitly dispatched branch
validation **39369740275** with no Pages deploy. Final adapter SHA256 is
`77bb01ca9463762d62cb73b3427217725f684ac2507231311a19fdc60814aab0`.
The remaining correction/documentation revision changes no operating code.
Final documentation head bd55a3620c6b8a0e16f01f106c4f5b77f822f719 also passed
setup workflow 39369906671 and Pages build 39369906881 (deployment skipped).
The current status-only follow-up records recovered CLI access; its fresh checks
will be observed before requesting exact-head activation approval.

**Temporary activation interruption (now recovered):** the managed shell's existing GH_TOKEN began
returning HTTP 401 (confirmed `gh auth status`, REST reads and Git fetch), while
the connected GitHub app still successfully reads/writes this repository. The
canonical watcher actually returned BLOCKED at 04:21:17.666993Z, not READY.
The final validated tree is being published through that already connected app
with a normal fast-forward and exact expected parent; no credential value is
copied/replaced and no new key/login is introduced. Existing CLI access subsequently recovered without any credential change: a fresh
repository REST read and `gh auth status` succeeded for NickNicky19. No owner
permission-setting change, restart, signup or new key was needed. The temporary
401 and blocked watcher remain historical evidence; current completion uses the
mandatory guarded helper, with no alternate merge REST/GraphQL call. Main remains
cde77cb, so **the cron is not armed**. After fresh readiness and exact-head user
approval, merge the
setup PR normally, verify the default-branch cron/active workflow, reconcile the
records branch with exact merged main and independently recover it. Only then
confirm the scheduled start. The native task must remain paused throughout.

Actual additional commands were `gh pr create --draft --head
records/nba-20261020-401909088-t90 --base main --body-file
/tmp/nml-pilot-records-draft-body.md`, `git fetch --no-tags origin
records/nba-20261020-401909088-t90`, `gh run view 39368387144 --log`, and the
canonical `pr_watch.py --target /workspace/Nicks-multisport-lab-project=7
--mode until-actionable`. After the 401, connected GitHub tools independently
read the corrected run/jobs/logs/receipts. No merge or deploy mutation occurred.
The exact final setup commit is the current PR #7 head; the two existing
implementation commits are 3b81e958ca36a223907028d74ad1883402b64cf5 and
86a79d520434647d3d7410269a7e745b100b88c2.

**New timely inputs/bindings/forecasts: 0; prospective grades: 0; financial
settlements: 0; qualified tickets: 0.** The 19 original records, nine producer
files, fixed plan and frozen experiments remain unchanged. NFL/MLB are untouched.
K0 and PROS004 remain separate. Next concrete task is actual hosted preflight and
guarded activation of the reviewable setup PR; do not describe it as armed yet.

## Prior deployment checkpoint — October 19, 2026 Central (October 20 UTC)

**PR #6 is merged and publicly deployed.** The user approved exact head
`0a20c2a752e6d5475e46feadee08c87e01846d6d` for a merge commit and the existing
Pages workflow. Fresh guarded verification at 03:19:17.153601 UTC found that head
ready/CLEAN/MERGEABLE, build passed, no pending/failed/unknown checks, no missing
required reviewers and zero unresolved threads. The canonical helper retained
policy digest `70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df`
and used the exact-head normal protected merge path; no admin, bypass or force.
Main merge **`cde77cbaa0908c2ed49d26140110dea5493b54b7`** occurred at GitHub
**2026-10-20T03:19:59Z** (October 19, 10:19:59 p.m. CDT). Its parents are the
prior main 58530309 and approved 0a20c2a; the merge/approved trees are identical,
`7b7979f10287ecf2181660c29f8c8698875efaa6`. Helper requestedAt
03:20:00.473480Z and merged watcher observation 03:20:10.883343Z are separate
receipt clocks, not replacements for GitHub mergedAt. Local main was advanced
by fast-forward; legitimate work and the carried PR #5 documentation are intact.

[Workflow 39363727977](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39363727977)
passed on exact main: build completed 03:20:31Z; Pages deploy completed
03:20:46Z. Actual main logs show **234 Python tests / 35 frontend tests PASS**,
including the two-pin provenance fetch, synthetic demo and artifact smoke.
Live site: https://nicknicky19.github.io/Nicks-multisport-lab-project/ .
The public manifest serves cde77cb above, published 03:20:21.017133Z. Snapshot:
`e2a64fdaf340c8798609b21c7242b70576bca1a68d5c0e7f463ef79b4a457de3`.
Manifest raw SHA256:
`30d00ee04c036eab3a29185057859d11243247ce064030a4d856589cf36150e5`.
The 151,194-byte NBA asset SHA256:
`1813fd774b36e9dca4c2aa7d64ab77f9e9c61b9d3d7adba6477f030c9237a4dc`.
System-verified HTTPS returned 200 for root/manifest/NBA and seven static assets;
all seven served static files match exact main. Original inputs/raw provider
bodies are excluded from Pages. Independent offline replay at the actual
publication clock reproduced the snapshot, manifest, NBA asset and static bytes
without source capture, model generation or ledger append.

Actual public Chromium 154 checks ran 03:22:04.491683–03:22:39.061976 UTC at
1440px desktop and 390/320px mobile. All seven routes/direct reloads, 14 category
filters, six original historical bundles/84 PMFs/six statistical grades, the
actual single R0 reconstruction group and neutral History wording passed.
There are no actual pending forecasts to invent. Upcoming retains three honest
missing-timely-capture/issuance and reconstructed-availability explanations.
All 45 scope × 2–6-leg size × direction combinations stayed NO_ACTION, zero
candidates and Not issued. Nine browser resources stayed within the exact
allowlist/prefix; no page/HTTP errors or synthetic injection. Chromium used only
the process-local configured-proxy CA SPKI pin; urllib independently verified
system TLS. No persistent trust or HOME settings changed.

**The pilot producer remains exactly
`58530309cf384425e15f02fd9fa980899a4dc0bc`; it is not the new main/build SHA.**
All nine reviewed source files, 19 original ledger records and 34 frozen/source
files remain byte-identical. Cycle plan payload
`22ae8db607374486ebee6eb569d236a3d27aedc8535c3085a6b6858226921908` is unchanged.
The actual post-merge preflight at 03:21:01.358349 UTC reported
`NOT_READY` / `CAPTURE_NOT_YET_OPEN`, null fresh input binding, all four subjects
missing and zero issued forecasts. Independent checks explicitly forbade provider
HTTP, generation, issue_cohort, ledger append and cycle writes. This deployment
performed no provider capture, input refresh/binding, model evaluation, genuine
issuance, outcome append or new grading. **Future forecasts 0; new prospective
grades 0; financial settlements 0; qualified tickets 0.** K0 and all prior
experiments remain frozen; PROS004 is not activated. NFL/MLB stayed untouched;
no service, signup, API key, scheduler or collector was introduced.

Deployment proof is `evidence/deployment/2026-10-20-pr6-pages.json`, payload SHA256
`c078c8eb1d28318fe3eda27ad322598f214fe5072071d47f7f6a54a2a3bbbd9a`.
Public browser aggregate SHA256:
`7eeb6185314df60c100897675d10554d217b0b118c20f6b506a340627a621303`.
Independent merge and static replay proof hashes are
`befdbe3bf58c149d21ecac330a797c727091b4ceacd4218564d7d328ecfb58b7` and
`273309aad30b134e385233ed5347763e7b81c0891faa675158d6200968caae35`.
Final independent signoff cross-checked all ten referenced helper/browser/CI/
replay artifacts and coherent merge/build/deploy/QA/readback clocks; no blocking
finding remains. Proof `/tmp/nml-independent-pr6-deployment-review.json`, raw SHA256
`092eb2bbdee9d5261d095880a6a8e980df11a0c8ebb7f7c7a8b1332befffb214`.
This post-deployment documentation is retained on `docs/pr6-deployment`, based
on exact main cde77cb, and changes only this handoff, PROJECT_CONTEXT.md,
docs/VERIFICATION.md, docs/UI_NOTES.md, MANIFEST.sha256 and that new receipt.
Resolve its exact commit with `git log -1 --format=%H docs/pr6-deployment`.
It is separate from both approved application merge and frozen pilot producer.
Earlier open-PR/not-deployed/main-585 statements below describe prior checkpoints.

Commands actually run (full public/hash/browser proofs retained in the receipt):

```bash
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_watch.py --target /workspace/Nicks-multisport-lab-project=6 --mode until-actionable --interval 15 --timeout 180 --cursor /tmp/nml-pr-completion/pr6-cursor.json --observations-file /tmp/nml-pr-completion/pr6-observations.ndjson --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_land.py --repo /workspace/Nicks-multisport-lab-project --pr 6 --head 0a20c2a752e6d5475e46feadee08c87e01846d6d --mode auto --method merge --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_land.py --repo /workspace/Nicks-multisport-lab-project --pr 6 --head 0a20c2a752e6d5475e46feadee08c87e01846d6d --mode auto --method merge --policy-digest 70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df --confirm --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_watch.py --target /workspace/Nicks-multisport-lab-project=6 --await-merge 0a20c2a752e6d5475e46feadee08c87e01846d6d --await-merge-mode auto --await-merge-since 2026-10-20T03:20:00.473480Z --interval 15 --timeout 180 --cursor /tmp/nml-pr-completion/pr6-cursor.json --observations-file /tmp/nml-pr-completion/pr6-observations.ndjson --pretty
git fetch origin
git switch main
git merge --ff-only origin/main
git switch -c docs/pr6-deployment
gh run watch 39363727977 --repo NickNicky19/Nicks-multisport-lab-project --exit-status
python3 -m multisport_lab.manual_cycle preflight --plan evidence/cycles/2026-10-20-nba-401909088-plan.json
python3 /tmp/nml-public-pr6-qa.py cde77cbaa0908c2ed49d26140110dea5493b54b7
sha256sum --check --quiet MANIFEST.sha256
git diff --check
```

At that deployment checkpoint the next operation was **manual**, Tuesday October 20: capture,
normalize, persist and bind during **12:20–12:30 p.m. CDT**, then generation,
verification and forecast persistence during **12:30–12:35 p.m. CDT**. Use the
complete runbook on the current tree and carry this deployment documentation
into the eventual records branch. The same exact pinned producer and single
fresh input binding must survive every retry/readback; the early input only
recovers retained history. Fresh source status/event/cohort changes or missed
windows must produce an honest failure/partial result, with no backdating or
silent replacement. Outcomes remain pending until independently verified final
source evidence; DNP, unresolved states and corrections retain their documented
meaning. April history staleness, finite support, DD/TD/BLK uncertainty, workload
limits and absent betting contracts/qualification remain. Publication alone does
not establish forecasting quality or future paper evidence.

## Prior preparation checkpoint — October 19, 2026 Central (October 20 UTC)

**Manual pilot preparation is verified; no timely input or genuine forecast has
been issued.** Current branch `preparation/pinned-pregame-cycle` preserves
post-deployment documentation commit `c19bcd67d4fefe7f818fed569c683db9cc5ab9fc`.
Fresh remote fetch confirmed deployed main remains
`58530309cf384425e15f02fd9fa980899a4dc0bc`; no reset or newer-work overwrite.
The reviewed producer is frozen to that **exact** 58530309 SHA for every operation
and retry, regardless of later documentation/records commits. Main/Pages has not
been changed by this preparation checkpoint.

The former `--model-commit "$(git rev-parse HEAD)"` was unsafe for recovery.
Independent isolated synthetic reproduction showed that a documentation-only
revision can pass the same source-byte checks yet cause legacy `issue_cohort` to
miss its original subject and create a second original. No real records were
corrupted or duplicated. The new bounded `multisport_lab.manual_cycle` guard is
outside `MODEL_FILES`, preserving all nine reviewed source bytes. It scans original
cycle subjects across all model/input revisions before generation, requires the
fixed producer, binds exactly one timely fresh input reference, rejects drift or
duplicate originals, and recovers partial/complete originals without regeneration.
Direct legacy API hardening remains a separately versioned follow-up; use the
guarded commands in `docs/PREGAME_RESEARCH_CYCLE.md` for this fixed cycle.

Create-only plan `evidence/cycles/2026-10-20-nba-401909088-plan.json`, payload SHA
`22ae8db607374486ebee6eb569d236a3d27aedc8535c3085a6b6858226921908`, freezes producer,
source hashes, event 401909088/version, the same four selected IDs, window bounds,
history-only preparation ID and all 19 original record hashes. The future binding
`evidence/cycles/nba-20261020-401909088-t90-r1-binding.json` **does not yet exist**.
It will retain the exact fresh LedgerRef and actual bound clock. The early
`dfa1c4345495eb3aa6b203f2e8309c89c112b6b78a36cd3d2c603d390776b6fc` record
is only a history recovery source, never the issuance input.

Actual local preflight/recovery at 03:08 UTC passed integrity checks and reported
`NOT_READY` / `CAPTURE_NOT_YET_OPEN`, null input binding, zero selected forecasts
and all four subjects missing. The capture-window gate and preparation-as-fresh
binding attempts each exited 2 with the expected explicit diagnostic and no write.
Independent verification forbade provider HTTP, producer generation/issue_cohort,
ledger append and cycle writes. It reproduced the full 26,645-row / 1,231-event /
14,720,351-byte history, SHA
`489b7148db26cc68e3096cacc1c6960d2b7652d0a82755c215efbd6a96876c8c`.
All 19 actual ledger records, 34 frozen/source files and nine producer files are
unchanged. No source requests, fresh input capture/binding, genuine issuance,
outcome append, new grade, model evaluation or financial settlement occurred.
K0/R0/DEV002/DEV003 remain frozen; PROS004 remains a separate inactive task.

Software checks: **234 Python tests / 35 frontend tests PASS**, including 13 new
synthetic guard regressions; demo, local artifact smoke, all ten runbook Bash
blocks' syntax and whitespace checks passed. Tests cover revision/input drift,
duplicate originals, interruption, late partial/complete readback, immutable
clocks/content, early preparation rejection and active corrected/DNP/unresolved
grade status. These are software checks, not forecasting accuracy or future
paper evidence. `.github/workflows/pages.yml` explicitly fetches only the two
frozen provenance commits for source-byte tests in shallow CI checkouts. It adds
no scheduled execution or provider collection.

Durable preparation evidence:
`evidence/cycles/2026-10-20-manual-pilot-preflight.json`, payload SHA
`5b05be9df05fc34426b8dd0b0d250e6af137e60f46f29130492abd6ed545ae55`.
It retains exact readback, independent synthetic defect/guard proof and software
log hashes. Changed files are that receipt and cycle plan, the new guard and its
tests, runbook, decisions, workflow, this handoff, context, verification log and
manifest. Carried PR #5 deployment documentation/receipt remains preserved.
Resolve this checkpoint's delivery revision with
`git log -1 --format=%H preparation/pinned-pregame-cycle`; it is never the model SHA.

Implementation and runbook commit **`f28911f74cb36fec3c6ae03dd0883177606d00d0`**
is pushed on `preparation/pinned-pregame-cycle` and opened as
[PR #6](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/6).
[Workflow 39363160886](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39363160886)
passed all 234 Python/35 frontend tests, the exact-pin fetch, demo and artifact
checks; deploy was correctly skipped on the PR. The guarded watcher at
03:14:11.137670 UTC found this head ready/CLEAN/MERGEABLE, build passed, zero
pending/failed/unknown checks and zero unresolved review threads. No new PR
landing is authorized by the completed PR #5 approval.

A fresh independent GitHub clone recovered exact implementation bytes, all
original records/frozen sources, the plan and preflight receipt. Read-only
preflight/recovery again passed, and 13 guard tests passed. A separate depth-1
clone initially lacked both provenance commits; the exact two-SHA CI fetch
restored them without changing HEAD and all 13 guard tests passed. Full history
recovery again retained 26,645 rows / 1,231 events / 14,720,351 bytes. The actual
source model identity stayed 58530309 despite the committed preparation HEAD.
Remote/shallow/CI/committed-head proofs are retained in
`evidence/cycles/2026-10-20-manual-pilot-preparation-delivery.json`.
A following documentation-only commit records this readback; its branch HEAD
is deliberately distinct from the frozen producer SHA and does not add issuance.
Main/Pages remains the deployed 58530309 checkpoint until a separately approved
PR lands. Final refreshed PR check state is reported with the exact delivery head.

Commands actually run (all preparation only):

```bash
git fetch origin
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -m multisport_lab.manual_cycle preflight --plan evidence/cycles/2026-10-20-nba-401909088-plan.json
python3 -m multisport_lab.manual_cycle recover --plan evidence/cycles/2026-10-20-nba-401909088-plan.json
python3 -m multisport_lab.manual_cycle preflight --plan evidence/cycles/2026-10-20-nba-401909088-plan.json --require-capture-window
python3 -m multisport_lab.manual_cycle bind --plan evidence/cycles/2026-10-20-nba-401909088-plan.json --input-record-id dfa1c4345495eb3aa6b203f2e8309c89c112b6b78a36cd3d2c603d390776b6fc
python3 -m multisport_lab.publication --build-commit 58530309cf384425e15f02fd9fa980899a4dc0bc --output .local-data/pinned-cycle-preflight-site
node web/tests/site-smoke.mjs .local-data/pinned-cycle-preflight-site
git diff --check
git push -u origin preparation/pinned-pregame-cycle
gh pr create --repo NickNicky19/Nicks-multisport-lab-project --base main --head preparation/pinned-pregame-cycle --title 'Pin manual NBA pilot producer and guard recovery' --body-file /tmp/nml-pinned-cycle-pr-body.md
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_watch.py --target /workspace/Nicks-multisport-lab-project=6 --mode until-actionable --interval 15 --timeout 180 --cursor /tmp/nml-pr-completion/pr6-cursor.json --observations-file /tmp/nml-pr-completion/pr6-observations.ndjson --pretty
```

The two explicitly negative commands above returned 2, as intended; the remaining
checks passed. Local artifact construction reads retained historical records and
is not a new deployment. NFL/MLB remained untouched; no new service/signup/key,
collector, scheduler, wager or qualification was introduced.

Next concrete operation is manual, Tuesday **October 20, 12:20–12:30 p.m. CDT**
(17:20–17:30 UTC): phase-gated current event/cohort capture, normalization,
persistence and create-only fresh binding. At **12:30–12:35 p.m. CDT** use the
same fresh ID and explicit `--model-commit 58530309cf384425e15f02fd9fa980899a4dc0bc`
for guarded issuance/retries. Exact capture/persist/issue, lost-stdout recovery,
commit/push, independent remote recovery, publication and later grading commands
are in the runbook. Fresh changed event/cohort facts or missed windows cause the
actual cycle failure/partial state, not replacement or backdating. Later verified
final evidence is required for statistical grades; missing/nonfinal stays pending,
explicit DNP is not zero production, and corrections append traceable links.
History staleness, finite support, DD/TD/BLK and workload limitations remain.

## Prior deployment checkpoint — October 19, 2026 Central (October 20 UTC)

**PR #5 is merged and publicly deployed.** The user explicitly approved only
head `713716a17465c93d32795aabba9e0a8c9c3a5e8c`. Fresh guarded checks confirmed
that exact head ready, CLEAN/MERGEABLE, build passed, no pending/failed/unknown
checks, no missing required reviewers and zero unresolved review threads.
The canonical helper used the same policy digest
`70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df`,
normal merge method and exact-head guard; no admin, bypass or force-push.
Main merged **`58530309cf384425e15f02fd9fa980899a4dc0bc`** at
**2026-10-20T02:30:40Z** (October 19, 9:30:40 p.m. Central). Its tree exactly equals
the approved head; parents are prior main eca2a06 and that approved revision.
The requestedAt helper receipt 02:30:41.100803Z and merged watcher observation
02:30:54.412624Z remain separate clocks, not rewritten to match GitHub mergedAt.
Local main was fast-forwarded; newer legitimate work was preserved.

Live site: https://nicknicky19.github.io/Nicks-multisport-lab-project/ .
[Workflow 39359308833](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39359308833)
passed build and deploy on exact main: build completed 02:31:00Z and deploy
completed 02:31:22Z. Required 221 Python/35 frontend tests, synthetic demo and artifact
checks passed. System-verified HTTPS returned 200 for root, manifest, NBA data
and seven static assets. Served build commit is the exact 58530309 merge above.
Snapshot SHA256:
`db50ba5ab1ced15e694fe9ded143384f74ddbf3503d04aed168089f12fd424fe`.
Manifest raw SHA256:
`86e40c82b3b4ba9b491e693440704eef83ff6349f5978bbcadf4284cb46d24ff`.
NBA asset SHA256:
`8f7cc6766bab9c676362171377cfbdc42068c6d7c4aa603f2eb08aecec280112`.
All seven static assets matched exact main Git bytes. The complete normalized
history/preparation record is excluded from Pages, including an actual 404 check
of its exact record path; no raw sources were exported.

Public Chromium 154 verification ran 02:31:56.023463–02:32:27.219269 UTC, at 1440px
desktop and 390/320px mobile. All seven routes/direct reloads, fourteen category
filters, six original historical bundles/84 PMFs and six original statistical
grades passed with exact identities/clocks. Performance has one actual R0
reconstruction group; all six grades are scored and no pending forecast is falsely
claimed. History preserves its neutral past-event meaning. Upcoming has the three
accurate missing-timely-capture/issuance reasons. All 45 SINGLE/SELECTED/ALL × 2–6
size × OVER_ONLY/UNDER_ONLY/MIXED builder combinations stayed NO_ACTION, zero
candidates and Not issued. Nine browser assets stayed within the repository
prefix, with no page/HTTP errors or synthetic injection. Chromium used only the
process-local configured-proxy CA SPKI pin; urllib independently verified system
TLS. No persistent trust or HOME settings changed.

The approved implementation is now published, including forecast-v2 validation,
pending-grade rendering, source normalization, durable-input and future grading
code. **Publication is not genuine issuance.** All 19 ledger records are unchanged:
18 historical forecast/outcome/grade records and one early preparation input.
Original source clocks 01:51:42.675230–01:51:55.889290Z, normalization import
02:10:36.352647Z and input receipt 02:10:44.260387Z remain distinct. The six
forecasts are still historical reconstructions, actually issued October 20 for
November 24, 2025 events. R0/DEV002/DEV003 receipts/results remain frozen; K0 is
unpromoted and PROS004 is an inactive reservation. This deployment performed no
source collection, model evaluation, input refresh, forecast generation, outcome
append or grading. **Genuine future forecasts 0; new prospective grades 0; financial
settlements 0; qualified tickets 0.** NFL/MLB remained untouched; no paid service,
signup, API key or scheduler was introduced.

Independent offline replay at 02:34:33.690297 UTC rebuilt exact main at the
served publication clock 02:30:53.994845Z and reproduced the manifest, snapshot,
151,194-byte NBA asset and all seven static bytes. It validated the four guarded
helper and three browser artifact hashes, exact records and clock chronology;
no model generation or source request was used. No blocking finding remains.

Combined verification evidence:
`evidence/deployment/2026-10-20-pr5-pages.json`, payload SHA256
`dff05f5aa71460340b78c9ca7bdac101b5b61a9a833c690d83a6630f01a0bcb2`.
Independent replay proof is `/tmp/nml-independent-pr5-deployment-review.json`,
raw SHA256 e6d0c0a052c25df87e68bde15a7d82c2f7e109dda21ae827751c12c22081c28a.
This post-deployment checkpoint
is retained on `docs/pr5-deployment`, based on 58530309. It changes only this
handoff, PROJECT_CONTEXT.md, docs/VERIFICATION.md, docs/UI_NOTES.md,
MANIFEST.sha256 and that new receipt. Resolve the exact documentation commit
with `git log -1 --format=%H docs/pr5-deployment`; it is separate from the
approved application merge. Earlier branch-only/open-PR/deployed-eca2 statements
below describe prior checkpoints and are superseded here.

Commands actually run (full public/hash/browser proof is in the receipt):

```bash
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_watch.py --target /workspace/Nicks-multisport-lab-project=5 --mode until-actionable --interval 15 --timeout 180 --cursor /tmp/nml-pr-completion/pr5-cursor.json --observations-file /tmp/nml-pr-completion/pr5-observations.ndjson --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_land.py --repo /workspace/Nicks-multisport-lab-project --pr 5 --head 713716a17465c93d32795aabba9e0a8c9c3a5e8c --mode auto --method merge --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_land.py --repo /workspace/Nicks-multisport-lab-project --pr 5 --head 713716a17465c93d32795aabba9e0a8c9c3a5e8c --mode auto --method merge --policy-digest 70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df --confirm --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_watch.py --target /workspace/Nicks-multisport-lab-project=5 --await-merge 713716a17465c93d32795aabba9e0a8c9c3a5e8c --await-merge-mode auto --await-merge-since 2026-10-20T02:30:41.100803Z --interval 15 --timeout 180 --cursor /tmp/nml-pr-completion/pr5-cursor.json --observations-file /tmp/nml-pr-completion/pr5-observations.ndjson --pretty
gh run list --repo NickNicky19/Nicks-multisport-lab-project --commit 58530309cf384425e15f02fd9fa980899a4dc0bc --json databaseId,headSha,status,conclusion,name,url
python3 /tmp/nml-public-pr5-qa.py 58530309cf384425e15f02fd9fa980899a4dc0bc > /tmp/nml-public-pr5-qa.log 2>&1
sha256sum --check --quiet MANIFEST.sha256
git diff --check
```

Next concrete task is the existing **unscheduled** pilot: Tuesday October 20
capture **12:20–12:30 p.m. Central**, then generation/receipt **12:30–12:35 p.m.**
(17:20–17:30Z and 17:30–17:35Z). Use the exact capture/persist/issue commands in
`docs/PREGAME_RESEARCH_CYCLE.md` with retained history record
dfa1c4345495eb3aa6b203f2e8309c89c112b6b78a36cd3d2c603d390776b6fc.
Fresh exact-event/cohort status and source observations remain required; the
current early preparation input cannot be relabeled as timely. Changed event
version, team, selected-player status or missed timing blocks the cycle. Do not
backdate a record, refresh its old clocks or schedule a collector. Append actual
outcomes/statistical grades only after independently verified final source data;
keep later financial settlement separate. Current history staleness, finite
support, DD/TD/BLK uncertainty and PROS004 activation/export/retention dependencies
remain the documented limitations.

## Prior implementation checkpoint — pregame preparation, October 19 evening Central / October 20 UTC

Working branch: `implementation/pregame-research-cycle`, based on
`29253a3e3cdb3827a4cab905c2ff36bb772d9e92`, which carries the post-deployment
status over reviewed/deployed main `eca2a0679bd99eaff77c1c0785df13840fb99762`.
Fresh fetch found no newer main work and the initial tree was clean. No reset,
old ZIP, external NFL/MLB changes, new service/key or scheduler.

A bounded current-source path and separately versioned R1 producer/forecast v2,
input ledger, pending-grade UI and offer aliases are implemented. The actual
source/selection/history audit is in `evidence/data/2026-10-20-pregame-cycle-verification.json`;
policy, scope, exact clocks and runnable commands are in
`docs/PREGAME_RESEARCH_CYCLE.md` and `docs/PREGAME_SOURCES.md`.
The next consecutive model comparison is a reservation, not scoring authorization:
`docs/NBA_PROSPECTIVE_004.md`, protocol payload SHA256
`873cd140236253e995d759590c9237383ac5a2fc33f776f960446d793c70baee`.
K0 and all R0/DEV002/DEV003 executed results remain frozen and unpromoted.

Actual source observations show scheduled event401909088, Detroit8/Boston2,
October20 at2:00p.m. CDT (19:00UTC). Four selected IDs were fixed before forecasts
or outcomes and cross-checked by actual athlete profiles. Eight source requests /
337,357 bytes; all selected identity/team checks passed. Full original-source
normalization reproduced all26,645 rows/1,231 games and exact14,720,351-byte panel,
SHA489b7148db26cc68e3096cacc1c6960d2b7652d0a82755c215efbd6a96876c8c.
The1,636,253-byte compact history is lossless and preserves original source clocks;
no20k truncation or current-season history claim.

**Genuine issuance:0. New statistical grades:0. New financial settlements:0.**
The actual01:51UTC observations are preparation, outside the fixed late capture
window. Next eligible capture is October20 **12:20–12:30p.m. Central**, followed
by actual generation/receipt **12:30–12:35p.m.** (17:20–17:30Z and17:30–17:35Z).
Fresh exact-event/cohort capture and receipt by cutoff are required; no backdating.
The selected event/version/cohort change guards can block that cycle. Existing
six reconstructed bundles/six historical grades and18 original records remain.
Public main remains the verified eca2a06 site; branch changes are not deployed.

Source/producer implementation committed as
**`55547606e4fad6907f8fc06577976a83b3ed40a8`** before creating the final
preparation input. Final code then re-normalized the same four original response
bodies without network/model calls. New v3 import clock:02:10:36.352647UTC;
sourcepack SHAe89f19cca65d3a26e57038a54888baab5a734e61f42989fc901381f3ae61bd12.
The separately persisted preparation input reference is
**research_inputs/dfa1c4345495eb3aa6b203f2e8309c89c112b6b78a36cd3d2c603d390776b6fc**,
payload SHAbe1cf24531a241f1d2752cde3429414b9c6fc64491e99a8bffaf4695d8fa3659.
Its source observations remain01:51:42.675230–01:51:55.889290UTC, not the import
or receipt time. This early input cannot support the late T90 issuance window.

The full compact normalized statistics are retained in public Git under the
bounded publisher-asserted CC BY4.0 release-store basis documented with actual
quotes, attribution, modification notice and upstream uncertainty in
`docs/HISTORY_RETENTION.md`. No blanket ESPN rights or recurring collection grant
is inferred. Raw provider bodies/large Parquets remain excluded; the full input
record is excluded from Pages. Rights receipt payload SHA604fec4c1b2ecc884543d9a9a3d997e640e09a2d44bf9bb0bcd7c1a8098ee92f.

Final integrated software verification: **221 Python tests**, **35 frontend
tests**, synthetic demo and artifact checks passed. Local Chromium desktop1440px
and mobile390/320px checks passed, including a clearly synthetic prospective-v2
fixture, pending grades, all14categories and scoped2–6/direction NO_ACTION.
Separate verification reproduced actual source normalization and compact recovery
without model evaluation. The new manual `prospective_outcomes` path checks actual
issued-input context/final boxscore identity, strict counts/DNP/missing semantics,
original source-clock recovery and explicit corrections. Sixteen focused grading
checks pass. A later actual historical final-boxscore audit verified the parser
shape and all selected counts; the upcoming event must still supply its own
verified final observation before any prospective grade.
The real preparation grading-status command returned PENDING/NO_ISSUED_FORECASTS,
zero source requests/outcomes/grades; no future result was fabricated.

The bounded actual offer continuation made nine requests/4,782,230bytes: ESPN
1,132items with73future-update anomalies; Sleeper1,360rows/2,720side options,
2,472mapped partial options plus248unmapped quarter options. RA/PR/BLK+STL/PA
were actually observed and added as aliases. Actual generic Sleeper rules were
read, but board variant, exact complete side/period/economics remain unresolved.
Complete contracts/usable quotes/qualified tickets remain0. Authoritative pilot
receipt payload SHA269b3f74d2176ed39ce96c62c15f781711a4b98957cc67c2d7f0d1be9883d4fd.

**Independent remote retention is verified.** Input checkpoint
`a3934f5b7773999e2aa30c07c1ce85e0f5d9907f` was pushed and independently cloned.
At02:13:42.628019UTC, all19 ledger files matched exact remote bytes. A fresh
process with raw sources absent and network/model generation forbidden recovered
the exact26,645 rows/panel SHA, original source clocks, import and actual input
receipt02:10:44.260387UTC. All34 original frozen evidence/source/record hashes
matched; no old record was changed. A real early issuance CLI attempt exited2
before generation. The full independent source/test/recovery/public-state and
browser proofs are retained in
`evidence/research/2026-10-20-pregame-cycle-checkpoint.json`.

Final local artifact build a3934f5 passed all seven routes at1440/390/320px,
exact3 Upcoming reasons,45 scope×size×direction NO_ACTION cases, and unchanged
six historical bundles/84 PMFs/six grades. All9 allowed artifact files were
checked; no raw/full-history/research_inputs bytes were exported. NBA asset
151,194bytes SHA930771e60caabf40063b8bae628f31ffa3f9b54df0123d53f1e33bc212c04cbe.
A system-verified public manifest read at02:14:53UTC still served deployed main
eca2a06 and its original snapshot76da4612...; this PR is not deployed.

[PR #5](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/5) contains
the carried29253a3 deployment status and this package. Initial a3934f5 checks
passed; final exact-head checks/landing status come from the guarded watcher.
No PR #5 merge or deployment has been performed. Current branch head is
`git rev-parse HEAD`; source/retention commits are exact above. Exact package
files: `git diff --name-status eca2a0679bd99eaff77c1c0785df13840fb99762 HEAD`.
The input normalizer, coherent producer and ledger remain the5554760 code.
A later actual historical-source audit exposed and fixed the separate outcome
parser period-count path; its exact evidence/code hash and regression results
are recorded below. It does not change or rerun any frozen model result.

Commands actually run, in addition to the source/offer commands retained in the
linked evidence:

```bash
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -m multisport_lab.prospective persist --pack .local-data/pregame-cycle/preparation-sourcepack-v3.json
python3 -m multisport_lab.prospective issue --input-record-id dfa1c4345495eb3aa6b203f2e8309c89c112b6b78a36cd3d2c603d390776b6fc --model-commit 55547606e4fad6907f8fc06577976a83b3ed40a8
python3 -m multisport_lab.prospective_outcomes --event 401909088 --input-record-id dfa1c4345495eb3aa6b203f2e8309c89c112b6b78a36cd3d2c603d390776b6fc
python3 -m multisport_lab.publication --build-commit a3934f5b7773999e2aa30c07c1ce85e0f5d9907f --output /tmp/nml-pregame-final-artifact
node web/tests/site-smoke.mjs /tmp/nml-pregame-final-artifact
python3 web/tests/browser_smoke.py /tmp/nml-pregame-final-artifact --screenshots /tmp/nml-pregame-final-screenshots
sha256sum --check --quiet MANIFEST.sha256
git diff --check
```

A final bounded historical-source audit made one actual ESPN summary request
for event401810135, with two retrospective subjects declared beforehand. All12
identity fields,30count fields, reported minutes and28derived-category values
matched the retained panel. It exposed a missing status.period despite a verified
final status. The separate outcome parser now derives the count only from explicit
NBA format4×720seconds/300second OT and both complete matching quarter arrays,
whose sums must equal the final team scores; supplied ordinal/value conflicts
fail. No default four-period assumption or old panel rewrite. This is one historical
source-shape verification, not a whole-history exact-duration REB admission.
Authoritative append-only evidence:
`evidence/data/2026-10-20-outcome-normalizer-audit-v2.json`, payload
c253d19d8cbefb01e7e1a9a0182ef62cc419357289d6d925847a5bd1c847ed93.
Final outcome-source code SHA8d22da881bcae0e0e213e314f0181bc727edd4116361fa2b7413f01f154919bf;
221Python/35frontend checks and demo pass. No forecast generation, model evaluation,
actual future-source request, outcome/grade ledger write or financial settlement
was performed by this extra audit. Independent re-normalization and16focused
checks passed; proof is retained in
`evidence/research/2026-10-20-outcome-independent-check.json`.
The original18records and prepared input are unchanged.

Next concrete task: land/deploy this exact reviewed PR only under its own
head-specific confirmation, then perform the exact **unscheduled** manual capture
and issuance commands in `docs/PREGAME_RESEARCH_CYCLE.md` at the eligible Central
times above. The capture command recovers history from Git, not lost `/tmp`
files. Do not issue from the early preparation pack or backdate a missed window.
Later verified outcomes need a new manual grading capture; financial settlement
stays separate. PROS004 still needs paired prospective versions, deduplicated
history retention, freshness rules, remote activation freeze and a bounded export
plan beyond today's32forecast/64grade caps. Independent review corrected its
future total to474record slots/38reserved; the inactive reservation stays unchanged.
No new scoring or K0 promotion follows. The original R0 pilot, DEV002, DEV003 and
18 historical ledger bytes remain unchanged.

## Prior deployment checkpoint — 2026-10-20 01:32 UTC

**PR #4 is merged and deployed.** The user explicitly approved its exact head
`1f80112ed54a8c2eaa20024e806054739b815c98`. Fresh guarded checks confirmed that
head, CLEAN/MERGEABLE state, successful build, no pending/failed checks, no missing
required reviewers and zero unresolved review threads. The canonical helper
used policy digest
`70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df`,
the approved merge method and exact-head guard. No admin/bypass/force-push was
used. GitHub records the merge at **2026-10-20T01:27:21Z** as main commit
**`eca2a0679bd99eaff77c1c0785df13840fb99762`**. Its tree equals the approved head;
parents are prior main `002a6b994c862c758f1d7c8199831c75eff761af` and that head.
Local main was fast-forwarded, preserving all reviewed work.

Live site: https://nicknicky19.github.io/Nicks-multisport-lab-project/ .
[Workflow 39353520895](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39353520895)
completed successfully: build at 01:27:41Z and deploy at 01:27:57Z. The main workflow
ran the 177 Python/31 frontend checks, demo and artifact checks. System-verified
HTTPS readback returned 200 for ten resources. The served v2 manifest identifies
the exact main merge above, publication RESEARCH_ONLY, snapshot
`76da4612338f8609f9f112ee13d370acda9104be63ece873f3d897d28013649d`.
Manifest raw SHA256:
`5c1c4b2c69346516dbdc30389431993b3bc8488b899627f957e5561786d6f868`.
NBA asset 151,222 bytes, SHA256:
`0cee10c154e9f4d678a05ef758cf7e239da363e5db19fa5c51ab8b3f1f1deeeb`.
All seven static assets matched `git show eca2a06:web/<asset>` bytes.

Independent public Chromium 154 checks ran 01:29:21.763192–01:29:58.168980 UTC at
1440px desktop and 390/320px mobile. All seven routes/direct reloads, fourteen
category filters, six original historical bundles/84 PMFs and six statistical
grades passed. Performance now publicly shows the one actual R0 reconstruction
group with full eight-field model/lane identity; mixed groups remain synthetic
test cases. History uses the neutral past-event wording. Exact original
event/cutoff/issue/grade identities were retained. Upcoming correctly explains
its three missing-input/issuance reasons. SINGLE/SELECTED/ALL scopes, every 2–6-leg
size and OVER_ONLY/UNDER_ONLY/MIXED passed all 45 combinations with zero candidates,
NO_ACTION and Not issued. There were no page errors, failed HTTP responses or
requests outside the repository prefix. Browser rendering used only the
process-local configured-proxy CA SPKI pin; urllib independently verified TLS.
No persistent trust settings changed.

Separate offline verification at 01:32:36 UTC reproduced the manifest and NBA
asset exactly from main code/config/web/records at the served publication clock,
with no model generation or external requests. It checked the four guarded-helper
and three browser artifact hashes, original record bindings, and deployment to
HTTP/browser to receipt clock order. All checks passed.

All 18 original ledger files/175,190 bytes, their original clocks, the v1
publication summary and frozen R0/DEV002/DEV003 evidence are unchanged. These six
forecasts remain **historical reconstructions**, actually issued October 20, 2026
for November 24, 2025 events. Their statistical grades are separate from venue
financial settlement. Deployment performed no model evaluation, source capture,
genuine future issuance, outcome grading or ticket creation. No qualified ticket,
confirmatory skill, admission of a prospective producer or financial result is
claimed. NFL and MLB remained untouched; no new paid services, signups or keys.

Durable combined evidence:
`evidence/deployment/2026-10-20-pr4-pages.json`, payload SHA256
`0d84bfb41a10c1f67a46e8cc258ce1fdccbccd4f3e2a2d5a80067a23016c6299`.
This post-deployment documentation checkpoint is on `docs/pr4-deployment`, based
on deployed main eca2a06. It changes only HANDOFF_STATUS.md, PROJECT_CONTEXT.md,
docs/VERIFICATION.md, docs/UI_NOTES.md, MANIFEST.sha256 and that new receipt;
it is separate from the approved application merge. Resolve its exact commit
with `git log -1 --format=%H docs/pr4-deployment`. Earlier branch-only/open-PR
statements below describe the prior checkpoint and are superseded here.

Commands actually run (the receipt records HTTP/browser methods and all hashes):

```bash
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_watch.py --target /workspace/Nicks-multisport-lab-project=4 --mode until-actionable --interval 15 --timeout 180 --cursor /tmp/nml-pr-completion/pr4-cursor.json --observations-file /tmp/nml-pr-completion/pr4-observations.ndjson --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_land.py --repo /workspace/Nicks-multisport-lab-project --pr 4 --head 1f80112ed54a8c2eaa20024e806054739b815c98 --mode auto --method merge --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_land.py --repo /workspace/Nicks-multisport-lab-project --pr 4 --head 1f80112ed54a8c2eaa20024e806054739b815c98 --mode auto --method merge --policy-digest 70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df --confirm --pretty
gh run view 39353520895 --repo NickNicky19/Nicks-multisport-lab-project --json status,conclusion,jobs,headSha,url,createdAt,updatedAt
PYTHONPATH=. python3 /tmp/nml-pr4-pages-audit.py
python3 /tmp/nml-public-pr4-qa.py eca2a0679bd99eaff77c1c0785df13840fb99762 > /tmp/nml-public-pr4-qa.log 2>&1
sha256sum --check MANIFEST.sha256
git diff --check
```

Next concrete task: revalidate the first as-observed event 401909088/start 19:00Z
and a permitted selected-player/history route before its as-observed 17:30Z T90.
Current status, player universe, history freshness/lineage, permission and an
admitted current-T90 producer remain unresolved. The reported-clock audit below
does not admit a forecast. Do not backdate issuance or schedule a collector.
Any further development comparison needs a separately frozen protocol; retain
tail/coverage concerns and the separate confirmatory holdout. K0 remains an
unpromoted development challenger and exact-duration REB requirements remain open.

## Prior deployment and implementation checkpoint — 2026-10-20 01:02–01:23 UTC

Deployment/status checkpoint committed/pushed as
`ff0cb00a2833bf7d3e889652157292df5a87a95d` on the separate follow-up branch.
The approved deployed main below remains unchanged.

**Follow-up application checkpoint:** committed/pushed as
**73dd8a5a15fd5ffa2e49513daa19546cdba91b13** on
`implementation/recovery-and-evidence-groups`;
[PR #4](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/4) is open.
[Workflow39352862246](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39352862246)
passed177Python/31frontend tests, demo, build/artifact checks; deploy skipped by
the non-main guard. Guarded watcher reported ready, clean/mergeable, zero
unresolved review threads, no auto-merge. Exact package files/commits:
`git diff --name-status 002a6b9 73dd8a5` and the checkpoint commits below.
No PR #4 landing/deployment is claimed; PR #3 approval applied only to its2d30
head. The public site remains main002a6b9, independently verified above/below.

Independent fresh remote checkout at73dd8a5, checked01:22:22.917014 UTC, matched
46 evidence/record/source files including all18 original records /175,190bytes
and the frozen DEV003 source fingerprints. An isolated new process recovered
the actual six-bundle/six-outcome/six-grade ledger and existing v1 summary with
raw inputs absent and model/panel generation forbidden. All original clocks and
bytes stayed intact. Proof/hashes/commands:
`evidence/research/2026-10-20-followup-remote-check.json`. This is Git retention
and recovery evidence, not another model run, deployment, future issuance,
permission or statistical qualification. A documentation-only follow-up records
this final checkpoint; final live PR head/check state is reported by the watcher.

**Completed DEV003 continuation:** new DEV003 specification was frozen at
`2026-10-20T01:09:19.742752Z`, protocol payloadSHA
`06600825f5c64f396315c29251516da72133f659efca6e3f72a7a2ab7c3322db`.
New files: `multisport_lab/development_003.py`, `tests/test_development_003.py`,
`docs/NBA_DEVELOPMENT_003.md`, `evidence/research/dev003-inventory.json`,
`evidence/research/dev003-protocol.json`. The fixed input is unchanged;12week
hashed-ID selection gives24 complete games/517 appearances, nine true n0 cases.
One K0 lagged-workload-prior challenger uses donor-specific prior T90/daily-freeze
contexts, fixed8-minute bandwidth/0.25 league floor, unchanged R0 personal
weights/5-prior mass and exact n0 fallback. All14 outcomes stay coherent.
Two games/42rows overlap exposedDEV002; no confirmation/model-selection or
promotion is authorized. Independent pre-scoring review checked exact game list,
cohort hash, all8 executed source/test hashes, equations and synthetic causal
tests. Frozen source/tests/protocol were committed and pushed before execution
as **2b58ac45c7ec29fa0cba2c41facd3862c137a961**. Exactly one authorized run
completed01:11:10.705240–01:14:56.988909 UTC:517 appearances under each of R0,
L0 and K0,24games/12weeks,508kernel cases/nine exact R0 cold-start fallbacks,
zero post-score exclusions,226.283679 wall seconds/169,436KiB peak RSS. Results:
`evidence/research/dev003-results.json`, payloadSHA
`e02454af951c9af4efb3491a23329e1d78574805e7b2f108172205ed850b3fb7`.
All14 per-category scores/intervals/zero/tail/log/workload/subgroup diagnostics
are in `docs/NBA_DEVELOPMENT_003.md` and the receipt. K0 rawCRPS was lower in13
categories; TD worsened slightly, with only two observed TDs, and TD/DD/BLK paired
intervals cross zero. All models retain infinite log losses for oneBLK/twoPRA
outcomes. K0 minute95% coverage worsened to0.938104 versus R0 0.947776 and K0
predicted mass0.964426. No confirmation, model selection, calibrated probability,
promotion, product qualification or future paper evidence follows. Independent
review reproduced3,018 aggregate/bootstrap checks from retained weekly summaries
without model reruns (largest difference2.27e-13). No executed code/test/protocol
changed after scoring began. Existing R0/DEV002 and18 ledger bytes are unchanged.

**Follow-up fixes and future-input checkpoint:** `record_reference.py` now writes
v2 only for a batch without an existing summary, copying each original record's
source/receipt/model/input/issue/grade metadata. Mixed retained/new outcome clocks
stay individual; the common clock appears only when all agree. Recovery verifies
both v1/v2 exact references, identities, grade dependencies and chronology.
Synthetic interruption before summary and partial1-old/5-new-outcome recovery
passed. Actual v1 summary and all18 original receipts remain byte-identical.
See `tests/test_record_reference.py`, `docs/REFERENCE_PUBLICATION_002.md`.
Core follow-up fixes were committed/pushed as
**d4fad699a5da11cc3e6847a55040589642cf8a35** (17files; `git show --stat d4fad69`).

Performance now groups by league, lane, exact model version/commit/code hash,
conditioning and period/OT. History includes past captured forecasts while
retaining their lane and avoiding a completion claim from start time alone.
31 frontend checks and local Chromium1440/390/320px passed, including real6/84/6
records and a clearly synthetic mixed4-record/3-group fixture. This follow-up UI
is branch-only; the public site remains the approved002a6b9 implementation.

New `nba_inputs.py` and12 focused tests implement a bounded offline readiness
contract/CLI with exact event/version/player/team/source identity, hashes, clocks,
coverage and lagged complete counts. Structural success explicitly remains
NOT_ADMITTED, with no source authenticity/permission or prospective producer
claim. No capture, forecast or source network request is made. Actual diagnostic
commands and limits are in `docs/PREGAME_INPUT_READINESS.md`; current172 Python
tests and synthetic demo passed at that checkpoint; final suite now passes177.
New evidence:
`evidence/data/2026-10-20-input-readiness.json` and the scoped clarification
`2026-10-20-input-readiness-v2.json`. The latter is authoritative: an archive
alone is not a prospective bundle; its old statistics can still be eligible for
a later future event when actual source observations precede that event's bounds.
No event-specific future-history timing audit is claimed. The readiness pilot's
20k rows/8MiB metadata cannot silently replace the complete26,645-row R0 cohort.

The retained-source discovery audit in
`evidence/data/2026-10-20-pregame-discovery.json` verified two original captures /
142,589 bytes without new HTTP. As observed October19, three games were scheduled
for October20 19:00Z,23:00Z and October21 01:30Z; exact ESPN IDs/start/team/status
were retained. No explicit roster/player boxscore or leader athlete IDs exist;
two injury IDs do not establish a pregame candidate universe. Source event-update
clocks remain unknown. Earliest **as-observed** T90 is October20 17:30Z and needs
fresh event/player/source revalidation before use; no scheduler or future issue
is enabled. Permission, complete input provenance and admitted current-T90
producer remain unresolved independently of prices.

A separate actual **event-specific history timing audit**, checked01:16:19 UTC,
now fills that earlier NOT_EVALUATED timing gap without changing either prior
diagnostic: `evidence/data/2026-10-20-future-history-timing.json`. All26,645 rows
were validated under the existing64MiB/100k importer, not truncated to the20k
readiness pilot. The reported October19 player/schedule observations precede all
three as-captured freezes/cutoffs; old event starts and reconstructed completion
bounds also pass. Status is only REPORTED_CLOCK_CONSISTENCY_PASS. Current event
status, selected-player universe, history freshness/lineage, source authenticity,
permission and current-T90 producer remain unverified; no future admission or
capture/forecast/grade was created. At audit time all three T90 windows were
still in the future. Independent metadata-only recomputation matched every
substantive report field;17 focused readiness/timing tests passed.

Additional commands actually run:

```bash
python3 -m multisport_lab.development_003 --input /tmp/nml-nba-audit/normalized.jsonl --output evidence/research/dev003-inventory.json --inventory-only
python3 -m multisport_lab.development_003 --input /tmp/nml-nba-audit/normalized.jsonl --output evidence/research/dev003-results.json --protocol evidence/research/dev003-protocol.json
python3 -m multisport_lab.nba_inputs archive-diagnostic --panel /tmp/nml-nba-audit/normalized.jsonl --source-receipts evidence/data/2026-10-19-source-receipts.json
python3 -m multisport_lab.nba_inputs history-timing --panel /tmp/nml-nba-audit/normalized.jsonl --source-receipts evidence/data/2026-10-19-source-receipts.json --discovery evidence/data/2026-10-20-pregame-discovery.json
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -m multisport_lab.publication --build-commit d4fad699a5da11cc3e6847a55040589642cf8a35
node web/tests/site-smoke.mjs output
python3 web/tests/browser_smoke.py output --screenshots /tmp/nml-followup-final-ui
```

Next concrete work: review/land this separate follow-up only under its own exact
head authorization; revalidate the first as-observed event401909088/start19:00Z
and permitted selected-player/history source route before17:30Z T90. That clock
is a captured schedule assumption, not a currently verified deadline. Establish
the admitted producer/full history budget/provenance first; do not backdate an
issue, treat two injury IDs as a roster, or schedule a collector. Keep future
statistical grades separate from later venue financial settlement. Research next
needs independently frozen tail/coverage and confirmation guards; favorable
development CRPS does not promote K0 or unblock the precise-duration REB design.

**PR #3 is merged and typed v2 is deployed.** The user approved only head
`2d30ae98b20918bc97ea9eda4578ef0c8d509d71`. A fresh guarded watcher confirmed
that exact head ready, clean/mergeable, build passed, no pending checks, no
missing required reviewers and zero unresolved threads. The canonical helper
used policy digest `70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df`,
normal merge method, no admin/bypass/force-push, and the exact-head merge watcher
observed MERGED. Actual main merge commit:
**`002a6b994c862c758f1d7c8199831c75eff761af`**, merged 2026-10-20 00:59:09 UTC.

Live site: https://nicknicky19.github.io/Nicks-multisport-lab-project/ .
[Workflow39350851916](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39350851916)
completed successfully; build/deploy passed, deployment completed00:59:52 UTC.
System-CA HTTPS returned200 for root, manifest, NBA asset and seven static assets.
The served build commit is the exact main merge above; every static asset matched
`git show 002a6b9:web/<asset>` bytes. Public snapshot:
`45f9c2d7cf10baf00ace7b399f948e91d95c0e14fc5dbf494b8191af24ce7ae5`.
Manifest raw SHA256:
`957520ca4128a3c86c0d64fdd1f50bf5a682cfdb26f37a0cd8a57c9d7b392cc6`.
NBA asset151,222 bytes, SHA256:
`e33696949bb60d07643682748701011f864930919dccde6ba270d639b4c54789`.

Independent public Chromium154 checks,01:01:39.714719–01:02:10.831386 UTC,
passed1440px desktop/390px/320px mobile, all seven routes/direct reloads,
84 PMFs across six original bundles, all14 category filters, six separate
statistical grade records and exact event/cutoff/actual-issue/grade identities.
Upcoming has no forecasts and three specific missing-input/issuance reasons.
SINGLE/SELECTED/ALL scopes, every2–6-leg size and all three directions passed
45 builder combinations, with zero admitted candidates, NO_ACTION and Not issued.
No JS errors, failedHTTP requests or URLs outside the repository prefix occurred.
Browser trust used only the process-local configured-proxy CA SPKI pin;
independent urllib used verified system HTTPS. No persistent trust/HOME changes.

All18 original ledger records and exported bundles/grades match committed main
bytes and clocks. These are six **historical reconstructions** issued October20
for November24,2025 games, with retrospective source observations and statistical
forecast grades. No genuine future forecast, actual issued/settled paper ticket,
financial settlement, qualified pick or confirmatory model quality is claimed.

Exact commands, workflow jobs, public hashes, original record clocks and browser
results: `evidence/deployment/2026-10-20-pr3-pages.json`. Deployment changed main
through the merge only; this status follow-up changes HANDOFF_STATUS.md,
PROJECT_CONTEXT.md, README.md, docs/VERIFICATION.md, MANIFEST.sha256 and the new
deployment receipt. Existing R0/DEV002/eighteen ledger receipts are unchanged.

Commands actually run:

```bash
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_watch.py --target /workspace/Nicks-multisport-lab-project=3 --mode until-actionable --interval 15 --timeout 180 --cursor /tmp/nml-pr-completion/pr3-cursor.json --observations-file /tmp/nml-pr-completion/pr3-observations.ndjson --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_land.py --repo /workspace/Nicks-multisport-lab-project --pr 3 --head 2d30ae98b20918bc97ea9eda4578ef0c8d509d71 --mode auto --method merge --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_land.py --repo /workspace/Nicks-multisport-lab-project --pr 3 --head 2d30ae98b20918bc97ea9eda4578ef0c8d509d71 --mode auto --method merge --policy-digest 70b3b0605cddc6f2e6abe9331942e469e32758fbc1abb1474b3af09fdda825df --confirm --pretty
PATH=/tmp/nml-pr-completion/bin:$PATH python3 /tmp/nml-pr-completion/pr_watch.py --target /workspace/Nicks-multisport-lab-project=3 --await-merge 2d30ae98b20918bc97ea9eda4578ef0c8d509d71 --await-merge-mode auto --await-merge-since 2026-10-20T00:59:10.831382Z --mode until-actionable --interval 10 --timeout 180 --cursor /tmp/nml-pr-completion/pr3-cursor.json --observations-file /tmp/nml-pr-completion/pr3-observations.ndjson --pretty
git fetch origin main
git switch main
git merge --ff-only origin/main
git switch -c implementation/recovery-and-evidence-groups
```

Read-only workflow/HTTPS/browser commands and their exact programs/outputs are
retained in the deployment receipt. Main's workflow reran142Python/25frontend
tests and demo/build successfully; deployment verification did not rerun any
statistical evaluation or generate new forecasts/outcomes.

Next package is isolated on **implementation/recovery-and-evidence-groups**,
based on002a6b9. Carry both user review findings: interrupted publication summary
must preserve original outcome clocks and validate every referenced record;
Performance must separate lanes/models and History must describe past prospective
records accurately before those records are admitted. Bounded coherent NBA
development and offline pregame-input readiness work continue; no new paid
service/signup/key, source collector, NFL/MLB mutation or prospective result.

## Previous implementation checkpoint — 2026-10-20

PR #2 was reviewed and merged through the guarded workflow at authorized head
`05643e1f9f3a60c457357b301d3021f670629b70`; main advanced to
`e9bfa4ce7ec07b57dc5688bd592fd2e61d45f7ba`. New work is on
`implementation/typed-research-ledger` with one integration owner.

Implementation package committed/pushed as **900a7df5ed5270ec6e32054cfa7e6bb2bf29dec7**
(58 files; exact inventory: `git show --stat 900a7df`).
[PR #3](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/3) is open.
[GitHub build39347811263](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39347811263)
passed for that exact head; deploy was skipped by the non-main guard. Guarded
watcher reported ready, clean/mergeable, zero unresolved review threads, no
auto-merge configured. A documentation-only follow-up records this checkpoint.

**Remote durability verified:** independent fresh HTTPS checkout of this same
repository at900a7df matched all18 original record files /175,190 bytes. An
isolated fresh Python process loaded the checkout's modules, blocked reads of the
integration/raw-data directories and recovered every schema/hash/reference/grade
and original clock with a missing raw input path. No forecasts were regenerated.
Exact commands, per-file hashes and readback clocks are in
`evidence/research/2026-10-20-remote-ledger.json`; verification completed
2026-10-20 00:29:44.860776 UTC. Persisted local-receipt labels remain honest;
this separately observed remote Git checkpoint establishes retention. It is not
source authenticity, historical as-of evidence or genuine future issuance.

Current published main is **e9bfa4ce7ec07b57dc5688bd592fd2e61d45f7ba**:
[workflow39345735154](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39345735154)
build/deploy succeeded, deployment completed 2026-10-20 00:07:45 UTC. Public
root/manifest/NBA asset/app modules returned HTTP200 with verified HTTPS and
matching commit/hashes at00:23:44 UTC. See
`evidence/deployment/2026-10-20-pr2-pages.json`. This is deployed **v1**; the new
typed feature remains branch-only until its separately verified rollout.

Import findings A/B are fixed in **`cde185088f032db587e1fb10845cd84541ef0a8b`**:
`multisport_lab/nba_data.py`, `multisport_lab/offer_import.py`, their tests and
`docs/NBA_IMPORT_VALIDATION.md`, `docs/SLEEPER_IMPORT_VALIDATION.md`.
The exact reproducers failed before fixes and pass after; 101 Python tests and
synthetic demo passed. FGM must equal FG2M+FG3M whenever known, and a Sleeper
player identity requires matching explicit row/option player subject types.
Recognized teams are classified separately; missing/conflicting types diagnosed.

The retained 26,645-row panel has zero FGM component contradictions, and every
NBA subject in the prior real Sleeper sample explicitly says player. Neither
finding establishes corrupted saved evidence. Frozen R0 protocol/pilot receipt
bytes remain unchanged; no original pilot evaluation was rerun.

Typed exports, immutable issuance/outcome/grading records and frontend v2 are
implemented on this branch. Python/frontend validate the same fourteen-category
contract, period/OT, exact identities, microsecond clocks, PMFs and scores. Six
deterministically selected **historical reconstructions** were actually generated
2026-10-20 00:21:42.792328–00:21:48.758578 UTC for three 2025-11-24 games. Their
already exposed outcomes make these engineering examples, not a new holdout.
Eighteen create-only ledger receipts total 175,190 bytes. Restart/readback and
idempotent recovery preserve every original clock/hash; commit/push/fresh remote
readback is verified separately above. No actual future issuance,
paper-ticket outcome or financial settlement exists.

The static build reads saved records without running a model or fetching sources.
History has 84 marginal PMFs and six separately scored forecast records. Upcoming
explains that no admitted pregame candidate universe/observed-input producer and
genuine T90 capture exist. Current R0 explicitly rejects REAL_TIME issuance.
Active correction chains prevent superseded forecasts/outcomes/grades from being
double-counted; original receipts remain immutable and readable. The builder
retains scopes, 2–6 legs, all directions, smaller-ticket/NO_ACTION behavior.

DEV002 was frozen before one run: eight full UTC weeks, 16 fixed games /338
appearances, all 13+PA, fixed R0 versus league-only L0, shared T90/daily freeze,
reconstructed start+24h history and 2,000 paired week-bootstrap draws. Runtime
156.871699 seconds; peak RSS 96,232 KiB; no post-score exclusions/tuning. R0 CRPS
was descriptively lower in 13 categories; TD worsened (only one TD observed),
delta +0.0002771724865 with 95% week CI [0.000001325405,0.000587670881]. PR had
one zero-support log outcome in both models, so infinite aggregate log loss was
retained. These sparse selected games establish no confirmatory quality or
product qualification. The separate exact-duration REB experiment remains blocked.

OFFER-PILOT-002 used four bounded ordinary GETs, all200, 3.367 MB. The **correct
full inherited NBA `propBets` route and both declared pages** returned 1,135 ESPN
items, 48 type/name families, 12 requested families plus PA (TOV absent this
event). Provider ref verified DraftKings; prices exist but side, period/OT and
settlement meaning remain unresolved, and 138 update clocks exceeded capture.
Sleeper returned 675 NBA rows /1,350 options with matching player subject types,
nine families; absent families are snapshot-specific. Zero complete usable
quotes, qualified contracts/tickets or source-automation permission are claimed.

Exact package file inventory is `git diff --name-status cde1850 900a7df`: new typed forecast,
ledger, fixed-publication command, DEV002 modules/tests; `records/`; publication
and web validators/renderers/tests; capability/inventory and research docs; new
offer/development/publication receipts. See `docs/FORECAST_CONTRACT.md`,
`docs/DURABLE_LEDGER.md`, `docs/REFERENCE_PUBLICATION_002.md`,
`docs/NBA_DEVELOPMENT_002.md`, `docs/OFFER_PILOT_002.md` for exact contracts and
source/execution hashes. Original R0 receipt bytes remain unchanged.

Current package verification: 142 Python tests, synthetic demo, 25 frontend tests,
artifact checks and actual-history Chromium at 1440/390/320px passed. Actual
artifact was 151,222 bytes after the source-description refresh, below512 KiB.
Final committed900a7df artifact/Chromium checks passed; all seven routes/reloads,
all84 PMFs, category filtering, exact
event/cutoff/issue IDs, grades/NOT_EVALUATED, empty future and builder scopes were
checked. An independent read-only review checked actual source rows, cutoff
input hashes, model code, ledger recovery and bootstrap arithmetic without
rerunning old R0 or DEV002 forecasts. These are distinct evidence lanes.

Commands used for this package (plus the earlier required checks below):

```bash
python3 -m multisport_lab.development_002 --input /tmp/nml-nba-audit/normalized.jsonl --output evidence/research/dev002-results.json --protocol evidence/research/dev002-protocol.json
python3 -m multisport_lab.record_reference --input /tmp/nml-nba-audit/normalized.jsonl --model-commit cde185088f032db587e1fb10845cd84541ef0a8b
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -m multisport_lab.publication --build-commit cde185088f032db587e1fb10845cd84541ef0a8b
node web/tests/site-smoke.mjs output
python3 web/tests/browser_smoke.py output --screenshots /tmp/nicks-multisport-real-research-002
python3 -m multisport_lab.publication --build-commit 900a7df5ed5270ec6e32054cfa7e6bb2bf29dec7
python3 web/tests/browser_smoke.py output --screenshots /tmp/nml-final-typed-900a
```

The final browser command initially lacked sandbox localhost socket access;
rerunning with network-enabled execution passed. No application fix or trust
store change was required. Remote readback used `git clone --depth 1
--single-branch --branch implementation/typed-research-ledger <existing-origin>`
and the isolated verification program retained in its evidence JSON.

Remaining: publish this feature only after its PR/checks/authorized landing and
main Pages verification. Current live
site and deployment PR #2 are separate from local typed v2. Next research task is
a new frozen challenger protocol with broader/sparser-category guards and an
independently unexamined confirmation window; next future-input task is a permitted
observed pregame universe/capture producer, not relabeling an archive. Exact
provider semantics/identity/rules and ongoing permission remain admission blockers.
Ledger limits are 512 receipt files /32 MiB total /4 MiB per file, checked before
new writes and before recovery decoding. Identical retries work at capacity;
expansion needs a versioned retention decision rather than deleting originals.

Next concrete integration task: obtain the new PR's exact-head landing approval,
use the guarded helper, observe merge, then verify main build/deploy and public
typed manifest/asset hashes. PR #2 authorization was used only for PR #2. Until
then the live v1 site and locally/GitHub-tested typed v2 branch are distinct.

## Prior implementation and deployment history

- Exact repository: `NickNicky19/Nicks-multisport-lab-project`.
- Observed starting `main` / `origin/main`: `de86e92352f0fb5a76831275f6de6b256ce05434`.
- Implementation commit: **`243bc9e495f25906216f1a438cb060ec64de3f7c`**.
- Landed branch: **`implementation/nba-foundation`**.
- [PR #1](https://github.com/NickNicky19/Nicks-multisport-lab-project/pull/1) merged
  on 2026-10-19 at 23:23:30 UTC, after the user explicitly requested deployment of
  its exact head `6c6647108a7e807046aecc5ce93e28dda7b95618`.
- Deployed `main` commit: **`5d19fa344de5ceaa6e7cc550f0ac8ac832458202`**.
  Guarded helper/watchers verified ready → landing requested → merged, with a
  normal merge commit preserving history, no admin bypass or force-push.
- This deployment-record update is on `docs/pages-deployment`; it does not alter
  the deployed application or the source/model/product qualification gates.
- Earlier feature-branch CI revision: `70b74ed49c458fbcc61715df0d26a3f95c983b15`.
  Both [branch run](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39339596935)
  and [PR run](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39339634821)
  completed successfully, including checks, build and artifact upload. Deploy was
  **skipped** by the non-main guard at that earlier checkpoint. The main run and
  completed deployment are recorded in the verified Pages section below.
- Workspace originally had no project checkout. Cloned the existing remote into
  `/workspace/Nicks-multisport-lab-project`; initial tree clean, no workflows.
  Re-fetched before integration: remote main remained at the starting SHA.
- No reset, older ZIP import, replacement remote, force-push or external NFL/MLB
  writes/session contact/workflow triggers occurred. Original bootstrap
  `042bedaa73e36033eb30885af06c79bea0bd4f6b` remains ancestry/provenance only.
- One root integration owner. Bounded data, offers, baseline, frontend, paper and
  independent-review agents completed their packages; no recurring agents/jobs.

## What changed

`git show --stat 243bc9e495f25906216f1a438cb060ec64de3f7c` is the exact file list
(50 files). Main implementation groups:

- `multisport_lab/nba_data.py`, `scripts/prepare_nba_panel.py`: namespaced data,
  DNP/zero/missing distinctions, schedule joins, field audits and offline panel replay.
- `multisport_lab/baseline.py`, `research_pilot.py`: complete-line empirical R0,
  same-outcome scoring/sums/DD/TD, all 13 requested categories plus PA, timing and
  per-category development diagnostics. No independent marginal splicing.
- `multisport_lab/offer_import.py`: bounded authorized local JSON imports,
  observed Sleeper shape, exact decimal/provenance checks and explicit diagnostics.
- `multisport_lab/paper.py`: 2–6-leg manual research contracts, common clock,
  scope/direction/eligibility/horizon gates, supplied terms/joint-state arithmetic,
  six-first complete-ticket assessment with smaller sizes/NO_ACTION.
- `multisport_lab/publication.py`, `web/`, `.github/workflows/pages.yml`:
  bounded content-addressed research catalog export, responsive seven-view UI,
  shared SINGLE/SELECTED/ALL scope, artifact checks and dependent Pages workflow.
- `tests/`: concrete integrity/timing/identity/payout/coherence/export risks.
- `DATA_FEASIBILITY.md`, `docs/{DECISIONS,BASELINE_REFERENCE,OFFER_INVENTORY,
  PAPER_CONTRACT,PUBLICATION_SCHEMA,UI_NOTES}.md`, `evidence/`: decisions and
  real aggregate evidence. Configs, README, verification/source/website docs and
  checksums updated. Raw source responses are excluded from Git and site output.

## Evidence lanes and actual results

| Layer | Observed result | Limits |
| --- | --- | --- |
| Original software baseline | 28 tests passed; synthetic demo exit 0 | No statistical evidence |
| Final local software and CI | **94 Python tests**, **14 named Node tests**, demo, checksum and whitespace checks passed; branch and PR check/build jobs succeeded | Synthetic checks establish specified behavior only |
| Real statistical data | 34,883 roster rows audited; 33 invalid identities quarantined; strict schedule joins; one primary game reconciled on 300 count comparisons and 27 participation states | One ending-year archive; primary reconciliation covers one game; no verified historical feature clocks or ongoing-use rights |
| Reproducible panel | 26,645 source-stage-2 standard-team complete appearances; offline replay reproduces **14,720,351 bytes** and SHA `489b7148db26cc68e3096cacc1c6960d2b7652d0a82755c215efbd6a96876c8c` | DNP/unknowns not zeros; 104 rounded-zero appearances retained; source stage2 can include Cup final |
| R0 development evaluation | Frozen before scoring; 200 appearances/200 players/nine games, actual date 2025-10-28, 16 cold starts, two rounded-zero appearances; 22.776781 s / 77,204 KiB | Registered Oct28/29 had 411 candidates; 211 omitted by fixed upfront cap; no post-score exclusions. Historical appearance-conditioned development only, no holdout/promotion |
| Per-category results | All 13 + PA scored separately; PTS RPS 4.267494, REB 1.661492, DD Brier 0.070140, TD Brier 0.002640; complete table/interval/zero/log diagnostics retained | Unseen-support infinite log losses retained. DD 18 positives, TD one positive: no rare-event qualification or aggregate accuracy claim |
| Actual offers | Sleeper: 657 NBA rows / 1,314 options / nine observed families. ESPN current Draft Kings label and game/team prices observed; attempted player route 404 | Four requested families absent only in this snapshot; complete paging, period/OT/start/crosswalk/entry rules unverified. Zero complete actual contracts/quotes/qualified candidates |
| Website local | Built under repository prefix; Chromium 154 desktop/390px/320px, seven routes/direct reloads, scopes/builder, errors/hash/retention checked | Research inventory and empty collections only; no public forecasts/picks or qualified tickets |
| Future paper evidence | No issued paper ticket, completed future grade or return | Real offer capture is not a frozen model/ticket/settlement record |
| Product qualification | **Unavailable**; production/live/priced-selection gates disabled | Generic supplied terms and independence assumptions do not certify providers |
| Deployment | **Deployed and public HTTP/browser verified** at 2026-10-19 23:25:46 UTC; main build/deploy succeeded | Research inventory and empty states only; no model/product qualification follows |

Exact source routes/clocks/hash/missingness/budgets: [data report](DATA_FEASIBILITY.md)
and [offer inventory](docs/OFFER_INVENTORY.md). Full results and protocol:
[reference report](docs/BASELINE_REFERENCE.md),
[pre-scoring receipt](evidence/research/r0-protocol.json),
[aggregate pilot receipt](evidence/research/r0-pilot.json).
The run occurred on a dirty implementation tree based on the handoff SHA; the
receipt preserves exact executed source hashes, which match the committed files.
No score/evaluator code changed after results. It does not backdate issuance.
Independent review reproduced schedule joins, actual offer import counts, receipt
integrity, code hashes and all category sample counts without rerunning scores.

## Earlier Pages verification — 2026-10-19

Live research site: **[Nick’s Multisport Lab](https://nicknicky19.github.io/Nicks-multisport-lab-project/)**.
[Main workflow 39341268746](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/39341268746)
succeeded in build and deploy; deployment completed 2026-10-19 23:23:58 UTC.
Root, manifest and NBA asset returned HTTP 200 using system-verified HTTPS. The
served manifest identifies main commit `5d19fa344de5ceaa6e7cc550f0ac8ac832458202`,
snapshot `ea7d3bb77ad9e112f8f0f5d5522c01d0ff3f7362869b659cd3e0a1130da84019`,
and its NBA asset hash matched. The owner’s GitHub Actions source setting resolved
the earlier integration-only setup blocker; no further Pages setting is pending.

Independent public Chromium checks passed desktop, 390px and 320px, all seven
routes/direct reloads, repository-prefix assets, shared scope, all 2–6-leg sizes
and three direction modes with honest NO_ACTION/not-issued states. Public QA used
a temporary process-only exception pinned to the configured proxy CA for browser
rendering, with independent urllib HTTPS verification. No persistent trust or
HOME change occurred. Full bounded evidence:
[evidence/deployment/2026-10-19-pages.json](evidence/deployment/2026-10-19-pages.json).
No statistical evaluation, quotes, qualification or future paper outcomes changed.

## Earlier commands actually run — 2026-10-19

From this repository root (raw-file paths are local, not durable storage):

```bash
python3 -m unittest discover -s tests -v
python3 -m multisport_lab.demo
node --test --test-isolation=none web/tests/*.test.mjs
python3 -m multisport_lab.publication --build-commit "$(git rev-parse HEAD)"
node web/tests/site-smoke.mjs output
python3 web/tests/browser_smoke.py output --screenshots /tmp/nml-final-ui
sha256sum --check MANIFEST.sha256
git diff --check
```

The exact one-time pilot invocation is retained in `r0-pilot.json` and copied in
`docs/BASELINE_REFERENCE.md`; do not re-run it to select a better result or replace
its create-only receipt. Inventory-only validates inputs without scoring. The
preparation command and exact byte-for-byte replay appear in `DATA_FEASIBILITY.md`.
Actual local offer import returned `partial: 1314 observations, 0 diagnostics`;
zero qualification. The audit used ordinary bounded public GETs with no new key,
account, paid service or access bypass. No collector/scheduler was enabled.

## Earlier next tasks — superseded by the current checkpoint above

1. **PR #1 is merged and its research site is deployed.** The deployment record
   is a documentation-only follow-up; it does not require a new application rollout.
2. **Pages setting complete:** Source is GitHub Actions, HTTPS enforced, and
   workflow plus public manifest commit/hash/routes verified. Preserve the checked
   static artifact path and main-only deployment guard for subsequent releases.
3. **Next local implementation package:** version typed event/forecast records
   for research-only static export, retaining exact identities, real issuance,
   input hashes, conditioning and independent gates. Current v1 deliberately
   rejects all nonempty observations. A browser draft is not an evidence ledger.
4. **Source/product blockers:** permitted complete full-game captures, identity
   crosswalks, paging/period/OT, actual payout/settlement/eligibility and durable
   authorized future capture retention. Reviewed source terms do not establish
   ongoing automated access; use authorized local capture import meanwhile.
5. **Scientific blockers:** REB duration/share protocol remains proposed: rounded
   minutes, incomplete precise duration coverage and unfrozen confirmation guards
   prevent B0/B1/C1 execution. R0 has finite tails, no role/pace adjustment or
   participation/cross-player model. Establish new frozen development/challenger
   and genuinely unexamined/future confirmation protocol before accuracy claims.

Keep current raw/normalized files under `/tmp` or ignored `.local-data`; they may
vanish with this environment. Public summaries and immutable hashes survive in
Git, but they are not a signed source or a durable raw-capture store. Preserve all
13-category and future-sport goals, and leave the independent NFL/MLB projects
untouched. Future outcomes must be appended when events actually occur.
