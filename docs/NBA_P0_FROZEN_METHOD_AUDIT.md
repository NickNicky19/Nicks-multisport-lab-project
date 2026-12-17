# Frozen P0 player reference

The December 10 and December 12 research method is
`pilot-uniform-personal-appeared-joint-v1`. Its original executable is
`pilot-player/issue_by_event.py` at SHA-256
`50ebdf095a182aa4da5ab260a2fb06e19ae271ce119ef2d69077bd193d99a5f5`.
The retained Python dependencies execute the pinned tree
`2eff0fbf82e30dbe5d4688f5006e75c179147cd4`. Check the owner-private complete
pinned source manifest, not the latest draft or main. December 12 uses the
same player source with its distinct event/roster registration and timing
wrapper `issue.py`,
`dd6837e91ddc875d1370920c6f8d38cba45a6a140abaefa99c7585a56e599996`.
It does not replace a December 10 model or forecast.

## Eligible history

The fixed normalized panel consists of all 26,645 complete standard-team
NBA appearance records in the retained SportsDataverse/hoopR ESPN-derived
sample. Its normalized SHA-256 is
`489b7148db26cc68e3096cacc1c6960d2b7652d0a82755c215efbd6a96876c8c`.
The latest available-as-completed bound is 2026-04-14 00:30 UTC. Original
historic availability is reconstructed. No 2026–27 player appearances
enter this panel. For event scheduled start S, the nominal cutoff is C =
S minus 90 minutes and F is midnight UTC at the start of C's UTC date.
A row must use the target ESPN identity namespace, exclude the target
event, have event start strictly earlier than F, and have its recorded
completion bound at or before the earlier of F and the pilot information
cutoff. Keep exact target player ID, including their earlier games for other
teams. DNP and invalid, unresolved or incomplete stat lines are outside
the appearance population. An exact zero-minute row is ineligible;
the retained source's precision-specific rounded zero is an allowed
appearance record.

A supported player has at least one such appearance and must be in the fixed
current source roster cohort. There is no per-player rolling window,
minimum greater than one, recency cutoff within the fixed panel, or
per-player observation cap except the end of the retained panel. No
position, league, workload or opponent pool enters P0 and team changes
do not remove a valid same-player historical record. Each of the n
eligible appearances has weight exactly 1/n as a mathematical law. There
is no half-life. The producer uses double precision, stable summation,
canonical serialization, and exactly 1 for mathematically degenerate
probability. Underlying record clocks and participation conditioning
are stored separately from the actual forecast issue time and witness.

## Coherent outcomes and exact distributions

Each joint atom is the whole retained line for one appearance,
(including reported minutes, made twos, made threes, made free throws,
rebounds, assists, turnovers, blocks, steals). Define
P = 2×2PM + 3×3PM + FTM, R = rebounds, A = assists, B = blocks, L = steals,
T = turnovers, and D = the number of P, R, A, B, L at least 10 in that atom.

| Category | Function of one joint appearance |
| --- | --- |
| PTS | P |
| PRA | P + R + A |
| REB | R |
| 3PM | Made threes |
| AST | A |
| RA | R + A |
| PR | P + R |
| PA | P + A |
| TOV | T |
| TD | Indicator D ≥ 3 |
| DD | Indicator D ≥ 2 |
| BLK | B |
| STL | L |
| BLK+STL | B + L |

Forecast means are averages of the per-atom functions. Expected minutes
are the average reported minutes, with actual source precision retained.
There is no expected appearance probability. Each marginal's probability
of a count is its frequency divided by n. Equal counts collapse to one
probability atom. For any separately admitted line l the probability
below/equal/above is the mass satisfying <l, =l, >l respectively. The 80%
interval takes the lowest ordered outcomes reaching cumulative 0.10 and
0.90. DD and TD means equal their Bernoulli event probabilities. Combination
stats and DD/TD use shared outcomes and thus preserve within-player dependence.
This law supplies no between-player joint ticket probability. All values
are conditional on appearance, full-game, overtime-included.

No personal history means exclusion and no P0 packet. Counts absent from the
finite personal support have probability zero. That is preserved when scoring:
exact-count log loss on those observed values is infinite. Neither exclusion
nor missing final evidence becomes zero production. There is no fallback or
smoothing in original P0.

## R0 and K0 mixture mass

