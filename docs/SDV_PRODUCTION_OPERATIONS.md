# Recurring NBA daily-snapshot operation

### October 28 current-run metadata recovery (review candidate)

Native run **40606294434**, prepare job **122546511049**, rejected its actual
current-run API response at **00:03:52.691932 UTC**. The retained original
response really says `queued`, with a null conclusion and the correct run,
attempt, main revision, workflow and actor; the job was already running.
This is separate from the archive failure in run **40580788661**. Neither run
issued forecasts or completed grading/publication. See the dated operational
evidence; the old observations and records remain unchanged.

The forward repair permits one same-run metadata recheck, after one second,
only when the first response passes every existing authority check except
for its `queued` status. The public authorization validator still requires
an actual `in_progress` response and null conclusion. Conflicting identities,
terminal states, malformed bodies and failed requests do not grant authority.
Two reads that both say queued still stop. A recheck is an initial bounded
handling policy, not proof that GitHub will update its status within one second.

Both actual responses and their distinct capture clocks must fit inside the
existing **640-KiB** report-observation budget. Before the second GET, reserve
space for its maximum bounded response and the retained first response. An
oversized observation stops rather than discarding evidence or raising limits.
Interruption preserves the first observation; an omitted observation sink
cannot request queued-response recovery. No recovered authorization alone
becomes an issuance capability. The existing source binding, actual phase
clock checks, cohort, freshness, ledger/storage limits and two-attempt GitHub
ceiling remain unchanged. There is no new scheduler or provider request.

The exact release head, checks and independent review are recorded on PR #28.
This remains review software until separately approved and deployed. Successful
synthetic recovery does not establish a subsequent real scheduled success,
timely genuine issuance, public delivery, statistical accuracy or settlement.

### October 27 archive and publication recovery repair (review candidate)

The October 24 forecasts were genuinely issued and published. Later October 25
workers reported independently recovered outcomes and grades, but subsequent
archive-response failures stopped the native coordinator. The public manifest
observed October 27 at 17:55 UTC has no production channel; its last export clock
is October 25 at 21:02:56 UTC. This is a delivery failure, not evidence that the
forecasts were accurate or inaccurate. Preserve the earlier dated checkpoints.

The new transport error retains only HTTP status, redirect hop, read-attempt
number and the exact public content-addressed reference. It never prints signed
URLs or arbitrary server bodies. A full original-record recovery actually
reproduced **HTTP 503** on the canonical own-repository archive route. Older
generic hosted errors did not preserve their statuses; their causes remain
unknown. One same-route retry is now permitted only for 429/500/502/503/504,
with a one-second pause and the existing `github_transport_attempts = 2` ceiling.
403/404, unknown status, unsafe redirects, timeouts and byte/hash failures do not
retry or switch transports. Sports-provider requests still have **zero retries**.
Every request and elapsed second remains charged; original and remote completion
deadlines, prospective admission, source freshness and missed windows are unchanged.

The same actual catalog also exhausted one reader's 1,000-action guard while
replaying 23 ledgers. Publication now uses a new cold reader for **each immutable
shard**, including its registered-source validation, as worker recovery already
does. No used client's counter is reset. The 1,000-action client ceiling and
512-record / 32-MiB shard ceilings remain unchanged. The whole-publication bound
is now explicit: at most 1,024 shards, each with at most 1,000 transport actions.
Cold scopes repeat some shared-source reads. Diagnostic observers report each
scope and the aggregate, including failed scopes; the parent's empty counters
are not a measurement of total recovery. This bounded distribution does **not**
establish maximum-scale throughput within hosted time limits. All typed checks,
original source bytes, probabilities and stored timestamps remain required.

Before a main Pages build, `scripts/restore_pages_artifact.py` can seed the existing
strict publisher fallback from this repository's previously successful main
Pages artifacts. It checks at most 16 runs and downloads at most eight candidates,
validates the original build identity, file hashes and typed production records,
and extracts only allowlisted ordinary data files. ZIP, TAR and extracted data
are each bounded by the existing 512-MiB public-artifact ceiling; individual data
files remain at most 1 MiB. The absent-output precondition bounds restoration to
1.5 GiB of artifact files; temporary ZIP/TAR copies are removed before building.
This is temporary fallback, not durable original-record storage. Expired or absent
artifacts produce `NO_VALID_PRIOR_PAGES_ARTIFACT`; no remote restoration is inferred.
The source archive remains the durable record. Artifact retention is unchanged.

