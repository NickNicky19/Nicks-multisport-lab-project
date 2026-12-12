# NBA competitiveness 001 feature amendment

This design amendment specifies the inactive comparison in NBA competitiveness
001. The existing minutes and role registration supplies cohort, practical
thresholds and chronological analysis gates. Fit count remains zero until
operating recovery, admissible inputs and a dated train/calibration/test
registration are established.

Both arms use the identical cohort, cutoff, conditional minutes and roles,
architecture, training budget and earlier-only input panel. A fixed common
baseline records prior rotations and player-specific workload, known projected
starting roles, timestamped teammate availability, depth behind the player,
usage redistribution inferred from earlier lineups, expected possessions, rest
days and expected pace. Each value needs an effective timestamp, an independently
evidenced availability time by the cutoff, a version and its source reference.
Handle unknown starters and availability with explicit missingness. Preserve
the official identity and schedule snapshot used at issue time.

Arm B adds only the registered competitiveness group to Arm A. Orient expected
margin to the player's team and estimate separate win-by-15 and lose-by-15
tail probabilities using prior-game errors from a fixed earlier calibration
block. A same-time authenticated spread and an earlier-only team-strength
estimate must be evaluated as separately specified inputs. Estimate the
player-specific response to changing competitiveness with earlier role and
minutes information and a pooled fallback for sparse players. Apply the
comparison to incremental minutes prediction beyond the baseline. Report
paired performance by projected role, rotation depth, and availability coverage
so an availability shift cannot be mistaken for an effect of competitiveness.

Prior-game box scores and starting roles may inform later games only when
their original availability is evidenced. The target game's actual minutes,
final margin, starter flag first known after the cutoff, later injuries and
updated closing odds are excluded from its predictors. The realized outcomes
belong in grading and descriptive rotation analysis.

Compare conditional minutes MAE, distribution score and interval coverage first.
Use the same numerical targets and valid actual-line membership for R0, K0,
Arm A and Arm B. Report per-category numerical errors, probability scores and
calibration, and separate More and Less ranking, selection and coverage on
original decision-time slates. Compare the separately admitted sportsbook
benchmark only on shared exact-line observations. Preserve adverse effects,
ties, DNP, missing data and unfilled slots. XGBoost stays inactive.