For a target player and time C, each eligible personal row dated t gets
w = 2^(-(C-t)/(28 days)). Let W be the sum of those weights. Both R0 and
K0 assign W/(W+5) mass to directly weighted personal history and 5/(W+5)
to a normalized prior. The same player's appearances may also appear in
the pooled component; that is different from their direct weight.
R0's donor weight is proportional to 2^(-(t_latest-t)/(28 days)) and
normalizes across the entire eligible league pool. K0 redistributes
the prior through its unchanged past-minutes kernel: 25% of the prior
uses pure league mass, 75% uses normalized league mass times
exp(-0.5×(workload difference/8 minutes)^2), with exactly the registered
last-five lagged context and exact R0 fallback when no valid kernel exists.
This changes which donors get prior mass, not the direct/prior split.
The fixed +5 and cutoff-anchored personal decay make pooling increase as
the entire panel ages, even if its internal ordering stays the same.

The exact P0 original readback and separate analytic coefficient CSV are
in the private evidence. To reproduce without issuing anything, use the
previous exact retained input/packet package and run the supplied
`p0_weight_audit.py` under optimized Python from the restored workspace.
It hashes the retained inputs, independently reads the original packet
witnesses, and replays their P0 joint fingerprint, half-open clock identity,
all PMFs and expected minutes. The December 12 frozen roster coefficient
calculation produces weight arithmetic only; add original forecast IDs
only after actual independently witnessed packets exist.

## Actual audit populations and results

The frozen panel spans Oct 21, 2025 23:30 UTC through April 13, 2026
00:30 UTC by event start, with the last completion bound a day later.
It represents 582 unique players; the most appearances for one player is
83. The original issuance cohort gate permits a minimum of one appearance.
The observed minimum and maximum were 2 and 83 on both the December 10
issued cohort and December 12 frozen roster. The December 10 median was
57 and the December 12 median was 59.5.

The earlier reconstruction's 313 common appearances were **233 players in
19 distinct games**, on UTC dates October 25 (143 appearances), November 2
(33), November 3 (85), and December 2 (52), all 2026. The fixed appeared
population started at 348 player-games, 262 players and 20 games. Thirty-
five player-game pairs lacked personal history. DNP and pending were
outside that fixed appeared population. The wider retained native scope
has 138 DNP and 388 pending model bundles. The earlier player empirical
control uses the same uniform-earlier-personal law; retrospective execution
is distinct from signed P0 issuance. Its points MAE was 4.8526, with
6.0305 K0, 6.7509 R0 and 6.8009 earlier league. No retrospective estimate
is promoted to prospective.

The December 10 Central slate had 385 issued player-games and 385 distinct
players across 13 games. The same 254 players/appearances across all 13
games were scored, with 42 explicit DNP and 89 missing source rows. The
independent private follow-up corroborates 87 inactive without changing
the 254 numerical cases or original grade population. P0 exact joint and
marginal replay covered all 385 originals.

| Cohort | Personal mass min / median / max | Prior mass min / median / max |
| --- | --- | --- |
| December 10, 385 originals | 0.00314% / 0.68894% / 1.03750% | 98.96250% / 99.31106% / 99.99686% |
| December 12, 240 frozen eligible roster cases, coefficient diagnostic | 0.00981% / 0.66139% / 0.97735% | 99.02265% / 99.33861% / 99.99019% |

Jalen Brunson had 75 personal appearances. Their effective sum W was
0.04235 on December 10 and 0.04024 for December 12's frozen eligible
roster target, giving 0.83989% and 0.79841% directly personal probability.
A 240-day-old appearance carries 0.26287% of unit weight before the
5-plus-W normalization. The median December 10 player's entire personal
history contributes the equivalent of 0.03469 unaged appearances.

The verified split explains why original R0 is almost identical to its
league distribution and why K0 can improve personalization through
donors while retaining almost the same overall prior mass. It is a
plausible mechanism behind part of P0's improvement. The observed result
does not isolate causal effect size. The separate chronological H0/H1
comparison and fixed relative-decay variant are prerequisites to that
distinction. No new historical control fitting or actual-line comparison
was run.

A separate donor attribution reproduced all 770 original K0 points and
minutes expectations across the 385 December 10 player-games. Count the
same-player atoms inside the pooled component as well as the direct
individual component. The resulting median mass on that player's own games
was 0.90346% in R0 and 0.99997% in K0. For Brunson the totals were 1.10060%
and 1.35947%. Similar-workload donor games are a distinct source of the K0
change. These attributions use the original prior weights and forecast
values and no final statistics. The owner-private package includes a cold
replay command that checks all December 10 P0 marginals, minutes and joint
hashes immediately from the bundled frozen source and originals.