A populated verified prior production snapshot cannot be replaced by an empty
success when the prepared operating registry is missing. A rejected update keeps
the old records and their exact data-generation clock, with an explicit retained
warning across date changes. The website's new publication time does not refresh
the retained capture, issuance, outcome or grading clocks. The six historical
bundles/grades and the separate offer/builder channels remain independent.

This candidate changes no model law, cohort or source-collection policy. It does
not backfill missed forecasts or complete a failed peer outside its original
window. OPS002, PROS004, S0, the missed pilots, their protected files and original
records, frozen comparisons and separate NFL/MLB projects remain untouched.
See the latest handoff for final checks, measured recovery cost, actual release
head and deployment status. Existing exact-head landing approval is required
for this separate repair; installing code and observing genuine delivery are
different evidence.

### October 24 retained-source repair verification (release pending)

Source `18ec769acf2f237eeba09aaa4e03b6a0caa04a44` passed actual hosted
**40083437405**: 17 input and 26 coordinator tests, each normally and under
optimized Python, plus independent recovery of the original archived capture.
The deployed parser's error reproduced; the repaired DEVELOPMENT_ONLY replay
retained all 1,206 schedule and 516 roster rows and validated the complete
11-game/382-candidate/32-shard target-date plan and all input replays. No
forecast was generated, no production record was written and no new provider
request occurred. All 18 archive reads were against this own repository.
Current required full CI and exact-head release remain separate gates.

No new production fields/records or budget increases accompany this repair.
A runtime candidate without usable fixed history still needs its existing
explicit exclusion; roster membership never establishes appearance or health.
See the new focused proof and latest handoff before relying on the code.

### October 24 release and forward source/restart repair

PR #22 is merged as `f06735974a388fa9e1a39e0815341de889cc25ae`, deployed by
Pages **40075629451** and independently publicly verified by **40080319441**.
The dated candidate checkpoints below are retained as history, not current
deployment claims. The first native new-main run **40080779828** actually
failed during full-season team validation after a six-GET capture; it issued
zero forecasts and kept its originals. See the latest handoff and linked
structured deployment/source evidence for actual clocks and counts.

The forward repair on `implementation/sdv-publisher-identity-recovery` is a
review candidate. The retained schedule has six December TBD/TBD source rows
with exact IDs `-1`/`-2`. Their team identities can be deferred only when all
other source checks pass and their UTC game date is strictly later than the
selected date. Every raw row is retained and included in outside-date counts;
no sentinel may enter a normalized event, selected date or forecast. A raw
import without selected-date context stays strict. Unknown/mixed/reversed
IDs, changed labels, conflicting event UIDs/times and duplicate IDs reject.

A planning restart first authenticates the earliest exact same-date
`CAPTURED` PLAN source pack, preserving original clocks and request counts.
It does not collect again, silently select a later revision or reset the
two-attempt budget. Current actual planning clocks, planning/freshness gates,
runtime checks, source roles, reservation/request linkage and subsequent
archive/shard reservation remain required. A missing/corrupt/stale original
or closed window stops without replacing it. An already admitted daily plan
never changes. The new normalizer/coordinator bytes are included in the
existing producer binding; R0/K0 laws, normalized schemas and limits stay fixed.

### October 23 delivery repair candidate (not deployed)

The live application is rendering; Upcoming is empty because zero genuine
production forecasts have been delivered. A fresh public verification retained
all six readable historical bundles and six grades, direct History refresh,
source IDs and desktop/390-/320-pixel layouts. Current main remains `ef9e270`.
Actual native starts include 09:46:44, 14:28:56, 18:38:52 and 21:42:01 UTC on
October 23; no start was observed in the 13:00–14:00 planning window. These
observations do not establish the cause of an absent cron execution. Exact
responses and the public asset/browser proof are retained in
`evidence/operational/sdv-delivery-diagnosis-20261023.json`.

