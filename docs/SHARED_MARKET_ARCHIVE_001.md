# Shared market archive 001

This draft contains a private, offline archive format and a read-only
adapter for the original NFL Website's Git board history. It uses an
isolated clone and runs no other project's code, workflows or writers.
It has no provider collector, archive uploader or public market export.
The producing projects keep their forecasts and issue identities.

The retained raw original is the Git blob in the owner-private source
clone. Each board descriptor carries the commit, Git blob ID, exact body
SHA-256, byte count and decoded coverage. Gzip partitions carry original
values, exact provider and product attribution as stated by that board,
and the separate source, Git, board and game clocks. Repeated observations
from different revisions are kept. A repeated import uses the same
content-addressed partition. Independent reads verify the compressed and
decoded bytes plus the complete typed row index.

The NFL archive's Git clock can bound the existence of an owner-exported
board. It is not a sportsbook or pick'em quote clock. The older full-game
scope, overtime rules, selectability and offer phases are unconfirmed
in these rows. Displayed Sleeper values retain the entry-multiplier
unit. DraftKings attribution comes from the Website board. No sportsbook
price, settlement, paired market probability or EV is inferred.

| Source or sport | Retained evidence and scope |
| --- | --- |
| NFL Website | Exact owner-private board versions are archived for analysis here. Source and rights proof are required separately before admitting any direct feed or publishing underlying records. |
| PropLine | The audit identifies a CC BY 4.0 September sample, with NFL and MLB evidence. Reuse depends on the exact sample license and attribution, timestamp, period and selection evidence. Its license is not an allowance to collect other boards. |
| Odds Gap | The existing MLB audit enumerated 2,279 Over anchors and 2,108 rows with displayed best book and price. Missing native event IDs prevent exact event joins. Opposite-price, period and permission coverage are unresolved. |
| EndzoneAPI | Retained discovery lead. Exact allowed no-cost scope, original observations, periods and product rules still require evidence. |
| Owls Insight | Existing historical sample was restricted from raw redistribution/substantial extracts. The audit found 1,000 NBA sample rows, 707 with two price fields and 433 identity-only prestart matches across five games. Current admission remains separate. |
| NBA | Preserve previously retained offline PrizePicks, Sleeper and ESPN/DraftKings leads and the historical CSV inventories. Source clocks, scope and permitted use remain attached to each observation. The benchmark currently has zero strictly qualified paired cases. |
| MLB, WNBA, NHL, CFB, CBB, soccer, tennis, UFC and PGA | Maintain distinct pending families for the existing licensed evidence, verified terms, access and final results. Period-specific rules and true scheduled start require sport-specific validation. |
| Cricket, League of Legends, Counter-Strike, Dota 2, Valorant and Call of Duty | Inventory only. Exact player, match/map, period and settlement coverage is unverified. |

Future adapters must retain missing prices, alternate variants and independent
side revisions. A price-free statistical comparison and a native market
qualification require different evidence. One-book no-vig de-margining needs
simultaneous same-threshold terms and verified price units. A forecast
comparison must join to a frozen prediction on exact game/player/statistic/
period/threshold and use terms admissible at its actual decision time.
Exclude the target book from the market consensus for that quote. For a
settlement with full refunds on a push or void, marginal unit-stake EV is
p(win) times (decimal price minus one) minus p(loss) minus costs. Pick'em
EV additionally needs the exact payout and void rules and joint probabilities.

This archive inherits no right to run a collector or use the NBA release
store. Local measurement includes persisted partitions and the separately
retained source clone. An independent durable owner-private destination,
quotas, scoped permission review and restart rehearsal are still required
before continuous retention. Keep these derived partitions and original
boards out of public releases.

## December 14 owner-private recovery measurement

The read-only replay at NFL Website main
`c7708345b171184cc67788d40654d5c0f97aef48` recovered all 915 non-deletion
Git board versions in the checked main history. All source
blobs occupy 1,605,910,941 decoded bytes and the filtered Git object store
occupies approximately 70 MiB on this executor. A cold replay independently
verified 154 normalized partitions, 108,247,134 encoded bytes and 1,255,988
observation rows (both Sleeper sides retained separately). The 99-board
audit reproduction matched all 104,872 exact market keys, with 70,106
pregame by board and Git clocks. The full import covers 160 games,
404 project player IDs and ten categories. Original provider quote clocks
are present for zero of these rows. No new provider or financial admission
comes from this board recovery. The retention is owner-private and local.
