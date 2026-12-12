# Inactive NBA rolling-wave capacity replay

The replay reads an existing exact, typed v2 plan. It contacts no providers,
runs no models, issues no records and grants no authority. It requires a
different operating implementation to hold the one global writer across
shorter serial waves. Every wave retains complete original event cohorts,
16 shard slots and the two-model-worker ceiling per shard host. Work from a
later wave starts after the latest previous capture, forecast footprint and
modeled handoff. An entire same-tip group larger than 16 shards remains
excluded from this implementation sketch. This deliberate conservative policy
leaves smaller cohorts intact without claiming an optimal schedule.

## Run #180 evidence

The retained plan `e2bcf9da287fc240e291cd746fbae7783c7e737f13dc3728959399ac8739f523`
has 13 events, 39 complete shards and 458 roster candidates. Run #180's
actual worker reports total 105,759.26 elapsed worker seconds (29.38 hours),
15 admitted shards and zero genuine forecasts. The old one-batch selection
admits five games and leaves seven complete-event slot exclusions and one
horizon exclusion. Elapsed software time does not establish billed usage or
individual model timings. [Run #180](https://github.com/NickNicky19/Nicks-multisport-lab-project/actions/runs/48634841548)

## Arithmetic sensitivity on the exact plan

| Assumptions | Simulated games | Simulated shards |
| --- | ---: | ---: |
| Short launch, preparation and readback | 13 | 39 |
| 900-second global handoff | 11 | 33 |
| 2,400-second launch delay | 5 | 15 |
| 14 seconds per paired generation and 30 seconds per checkpoint | 0 | 0 |
| 61-second checkpoint | 0 | 0 |

The model charges one common capture per exact window and preserves its
actual T150, T105 and T90 gates. Existing source reservations can be supplied
by UTC hour. It charges separate worker launch, exact recovery, local PREPARE,
input, intent, status, OPEN, pair, final original readback, close-footprint and
handoff operations. The forecasting path currently shares the same
`PreparedLaws.started_at` timestamp across its shard. For 16 subjects, 25
seconds of setup, 14 seconds per pair and four 30-second checkpoints put the
last original at 369 seconds. Each checkpoint stays within 60 seconds, while
the whole shard fails the original 300-second recovery requirement. The
replay keeps this original timing semantics and does not retune either law.

For each tip group, a necessary overlap bound sums its serial shard work
through last original readback and compares it with 16 slots × 900 seconds.
Even granting free handoffs, a larger required total rules out completing
the group under those assumptions. Shorter totals are inconclusive. A test
with all thirteen games at once retains all 39 original shards, excludes the
unaffordable group and checks that stricter lower bound separately.

The three known full releases plus original standing reservations and one
more 39-shard plan give a 96,708-object lower bound and at most 3,292
uncommitted objects before other archived material and new source/metadata
costs. The replay does not certify funding. Short assumptions also assume
usable sources and omit actual cold transport contention and the hosted job
queue. The next native acceptance test must measure each named operation
under representative concurrent cold recovery, verify the entire source and
storage reservation, independently recover actual pointers and prove that the
next same-writer wave starts in time. Original records and cutoffs remain
binding.

## Reproduction

Run without write or network permissions from the repository root. Supply
the independently recovered owner-private plan file. Its SHA-256 for this
audit is `c591b5fdfdf53dc8600402ebb0e9638b380f31e28174c919dc9e7b8d4184ac03`.

```bash
python3 -m multisport_lab.nba_wave_replay /path/to/exact-plan.json \
  --planning-start 2026-12-10T20:03:13.185084Z \
  --scenario short_assumptions
python3 -m unittest discover -s tests -p test_nba_wave_replay.py -v
python3 -O -m unittest discover -s tests -p test_nba_wave_replay.py -v
```

Each simulation reports every eligible original game and shard with its
successful timing or exact failure. It counts no actual forecasts. No frozen
producer, original archive or published site asset belongs to this candidate.