The proposed registered v2 policy is
`3ea45e39dddee1222a04d2998003ec90f7241f59f2e0a721b2fba128ad97f4ed`.
It applies only to UTC game dates from **October 25, 2026**. V1 and the missed
October 24 planning result remain unchanged. V2 planning is the previous UTC
calendar date, **00:00 to strictly before 21:30**; its first possible window is
October 24 00:00–21:30 UTC (October 23 19:00–October 24 16:30 CDT). This is a
future operating registration, not a change to either frozen study or pilot.
No actual event/cohort or capture/issuance time exists until permitted complete
schedule/roster originals have been captured, normalized and independently
recovered into the immutable plan.

The same `nba-operations.yml` coordinator retains its global writer lock. Its
short preparation step can retain a bounded HOLD inventory for entire event
cohorts. One capture job owns the registry and provider requests; waiting shard
jobs only read the independently recovered registry, prepare their exact fresh
input and generation intent, wait on their actual clock, then call the existing
T90 issuance path. No future input reference is invented when a HOLD is made.
The new producer-binding v2 pins all 36 executing files; legacy 34-file bindings
remain recoverable but cannot impersonate the new executing source.

The capture window T150–T90, automatic new-capture stop at T105, generation and
readback T90–T75, 300-second original latency, 36-hour publisher age, all source
budgets, exact history, mathematical laws and participation conditioning remain
unchanged. A new download does not refresh old content. Workers use one retained
working state and original input binding. An unresolved OPEN attempt cannot be
silently regenerated. Missing, late, failed or partial originals remain factual
evidence. No late execution, subject substitution or backfill is admitted.

Each held process has a hard 350-minute horizon and 30-second local wakes.
There are at most 16 held shards, each at most 16 players, admitted by complete
event cohort; larger whole-event batches are explicitly excluded from that hold,
not truncated from the plan. Each worker has at most 96 remote head probes and
16 cold registry readbacks; unchanged heads do not fetch archive objects. The
capture process has at most 72 five-minute refreshes, 24 fifteen-minute
publication checks and 16 retained-input recovery attempts per cycle. Provider
failures do not become automatic HTTP retries. Recovery/publication failures
must remain visible while unrelated timely captures continue.

A 16-worker batch plus its capture job can consume up to **5,950 runner-minutes**
before preparation/grading/finish overhead. These are existing standard public
GitHub Actions runners, with no new service or account. This is a finite upper
bound, not measured hosted throughput or a guarantee of future cron delivery.
A delay longer than the available hold coverage, runner queue, concurrency,
source failure, stale release, quota or required readback can still exclude an
event. Actual starts and forecasts must be verified after release.

Final-source checking for v2 is independent of the old 13:00 UTC hour: admitted
original games must be at least four hours old; at most two source captures per
UTC day and at least ten hours between attempts are permitted. Actual finality
and complete verified player results remain mandatory. DNP remains unscored,
unresolved/nonfinal remains pending, and corrections append. V1 retains its
original final-source hour. Statistical grading never implies ticket settlement.

HOLD originals are at most 4 KiB each, at most 128 per complete daily plan:
512 KiB/day and 128 metadata objects, within the existing shared 512-MiB /
4,096-object reservation. They do not add shard ledger records. All actual
archive objects remain charged. Each shard still has 512 records / 32 MiB and
its unchanged complete role reservation; no probabilities or inputs are dropped.
The new source inventory adds 213 canonical bytes to each binding. Applying
that exact metadata delta to the retained hosted maximum forecast envelope of
32,201 bytes gives **32,414 bytes**, below its unchanged 65,536-byte ceiling.
This is a metadata-size projection using the frozen receipt, not another model
run. The 40-player synthetic v2 plan/input bodies measure 25,035 / 14,569 bytes.
The old hosted timing measurement is preserved and does not measure this new
waiting/connected operating path.

After exact-head release and separate approval of this future policy, the
reviewed workflow invokes `prepare`, `capture-held`, `work` and `finish` with
`--policy-version v2` on trusted main. There is no repository-variable switch,
new scheduler or daily owner click. Publication independently recovers the exact
records; active forecasts appear on Upcoming, completed ones move to History,
and actual statistical grades feed Performance. A pure metadata-only grading
selection step runs after capture and pregame workers finish, so grading binds
the current exact retained final source rather than a stale earlier matrix.
A failed hosted phase is durably recorded before its publication reconciliation. The website additionally shows
publication, last forecast-input capture and genuine issuance as separate clocks.
The website release alone cannot invent a missing forecast. Offers, private
prop-file storage, prices, EV and paper qualification are independent channels.

