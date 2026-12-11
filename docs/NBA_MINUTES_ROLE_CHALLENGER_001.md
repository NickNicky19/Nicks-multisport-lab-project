# Minutes and role challenger: bounded design, not activated

December 10, 2026. No training, model sweep, new holdout scoring or production
promotion is performed by registering this design. R0, K0, S0, DEV005 and the
original forecasts remain unchanged. The exposed audit sample cannot become
this experiment's holdout.

## Hypothesis and entry gates

Test whether an earlier-only minutes/rate baseline, and then one fixed small
XGBoost residual model, improve full-game points predictions and actual-line
probabilities over unchanged R0/K0 on the same players and authentic thresholds.
Numerical prediction improvement and improvement beyond a contemporaneous
market are distinct hypotheses. Missing qualifying market prices removes the
market benchmark, not the statistical-forecast test.

Activation requires recovered and independently verified original forecasts,
finals, authentic line identities and periods, source/retention permission,
causal history and operational delivery. A dated amendment must name the exact
training/calibration/evaluation dates and hashes before any fitting. The first
evaluation date must be later than both that registration and the last date
examined in development; December 11 is not automatically an untouched holdout.
Use consecutive eligible dates, with no replacement for missed or adverse
games. Do not proceed to fitting while these named evidence gates remain open.

## Three fixed methods

Actual recovered October–December production originals declare
`history_panel_cutoff` / `trained_through` **April 14, 2026, 00:30 UTC**, using
the frozen 26,645-row reconstructed-completion panel. They are not current-form
or injury-aware forecasts. Preserve those originals. Before attributing an
improvement to XGBoost, separate a fresh-history effect from a method effect:
the new simple minutes/rate baseline and any challenger must use the same
causally captured history version. If same-law refreshed R0/K0 controls are
later evaluated, give them new data/version identities and an independently
registered population; never relabel them as the originally issued controls.
Refreshing old records or silently training on later observations is forbidden.

1. Preserve R0 and K0 as controls with their original complete joint forecasts.
2. M1: a conditional-on-playing pregame minutes estimate from earlier appearances
   (fixed exponential weight 0.2 and five-appearance league-role shrinkage),
   multiplied by an earlier-only points-per-minute estimate using the same
   shrinkage. Fit any role reference only on history preceding the training
   boundary. Distinguish no history and unavailable role from a healthy starter.
3. X1: one residual regressor over M1 with 100 trees, depth 3, learning rate
   0.05, squared-error objective, L2 penalty 1, full row/column sampling and seed
   20261210. No early stopping against the evaluation sample and no parameter
   search. Freeze the installed XGBoost version in the activation amendment.

The fixed features are M1's estimated minutes, earlier 7-/14-/28-day minutes
and per-minute point summaries, earlier starts/bench role, days of rest and
earlier team pace/usage when supported by causally timed records. Missing
context uses an explicit indicator; do not substitute postgame or current
reconstructed information. Injury/lineup/teammate-availability features are
excluded from the primary version unless actual pre-cutoff sources and rights
are independently established. A separately registered context version would
be a new comparison. Never use realized target-game minutes.

Separate participation probability, minutes conditional on playing and
production conditional on playing. The first experiment conditions on an
appearance, with DNP counted separately; it does not claim unconditional
availability. Validate predicted minutes as their own target. Role and workload
coverage, cold starts, trades and absences must be reported.

X1 is initially a **numerical full-game PTS challenger**, not a replacement
joint player-stat law. A calibrated probability challenger requires a separately
frozen earlier-only residual distribution/calibration block and an explicit
count-support/tail construction. A point estimate alone cannot yield over/under
probabilities. Do not splice an improved PTS marginal into R0/K0 combinations,
DD/TD or tickets. Other categories remain in the reference system's inventory
and require independently justified follow-up experiments.

## Chronology, coverage and advancement

Use chronological training, then a separate calibration block, then at least
30 consecutive evaluation calendar dates and 120 distinct NBA games. Report
regular season and postseason independently. Within each date, training and
features stop before that date; no target-day results or revised future values
may enter. Data lineage must distinguish reconstructed history from actual
captured prospective inputs. Record all missing games and unfilled selections.

Require at least 70% paired coverage of the predeclared eligible player-game
PTS population, and report coverage by minutes/role strata before interpreting
an average gain. This is a proposed initial practical coverage rule, not a
scientifically optimized threshold. If unmet, the result is inconclusive rather
than a reason to select a favorable subset.

Primary numerical comparison: paired PTS MAE against M1 and each frozen control.
The practical improvement target is at least 0.25 points, with a paired 95%
game-cluster and calendar-block interval excluding zero. If an independently
frozen probability version is activated, its separate primary actual-line
comparison is Brier improvement of at least 0.005 against the named strongest
registered comparator on the common sample; require finite unsmoothed log loss
and no material calibration deterioration (absolute calibration error increase
over 0.02). Preserve zero-support failures. These thresholds are declared
decision rules, not promised or observed performance.

Report mean errors, distribution/probability scores, reliability, zero/tail
behavior, interval coverage, minutes errors and unique games/dates. Cluster
uncertainty by game and calendar block; treat secondary categories and strata
as exploratory and control multiplicity if inferential claims are made. Rank
within Over and Under separately using a rule frozen before the slate, and
require a recorded board for first-six claims. Preserve ties, DNP, abstentions,
missing slots and adverse trials. No financial-return, six-leg probability or
production qualification follows from this experiment alone.

The separately identified, inactive competitiveness ablation is specified in
`NBA_COMPETITIVENESS_001.md`. It neither increases this checkpoint's zero-fit
budget nor admits unverified game-spread fields found in postgame play-by-play.
