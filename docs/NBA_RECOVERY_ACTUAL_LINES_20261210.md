# December 10 NBA recovery and actual-line validation

This checkpoint continues the existing repository and website. The owner's
attached instruction ZIP passed its expected SHA-256 and both members' CRC
checks; both documents were read completely before implementation. Its JSON
was treated as an observation index, then independently checked. The additive
competitiveness instruction was retained separately. No older ZIP was imported
into the codebase and no branch was reset.

## Starting state and actual operational evidence

Current main was independently verified as
`6609cea5bb55b2f85a0b4c2df2bf504ca7440c94`, with a clean fresh checkout of this
exact existing repository. The implementation branch preserves the legitimate
post-deployment checkpoint `dd6da4a29e2321ad353f07a2799bcef59344151b` in ancestry.
The public manifest still serves main `6609cea`, exported December 3 at
22:49:54.752389 UTC. No new deployment follows merely from this local package.

Two independently read API pages reproduce 141 scheduled coordinator runs
39–179 on this main: six successful conclusions, 122 failed, 13 cancelled.
A successful run is not necessarily a successful forecast-to-final cycle;
run 66's preparation report was NO_DUE_PHASE. Individual durable worker writes
survived inside other unsuccessful runs. The selected observed failures are:

- Run 48311319661 (#178) retained two identical queued/null same-run API
  responses, approximately one second apart, although the job was running.
- Run 48471978190 (#179) completed prepare/first-cycle postgame, but grade
  preparation and finish were cancelled around their fifteen-minute job limits;
  no per-function timing log proves a unique cause for those cancellations.
- Actual retained-record profiling identified repeated policy construction in
  every CSV row and repeated receipt-pack validation. A controlled cached
  142-record replay fell from 97.550 to 27.963 seconds with the exact same
  typed snapshot. This is software recovery timing, not hosted issuance or
  forecasting improvement.
- An unrelated FAILED final-capture reference was mistakenly parsed as a
  successful final-source pack during publication validation. Valid existing
  outcomes and grades could therefore be blocked from publication.

The repair keeps two same-run metadata GETs, all identity/actor/origin checks,
strict in-progress authorization and the unchanged report/storage limits. It
uses an eight-second queued backoff within a sixty-second actual authentication
budget, with wall/monotonic checks; late completion grants no authority. Actual
phase windows remain mandatory. A bounded pack cache and one policy read per
CSV preserve all byte/hash/source/typed checks. Catalog refresh processes at
most four changed heads, checkpoints each completed attempt and rotates a
bounded durable cursor so bad heads cannot starve later good ones. Deferred
work and safe HTTP/object errors remain visible. Only scoped CAPTURED final
packs can authenticate an outcome; failed captures remain operational evidence.

Independent review caught and corrected candidate-only persistence, starvation,
PBP reconciliation, undefined-score denominator and cross-language validation
issues before release. These findings do not imply that original forecasts
were corrupt. No timeouts, original ledger limits, mathematical laws or
historical receipts were relaxed.

## Recovered native records and private catch-up

The exact current registry pointer is
`94c9bb3eeeddf2521afb1562c1dd78804bfdafb5`. All 62 retained shard heads,
including authenticated archived source-attempt indexes and uncataloged later
worker heads, passed complete original-byte, typed, source and reference replay.
The native originals contain:

- 1,321 forecast bundles: 1,222 admitted and 99 ineligible originals retained.
- 417 outcomes and 834 existing statistical grades: 696 SCORED, 138 DNP;
  388 admitted forecast bundles still pending.
- 409 distinct admitted players across 21 events. Numerical comparisons have
  348 common scored player-game appearances across 20 games, not 696 independent
  observations. All fourteen original categories remain present.

The December 2 public arithmetic is independently reconciled: 312 production
originals = 302 admitted + ten excluded. Adding six legacy historical bundles
explains 318 source-history originals versus 308 admitted/history bundles.
The later backend heads already contain 144 December 2 grades (116 SCORED,
28 DNP); the old public zero was partly a catalog/delivery gap.

Separate private ledger clones reused exact retained timely final observations,
with actual December 10 normalization/grade clocks. They appended 46 outcome
revisions, 92 grade revisions and three correction links. One outcome/two grade
records are corrections; there are 45 newly resolved player-games, not 46.
After these local append-only revisions there are 924 active grades (764 SCORED,
160 DNP) and 298 still-pending model originals. Every one of 59 eligible local
cohorts passed independent local readback and idempotent restart; three original
shards had no admitted forecasts. Original forecast bytes never changed.

These new records are **LOCAL AND NOT REMOTELY ACKNOWLEDGED**. They were not
written to native branches or Pages. One publisher STL revision is not called
an independently confirmed NBA official correction. A separate current-game
primary-report lead returned HTTP 404; it establishes no permanent source
absence. The older eight-game NBA report reconciliation is separate evidence.
The release's public aggregate includes only the 834 existing durable native
grades, excluding all new private-clone records. Missing, DNP, nonfinal and
unresolved data were never made zero or losses. New late final captures cannot
be relabeled as timely under the original seven-day source policy.

## Actual pregame numerical results, not a betting hit rate

These are genuine originally admitted pregame forecasts compared with retained
SportsDataverse final evidence. Their historical training panel is still the
frozen 26,645-row reconstructed-completion panel, trained through April 14,
2026, 00:30 UTC. They are not current-form, injury-aware or blowout-adjusted
models. Conditions remain conditional on the player appearing.

Average absolute error of the predictive mean on the same 348 appearances:

| Category | R0 | K0 |
| --- | ---: | ---: |
| PTS | 6.830 | 6.182 |
| PRA | 9.403 | 8.436 |
| REB | 2.352 | 2.299 |
| 3PM | 1.220 | 1.198 |
| AST | 1.955 | 1.837 |
| RA | 3.489 | 3.254 |
| PR | 8.097 | 7.349 |
| PA | 8.169 | 7.298 |
| TOV | 1.106 | 1.067 |
| BLK | 0.601 | 0.603 |
| STL | 0.804 | 0.782 |
| BLK+STL | 1.063 | 1.056 |

Different statistic scales cannot rank the most accurate category. K0's smaller
point estimate is descriptive, not established predictive advancement; BLK is
an adverse comparison. With twenty independent games, the registered protocol
withholds precision/advancement claims. Pending coverage and original exclusions
are explicit rather than silently removed after outcomes.

Binary probability loss (Brier; lower is better, never an accuracy percentage):

| Category | R0 | K0 |
| --- | ---: | ---: |
| DD | 0.048965 | 0.046993 |
| TD | 0.002793 | 0.002774 |

There were eighteen double-doubles and only one triple-double among the paired
appearances. Small rare-event losses do not establish useful 98–99% prediction
accuracy. Existing earlier finite-support failures remain in their frozen
studies; zero-support failures are retained rather than smoothed away.

On this same population, original minutes-estimate MAE is 8.34 minutes (R0)
and 7.08 (K0); K0's positive bias is worse, +0.97 versus +0.36 minutes.
Actual source minutes are rounded whole minutes. The broad 80% intervals cover
83.62%/85.63%; interval coverage is not a pick win percentage.

## Historical offered-threshold evidence and its limits

One versioned offline importer and evaluation engine retain exact source,
identity, threshold, variant, period, directions, clocks, raw hashes and price
meaning, with original rows unchanged. Integer-line equality, probability
support failures and DNP are explicit. Mathematical Over/Under scoring is
separate from evidence that either side was actually selectable. Prices are
not required for a statistical threshold comparison; native settlement and
financial eligibility remain separate. The paired engine uses common valid
binary populations, while retaining all adverse three-way/numerical losses.

The bounded source inspection retained 52 source/document responses, including
one validated PBP asset redirect and zero retries. One separately registered
primary-final report request returned 404, bringing the external source/document
request total to 53. Own-repository archive readbacks and a free optional Parquet
reader installation are separately counted, not concealed as provider GETs.

The exposed prior-season data-quality check was independently reproduced twice:
six mirror JSON editions, six exact-head prestart GitHub existence witnesses,
and eight official NBA PDFs yielded **249 distinct lines across eight games:
111 above, 130 below, eight equal**. Two duplicate thresholds, 628 earlier-game
exclusions and four reviewed alias rows remain accounted for. Full-game scope
is an explicit diagnostic assumption, not verified native period/OT/settlement.
These outcomes are neither picks nor R0/K0 forecasting results; those production
forecasts did not exist for the April/June games.

The December 1 mirror has 587 rows, including 269 core-category observations;
December 10 has 1,048 rows, including 487 core-category observations. The actual
December 1-to-issued-December 2 intersection is 135 distinct terms for 58 players,
matching 116 model originals, 112 admitted. There are 130 exact starts and five
explicit +600-second discrepancies. Asserted quote ages at the registered cutoff
are 10.37–11.87 hours. Unknown period/OT, unverified source capture and failure of
the registered sixty-minute freshness rule mean **zero strict actual-line
comparisons, zero supported first-six results and no verified live Over/Under
hit rate**. No arbitrary internal lines or favorable alternates replace them.

Modern mirror rows do supply asserted player/projection IDs, providerFetchedAt
and status; older snapshots lack those fields. Assertions are preserved without
inventing a verified provider namespace or historical observation clock. The
GitHub witness bounds existence of the copy, not continued venue availability.

Other bounded schema findings: FanDuel tracking has 7,130 rows/eight categories,
with two side-price representations cross-checking; 53,835 DK/FD history rows
have two writer schemas, with 40,429 sixteen-field rows explainable only through
retained exact writer evidence; the 24,813-row ESPN candidate lacks adequate
per-quote clocks and verified DraftKings attribution. Tracking-only/preselected
context and all source/rights gaps remain. Unknown upstream data-reuse rights
prevent promoting these schema inspections to scheduled ingestion, public raw
records or qualified model/market comparisons. No upstream vendor was contacted.

## Addendum: scope, opportunities and competitiveness

Pinned master-file history independently confirms 414 revisions across 363 UTC
committer dates, December 6, 2025–December 10, 2026. This is master history,
not 414 NBA boards or original quote clocks. The current master declares 19,140
source projections/2,224 published across four configured sports; NBA is 10,995
source/1,048 published. The collector filters Goblin/Demon, fantasy-score and
combined projections and can accept both pregame and live statuses. It was
inspected, never adopted or run. A morning snapshot is not an afternoon/closing
line. NBA scope observed seven of the fourteen core categories; absent combinations
reflect this collector's limitations, not permanent native-platform absence.

All ten additional requested observed research categories are preserved separately:
FGA, FGM, 3PA, 2PA, 2PM, FTA, FTM, OREB, DREB and PF. The retained current-season
SDV observations cover 8,205 player-games/311 events/505 players. The largest
asset has 6,887 appeared, 1,314 DNP and four unknown rows; every appeared row has
all ten counts with no count-identity quarantine. This is observed-data coverage,
not ten additional production forecast distributions or proven predictability.

The exact 2027 PBP asset is 7,470,542 bytes, SHA-256
`e27bdea3c8d5209bf2772c5065b7c2d22c5034569914cec823df04c9640ef17c`.
It has 169,215 rows. A predeclared existing event contains 473 plays and 65
substitutions. A private candidate's twenty player-times differ by 0–27 seconds
from rounded source box minutes, but **zero full rotation reconstructions are
verified**: quarter-initial lineups, simultaneous ordering and precision remain
unresolved. Four source-sequence inversions are retained. Larger prior-season
assets were not downloaded past the unchanged inspection ceiling. Postgame PBP
spread fields have no pregame known-at proof and are not forecasting inputs.

`NBA_COMPETITIVENESS_001.md` registers the inactive matched minutes/role ablation.
Realized margins/minutes/lineups are diagnostic outcomes only. No arbitrary
blowout haircut, automatic favorite Under, reserve Over or extra model search
was introduced. Fresh causal history and minutes/role baselines take priority
before attributing improvement to XGBoost; the original panel and all frozen
comparisons remain untouched. Current fitting count is zero.

## Website candidate, operating gate and completion evidence

The existing site now has a tested candidate with clear UTC/Central date mapping,
newest-populated Performance defaults, separate counts/clocks and honest pending
states. A separately typed 80,707-byte static recovered-performance checkpoint
shows the original native per-category/model/day results outside the rolling
seven-day view. Its actual readback, hashes, decimal semantics and desktop/mobile
rendering passed independently. Optional checkpoint failure cannot erase valid
rolling forecasts. It is a dated recovery checkpoint, not automatic lifetime
or league-wide performance. Original records, six historical bundles/grades,
2–6 legs, sport scopes, directions and NO_ACTION remain intact.

No merge/deployment is inferred from preview, tests or a successful build.
The preserved December 11 plan pins main `6609cea` and its exact 36 executing
files. Revised producer bytes must not silently rebind that live plan. Its
first capture window is December 10, 21:30–22:30 UTC (3:30–4:30 p.m. CST),
new automatic captures stop at 22:15, and first issuance/readback is
22:30–22:45 UTC (4:30–4:45 p.m. CST). Last retained issuance ends December 11,
02:15 UTC (December 10, 8:15 p.m. CST). Recheck all current/future plans and
actual run state before any release: a later old-source plan may also need
preservation. No early/late dispatch, subject replacement or window shift is
admitted. The current Cloud connection has no supported owner dispatch tool;
GitHub CLI authentication is invalid and no usable browser controls are exposed.
The installed native scheduler stays active. An owner Run workflow action was
requested as one-time catch-up; it is not an installed future dispatch or a
permanent daily manual requirement.

Final integration results, exact implementation/PR head and any later actual
publication are recorded in HANDOFF_STATUS.md and the PR, with phase evidence
kept separate. A genuine subsequent scheduled forecast-to-final/publication
witness remains necessary after the reviewed operating repair is installed.
Raw market files, NBA case records, private receipts and dependency caches are
not committed or copied to public assets. The owner-private checksum handoff
retains permitted supporting evidence and explicitly lists exclusions.