The **NBA-SDV-PRODUCTION-001 release and documented recurring scope are approved**.
PR #16 merged at `fd1b9f413e2e2fa92f598ac704539a4998932115`; Pages workflow
39781672740 deployed that exact build, with public byte/hash and desktop/mobile
verification. The actual default-branch API/YAML confirm the existing
`nba-operations.yml` coordinator is active on its quarter-hour cron. Installation
does not establish an actual scheduled run, fresh source capture or issuance.
The initial as-of observations and any later actual execution evidence are
recorded separately in HANDOFF_STATUS.md and the release checkpoint receipts.
The protected first daily cycle retains its separate owner launch, producer,
23 files, 19 original records and dated windows. OPS002, PROS004 and S0 remain
inactive. Nothing here backfills a missed forecast or establishes accuracy.

### October 22 late checkpoint: native runs failed; protected start missed

Read-only recovery at 23:08 UTC found one protected manual attempt at 17:43 UTC,
rejected as too early, and no valid launch during its 22:00–strictly-before-22:30
UTC window. That start window is missed. The later capture window does not extend
the owner-start deadline. Do not rerun, start late, replace its cohort or shift
its clocks.

Two actual native coordinator runs are now observed: 39826518040 and 39856046159.
Both failed before any source phase or genuine generation. The first exposed a
CLI module-identity defect: `python -m` minted its private capability in
`__main__`, while the coordinator checked the separately imported canonical
module. The candidate delegates CLI execution to that canonical module, retaining
the recovered-authority rejection. The second run reported a metadata mismatch;
the exact validation-time API body was not retained, so its mismatched field and
cause remain UNKNOWN. Do not relax the required running status or identities.

The candidate preserves bounded exact event/run response bytes in a versioned
execution-report observation before validation and reports mismatched field
names. An observation remains unverified until the existing strict checks pass;
recovery of that report cannot mint a capability. At most 32 KiB of event bytes
and 384 KiB of run bytes encode within a 640-KiB observation ceiling. The runtime
guard reserves two such observations (1,310,720 bytes) for retained and atomic
staging copies within the unchanged 2-GiB limit. This is report headroom, not a
new ledger/archive record or source allowance. Pre-coordinator authentication
failures remain stopped; this guard does not certify every filesystem byte in
that failure path. Failure artifacts are temporary; copied API/log evidence in
`evidence/operational/sdv-production-scheduled-failure-and-missed-first-cycle-20261022.json`
becomes Git-retained with this candidate.

The candidate fix requires its own exact-head review and landing decision. Its
focused tests do not establish successful hosted operation. The next registered
planning window remains October 23, 13:00–14:00 UTC, for the first eligible UTC
game date October 24. Actual source availability, event/cohort admission, timely
issuance/readback, public delivery and later final grading remain unproven.

## Source, population and clocks

Reuse the retained publisher README and the scoped reviews in
`evidence/data/2026-10-22-sdv-daily-source-review.json` and
`evidence/data/2026-10-22-sdv-final-statistical-admission-v1.json`. SportsDataverse
labels its public data-release store CC BY 4.0. Attribution, the license link,
ESPN/hoopR provenance and the Lab's modification notice accompany archived
sources and exported research. This admits the named public publisher releases;
it grants no direct ESPN access, provider-account access or betting settlement.

Only schedule, roster and player-boxscore CSV families are used. The seasonal
asset must actually exist in its original release response; its advertised
ID, URL, exact size, SHA256 and update clock must match the entire retrieved
file. No provider key, signup, login, wallet, paid service or trial is involved.
GitHub authentication is existing project access, separate from source GETs.
The old ESPN encryption/key design is unchanged and unused by this licensed
public-release archive.

