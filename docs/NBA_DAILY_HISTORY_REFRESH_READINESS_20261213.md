# NBA daily history refresh and publication readiness

## Offline history recovery

The candidate `scripts/prepare_nba_h1_history.py` recovers the exact native
final-source pack (schedule and player box scores) through the existing
authenticated production read path. It checks publisher bytes and capture
clocks, normalizes appearances with the existing final adapter, reconciles
both teams' final points, excludes DNP from outcomes, checks event duration
and guards duplicate event-player keys. H0 remains exactly 26,645
appearances, SHA-256
`489b7148db26cc68e3096cacc1c6960d2b7652d0a82755c215efbd6a96876c8c`.
A local edition carries exact input refs, publisher attribution, cutoff,
edition seal and a conservative time of local cold readback for every new
row. The CLI accepts neither a claimed past witness nor a caller-chosen
timestamp. It cannot write to the registry, forecast ledger or website.
It is an offline preparation artifact and grants no operating capability.

Run #184's archived final pack was captured at 07:48:00 UTC December 13
and cold-recovered locally at 13:40:53 UTC. It yields 7,783 validated
appearances across 352 current-season games, and excludes 1,477 DNP rows
from those game's appearance histories. There were 875 nonfinal schedule
events and four final games whose box integrity failed. H0 plus this
edition has 34,428 candidate appearance rows. It does not establish
historical availability on a prior date, December 12 game coverage or
independent private witness of a future edition. The input uses the already
admitted SportsDataverse publisher route, CC BY 4.0 attribution and the
existing native archive. It used no sports GETs or private final budget.
The CLI's `--verify-existing` option independently recovered both originals
again, recalculated the dated edition without substituting its clock, and
matched every canonical byte. Its SHA-256 is
`732f8ca38252b36eafae57529e38d5cc061e8ed90649ea94f77b6ffb3478ca20`.

## Exposed evaluation now packaged by category

The existing chronological reconstruction has 6,668 common player-games
across 339 games and 53 Central dates. Its owner-private report now
places H0 and H1 side by side for all 14 categories and minutes.
For each of the five registered laws it includes MAE, RMSE, CRPS, bias,
support misses and log-loss status, 80% interval coverage and width,
and paired game/date 95% intervals for change in MAE and CRPS. Original
calibration/reliability tables and all comparison rows are preserved.
These scores were joined from the completed originals without rerunning
the comparison or selecting a winner by category.

| Law | H0 points MAE | H1 points MAE | H0 to H1 points support misses | Categories plus minutes improved, MAE / CRPS |
|---|---:|---:|---:|---:|
| R0 | 6.903 | 5.361 | 0 to 0 | 15 / 15 |
| K0 | 6.405 | 5.031 | 0 to 0 | 15 / 15 |
| P0 | 5.113 | 4.962 | 977 to 742 | 15 / 15 |
| R0-R | 5.497 | 5.290 | 0 to 0 | 14 / 12 |
| K0-R | 5.429 | 4.984 | 0 to 0 | 14 / 13 |

The score cells are descriptive. P0 still has infinite points exact-count
log loss with H1. Its refreshed points MAE advantage over K0 is 0.069,
with a seven-date-block interval for the P0-minus-K0 difference of
-0.348 to +0.142. It fails the separately registered 0.50-point practical
threshold. Keep S95 and both P1 concepts inactive.

## Operating decisions still required

1. Before landing the native patch, name its exact head and keep all
   protected original plans on the code that created them. A one-run
   observed grading authorization, archive readback, and registry proof
   is needed before calling the repaired production route operational.
2. Freeze the exact fresh-history study manifest, named existing writer,
   permitted repeat reuse and notice for the already admitted source
   assets, and first untouched Central slate. December 21 is provisional.
   Keep the midnight UTC history freeze, actual T90 generation and
   independent pre-tip witness. Confirm cold private readback and exact
   source/normalized/forecast byte budgets at both destinations.
   Existing replay only proves one native final pack can yield an edition.
   A capacity-bounded H1 forecast rehearsal with all registered arms and
   an independent pre-freeze custody/witness arrangement remain required.
3. After those gates clear, seek the owner's separate approval of the
   manifest SHA, first date, archive locations and unchanged scope of
   `NBA_HISTORY_FRESHNESS_COMPARISON_001`. Preserve the 30-date/120-game/
   1,000-appearance minimum and 60-date maximum. No retrospective score,
   typed fixture or July–April archive proves the next origin's H1 inputs.
4. Complete automatic G0/G1/G2 game and expanded model publication only
   through the existing writer under a separate operating decision.
   Schedule finals and validated team possessions are prerequisites for
   those team methods. G1 older archives need their exact team-box pairs.
   Maintain versioned original history/model IDs and separate historical
   and prospective performance. Never expose owner-private packets.
5. No qualified player-prop or team market was admitted here. For
   historical book moneylines, spreads and totals, use existing immutable
   archives only where original pregame timestamp, exact game, venue,
   product, rules, permissions and full applicable price pair qualify.
   Investigate the already identified historical team-market datasets and
   permissions independently of the PrizePicks/archived player-prop
   request. A team-score or points MAE does not prove Over/Under accuracy.

## Historical market leads

The `NBA-Betting/NBA_Betting` architecture (Git blob
`1bebc6063b8c8ae790ba7283ee890f3ee3a4e938`) describes Covers opening
spreads and Odds API current lines. A result or schema does not establish
provider reuse rights or independently witnessed opener clocks.
`jnish23/nba-model-hybrid` (README blob
`745847cdc4149e90b285b8377dcf02d55f078293`) documents SBR open/close
archives and its distinct October 2026 timestamped collection. The author
warns about comparing game-day model inputs against an earlier opener.
Request exact documented lineage, original observation and the applicable
private transfer rights before collecting or treating a quote as an opener.
`panipurimasala/nba-prediction-market-backtest` documents an older
SportsbookReview-derived open/close archive ending in 2021–22. The extra
headlines therefore do not cover the requested four seasons. Team-level
catalogs do not resolve player-prop coverage. The separate March 2
one-file request and PrizePicks/FanDuel morning investigations stand.
The newly inspected material is documentation only. Zero market terms
have been admitted from it.

## Team reference replay

The four-season reconstruction recovered 4,049 standard completed games.
The three completed regular seasons contain 1,231 each under the stage-2
convention. The current-season retained sample supplies 356 as of December
11 Central. A separate event-ID census confirms the exact overlap with
the already-scored 4,186-game player study. It is 3,942 games across the
four years (1,231, 1,174, 1,185 and 352, respectively). There are 107
team-only games and 244 player-only games for these specific protocols.
These are research-population differences rather than extra matched data.
G0 and G2 scored team, margin and total forecasts where the
frozen earlier-history rules cleared. Earlier season G1 remains unavailable
because authenticated team-box assets are not yet retained. The current
edition reconciled possession pairs for all 356 games. On 339 identical
winner picks, G0 won 214 and G1 won 218. Team-score MAE over 340 paired
games was 9.741 for G0 and 10.350 for G1. This is an exposed retrospective
comparison. Historical G3, calibrated game probabilities and all actual
market score fields remain unavailable.