The complete schedule CSV determines each **UTC game date**, rather than a
local-date scoreboard. Planning runs on the preceding UTC date at 13:00–14:00.
The first admissible game date is October 24, 2026. Every valid scheduled NBA
event and every active source-roster member of its two teams is included, sorted
deterministically. Inactive members, unscheduled events and unavailable team
rosters have explicit exclusions. The guard ceilings are 32 events per date,
64 subjects per event, and sixteen subjects per immutable runtime shard. A
ceiling violation rejects the inventory; it does not truncate it. Actual source
membership is not confirmed appearance, health, a starting role or minutes.

A daily plan freezes event versions, teams, starts, complete cohorts, exact
source originals, full-history reference, model/source binding and shard tasks
before inspecting forecasts or outcomes. Fresh shared schedule/roster capture
is T150–T90; automatic new captures stop at T105 to leave preparation margin.
Already captured original bytes may be recovered until T90, without another GET
or a replacement input. Both models reference the identical input receipt.
The input and generation intent must be independently recovered before T90.
Generation is T90–T75 and never at/after game start. Each original's generation
start through its required original readback is limited to 300 seconds.

Schedule and roster publisher age is at most **36 hours**, checked against the
exact consumed revisions throughout admission. This initial policy allows the
documented daily cadence plus twelve hours of publication delay; it is not an
estimated optimal threshold and does not satisfy the older fresh-input T90
protocol. Publisher upload, unknown upstream observation, our metadata/CSV
retrieval, normalization, generation, verification, local write, original remote
readback and proof filing remain separate clocks. Another download does not
refresh unchanged content.

## Models and qualification

R0 and K0 retain their original mathematical laws, parameters and causal rules.
Shared preparation avoids repeating unchanged historical work; equivalence
tests compare support, input hashes and every category with the original laws.
All 26,645 retained historical rows remain available, with the original
exclusions, reconstructed-availability limitation and April 14 historical-panel
cutoff disclosed. No training refresh, comparative scoring or frozen experiment
is performed by this operating package.

Every original has all thirteen requested categories plus PA, derived from its
complete coherent joint law. No probability atoms are removed. Distributions are
**conditional on appearance**. Missing injuries, lineups, upstream observations,
own-player history and workload limitations remain explicit. Forecasts, grades
and corrections never establish product qualification, ticket value or profit.
Offers, prices, EV and venue financial settlement are independent; the builder
retains its scopes, directions, 2–6 legs and NO_ACTION gates.

## Storage and admission

Future production uses its own explicit budgets. It does not consume the old
planning-only pool's remaining 25,400 bytes or raise either protected pilot's
limits. Each runtime shard still has **512 records / 32 MiB**. Its complete
reserved role allocation is **319 records / 9,609,216 encoded bytes**, including
two outcome versions, paired grades, correction links, post-action proofs and
64 bounded status records. A new production-only failure allowance reserves at
most eight unpublished files / 4 MiB; the complete maximum projection is
327 files / 13,803,520 encoded bytes, still within the unchanged 512 / 32-MiB
ledger. Actual files plus unused obligations are charged before every write.
Interrupted `.receipt-*` files remain charged, archived and recoverable as
unpublished forensic bytes; they are never counted as forecasts. At the failure
allowance boundary, new writes stop. Recovery preserves even an already-present
over-limit file; it cannot turn that state into permission for another write.

Exact source bytes are shared, losslessly chunked at 1 MiB. Content-addressed
GitHub Release objects use tags `nml-nba-records-v1-YYYYMM`. The December 10
recovery candidate supports numbered successors `-p01` through `-p99` under
the same exact calendar month. New assets roll over after an observed 900
objects to preserve headroom below GitHub's 1,000-asset limit. An ambiguous
write stays bound to the original reference and permit; independent readback
always verifies its exact bytes. Existing monthly and lifetime quotas include
all parts. [December 10 incident](NBA_DEC10_OPERATIONS_CHECKPOINT.md)
New receipt packs
contain at most 1 MiB of canonical bytes; later snapshots reuse original packs
instead of duplicating full history or forecasts. No asset is overwritten or
deleted. Monthly archive budget is **32 GiB**, lifetime budget **64 GiB**, with a
separate 100,000-object transport ceiling. These finite future-production limits
reserve every unused forecast/input/authorization/outcome/grade/correction/
status/proof role, bounded failure files, cumulative immutable full-snapshot
manifests, registry metadata and globally shared final-source captures.
The first 8-GiB draft allocation was insufficient and was replaced explicitly
before release approval; no protected pilot budget changes. A fresh shard's
conservative remaining archive liability is **71,647,232 B**, including a
128-KiB compressed ceiling for each possible new snapshot state. No-change
retries reuse the original object. Forty-five fresh shards per day across seven
days reserve 22,568,878,080 B; adding seven days' maximum shared final sources
(1,908,408,320 B), registry metadata (536,870,912 B), parallel headroom
(268,435,456 B), and 1 GiB of existing actual objects totals **26,356,334,592 B**,
below 32 GiB. This calculation establishes **byte headroom only**. The
100,000-object ceiling also reserves each unused receipt pack and snapshot,
shared source objects and metadata; it can prevent an inventory from being
admitted before its byte budget is exhausted. Server rate limits, response
sizes, action counts and actual execution windows can stop earlier too. This is
an explicit engineering envelope, not a promise of unlimited history, guaranteed
315-shard coverage, or measured hosted throughput. Actual admitted cohorts and strict recovered
capacity determine each new reservation; larger inventories reject in full
rather than truncating. Existing archived bytes are charged separately from
unused obligations. Cold workers receive the same authenticated global reserve
and a private new-write allowance; concurrent workers cannot spend a peer's
remaining liability. They stop new work before exhaustion; they are not an unlimited free
storage guarantee. Reaching a limit requires a new reviewed storage decision,
never silent growth or evidence deletion.

Runtime logical disk is capped at 2 GiB. Read-only coordinator/publication probes
materialize one independently recovered shard at a time, then remove only that
verified cache. Retained worker originals and unacknowledged partial states are
not cleaned up. Public production output is capped at 512 MiB, under the Pages
site limit, with 1-MiB date-partitioned pages and at most 1,024 pages. A browser
loads a selected date within 64 MiB. The site exposes seven UTC dates of full
records and dated archive pointers for older originals; metrics declare their
loaded date coverage. Projection failure does not erase records or stop otherwise
permitted price-independent statistical work.

Each shard has one normal-push records branch and a small `latest.json` pointer.
`records/sdv-production-index` holds a bounded small pointer to the exact
immutable registry bytes in the same archive. Routine no-change checks do not
append another full registry blob to Git. Registry originals consume the
explicit metadata/archive budget; older Git pointer commits remain independently
readable. Immutable source,
forecast, outcome, grade and correction originals remain in the archive. Fresh
Git object databases and independent archive readers verify bytes, references
and typed meaning before acknowledging recovery. There is no force push.

An original and its post-write local marker must be independently recovered
before the applicable deadline/latency limit. Proof metadata must itself be
durable before public admission; its later filing/readback is reported separately
and is not a recursive acknowledgment of itself. A late original remains
ineligible after restart. Missing proof remains unacknowledged. A timely original
whose proof filing completes later may become admissible when that proof is
actually recovered, without claiming the whole checkpoint finished on time.

## One scheduler and bounded work

The existing coordinator's proposed cron is `2,17,32,47 * * * *`. Actual GitHub
main run/event/actor/attempt/head/source bytes are authenticated. A recovered
authorization is evidence, not a fresh execution capability. A scheduled check
is not guaranteed to start on time. Every phase rechecks the actual clock; no
waiting process, second scheduler or early/late first-cycle dispatch is added.

The global lock is shared with the protected first cycle. Each worker retains
one shard and one writer. Pregame jobs precede catch-up grading so an old grading
queue cannot consume the issuance window. Matrices allow at most 128 due pregame
shards and 128 grading shards per pass; deferred grading stays explicit and
unacknowledged for the next check. At most sixteen shard jobs run together,
with at most two model workers per host.

Every capture first durably reserves six GETs, counting redirects, with **zero
HTTP retries**. Unknown interrupted requests consume their reservation. Limits
are 24 source GETs per UTC hour, 256 per UTC day, two planning attempts and two
input attempts per event. Complete inputs/cohorts cannot be rebound on retry.
Final snapshots are shared across pending events, at most twice per UTC day.
GitHub transport has its separate bounded limits; it is not a provider-request
budget. No request bypasses an access denial or automatic approval rejection.

Both laws preflight before writing a player pair. Checkpoints batch at most four
subjects/eight forecast references. Before generation, an OPEN attempt is
independently checkpointed. The original executing process can close it only
after independent recovery of its complete current footprint, including any
unpublished forensic receipt. These two status records use the existing
64-status reserve; they are not extra per-forecast records.

On interruption, recover originals first. A caught failure with a durably CLOSED
complete footprint permits missing peers to continue only while timely. A fresh
host finding an unresolved OPEN refuses generation: unseen local originals may
have existed before the previous host died. It cannot close that old attempt
using its incomplete inventory. Recover the emergency artifact's original bytes
and review the uncertain attempt; if those bytes are unavailable, retain the
partial/unrecoverable result rather than creating another original. An
unpublished receipt likewise blocks generation until addressed. A late peer is
never regenerated or erased.
Failures appear in the actual workflow, bounded retained status/report, and one
project failure issue per UTC date. They never become a fabricated atomic success.

## Outcomes, corrections and publication

Final observation uses the same licensed publisher's exact schedule and player
boxscores, separately verifying explicit final status, event/start/season/teams,
selected-player rows, DNP, count arithmetic and both teams' scoring totals.
Missing/nonfinal/postponed/cancelled/unresolved data stays pending. DNP is not
zero production. One outcome links every original peer; only eligible genuine
forecasts receive prospective statistical grades. Development grades stay in
their own lane. No financial settlement is inferred.

Automatic source captures/corrections are limited to seven days after the event
and two outcome versions. Already admitted original source evidence can finish
statistical processing after that capture window. Later changed statistics append
outcome/grade revisions and correction links; original probabilities and clocks
never change. A third conflicting observation is retained as unresolved and
excluded from current Performance pending a separate review, rather than silently
overwriting or treating the old grade as current truth.

The existing Pages workflow independently reads an exact registry commit and
immutable source/shard snapshots. A previous index commit remains readable while
new operational metadata advances the branch. Publication is asynchronous: a
dispatch is pending until a later coordinator verifies the actual public manifest,
served build, typed index, every referenced page and all hashes. Unchanged content
does not trigger another deployment. Historical six bundles/grades and the frozen
first daily publication channel remain independent.

Read-only independent recovery, after an actual records branch exists:

```bash
python3 scripts/recover_sdv_production.py \
  --branch records/sdv-prod-YYYYMMDD-EVENT-PLANSEED-s0 \
  --work-root /tmp/nml-production-independent-readback-UNIQUE
```

The placeholders must be replaced by the exact registered branch. The command
fetches JSON/objects only, never executes fetched code, requests a provider,
generates a forecast or rewrites timestamps. Its recovered local directory is a
readback copy; durable originals remain in the verified remote archive.

The isolated development diagnostic command is:

```bash
python3 scripts/diagnose_sdv_production.py \
  --work-dir /tmp/nml-production-diagnostic-UNIQUE \
  --producer-commit REVIEWED_SOURCE_SHA
```

It uses the full retained history, invented inputs, sixteen labeled diagnostic
aliases, a filesystem archive and a temporary bare Git repository. It cannot issue
genuine records or evaluate accuracy. Hosted diagnostic mode additionally requires
explicit authorization for its exact head and the diagnostic workflow input.
The one authorized execution at `2b8bcd4767fd85d19148dea5587e7da28290a988`
is consumed by run 39768069169; it is not permission to rerun a changed head.
Its archive client enforces at most **32 MiB / 64 new immutable
objects** before mutation. It makes zero sports-source requests, performs no
public publication, and includes the same OPEN/CLOSED checkpoints as operation.
Local timing is not hosted timing or genuine pregame evidence.

## Current release and remaining operating gate

PR #15 merged at `377a3e4e69749efeee912a75c51673144f9fc27f`; Pages run
39741220070 deployed successfully. Exact public proof is
`evidence/deployment/2026-10-22-pr15-pages.json`. The recurring candidate is
separate and is not installed by that release.

The first new archive upload failed with its server reason unretained/unknown.
Read-only reconciliation found no uploaded asset. Automatic approval review then
rejected another diagnostic upload before execution; no workaround was used.
An actual CLI/local mock reproduced missing Content-Length/chunked framing, and
the explicit length header is fixed. That local finding does not prove the cause
of the original server failure or establish successful GitHub recovery. See both
dated archive diagnostic receipts in `evidence/operational/`.

The subsequently approved hosted diagnostic ran on October 22 at 11:06 UTC.
It uploaded eight immutable objects (17,611 compressed bytes) and committed
pointer `edfec1ce4bc20f66a7f58f32a006c2ed92a7d39a` on
`diagnostics/sdv-production-load-20261022T110633`, then failed before generation:
the authenticated draft existed but its by-tag endpoint returned 404. The
corrected diagnostic-only lookup checks the bounded authenticated release list;
it does not change public production lookup or treat 403 as absence. Independent
GET-only recovery verified all eight objects and the three original plan/input/
local-completion records at 11:11 UTC. No forecast or genuine issuance resulted.
An additional offline reproduction found that a reader retaining an older
decoded draft-asset inventory could miss later checkpoint objects. The reader
now refreshes that inventory once on an exact-name miss from an already-cached
list. Size/hash/identity mismatches, ambiguity and 403 still fail; this is not a
write retry. Separate decoded-reader tests cover original and later objects.
This establishes partial-input archive recovery, not full hosted generation or
the 300-second original-delivery latency. The actual failed run and readback are
retained in `sdv-production-hosted-diagnostic-39768069169-20261022.json`.

The separately authorized corrected diagnostic at exact head
`51f712e1ca1d4b7edd6c8ba21bfa0d1047b83613` **completed successfully**, run
39775425768, October 22 at 12:04:35–12:12:03 UTC. This consumes that one-run
approval. It used the entire retained 26,645-row panel and synthetic future
inputs, yielding 32 DEVELOPMENT_ONLY forecasts (16 R0 + 16 K0), all 14 categories,
`issued_at: null` and zero genuine issuance. Maximum generation-to-original
readback was **217.009114 s / 300 s**. The entire diagnostic step gives a
conservative **438 s** upper bound for its contained shard against the 900-s
limit; the exact unlogged monotonic shard duration is not claimed.

It retained **34 new objects / 558,889 compressed bytes**, within 64 / 32 MiB.
The exact typed runtime inventory is 105 records / 1,161,591 B with the existing
outcome/grade/correction/status reserves intact. An independent GET-only recovery
at 12:12:37–12:13:31 UTC verified every original object and the complete pointer
history in a fresh Git object database: draft release 420671474, tag
`diagnostics-nml-nba-production-load-20261022t120450`, branch
`diagnostics/sdv-production-load-20261022T120450`, commit
`31daf510003cd7750003bf76632e7853d9cc26a6`, snapshot
`3d77de343e9bb37edc94c314740e33bfe270521ed5aa6726934fdad08dab91d0`.
The runner also verified separate restart recovery. The temporary Actions ZIP
was not downloaded: automatic review blocked the attempted download before
execution because the prior artifact download returned 403. No retry or alternate
artifact transport was used; original archive recovery and run logs supply this
checkpoint's proof. Details and exact commands are retained in
`evidence/operational/sdv-production-hosted-diagnostic-39775425768-20261022.json`.
The separate verifier rehashed/replayed all originals and timing with no material
findings; its receipt is
`evidence/operational/sdv-production-hosted-diagnostic-independent-review-20261022.json`.

The separate exact-head release/operating decision was subsequently approved,
PR #16 merged and Pages was independently verified. See
`evidence/deployment/2026-10-22-pr16-pages.json` and
`evidence/operational/sdv-production-release-activation-20261022.json`.
Do not rerun the completed hosted diagnostic. Its success does not test future
input availability or actual T90 timeliness. No extra early manual startup
execution was approved: automatic review rejected the attempted October 22
`operate` dispatch before command execution, and no retry/bypass followed.
Completion of the overall goal still requires
public genuine forecasts, verified real final grades, a subsequent scheduled run,
tested recovery and the operating evidence described above.

Research cards now expose each unchanged model's retained reported-minutes mean
and 80% interval. These history-based estimates are conditional on appearance;
they are not confirmed playing time or current injury/lineup/blowout adjustments.
The first-cycle producer and its website channel remain unchanged. SportsLine
is not admitted for automated collection or website redistribution by this
release; its public lines and subscription terms were reviewed separately.
