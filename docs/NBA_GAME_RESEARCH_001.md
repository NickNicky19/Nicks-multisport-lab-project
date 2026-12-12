# Zero-fit NBA game research

`NBA-PREGAME-RESEARCH-20261210-001` is a separate, owner-authorized one-time study. It retains the complete December 10, 2026 America/Chicago slate of 13 games. Original production inputs, timings, forecasts, and grades retain their existing identifiers and eligibility.

## Frozen origin and models

The shared information cutoff was 23:17 UTC. Predictions were computed from the authenticated SportsDataverse NBA schedule and team box score releases. History ends with the 342nd earlier regular season game on December 9 at 02:30 UTC, using Central dates strictly before the target. Fourteen games in that history used overtime. Both team estimates are within the frozen possession range and disagree by at most 8.6 possessions. Their average is the common denominator for each team's rating. The pace adjustment uses 48 regulation minutes and five additional minutes per overtime period.

- G0 projects each side from the mean of its earlier season points per game and its opponent's points allowed per game.
- G1 blends both teams' average regulation-equivalent pace. Points per expected possession use own offense times opponent defense divided by league scoring efficiency. The frozen possession approximation is `FGA + 0.44 × FTA − OREB + total turnovers`.
- G2 averages the G0 estimate and its fixed prior-ten variant. Both teams must have ten prior games.
- Always-home and earlier winning percentage are separate winner controls. An exact score or rate tie abstains. Supported point forecasts use unrounded values to determine the winner.
- G3 requires contemporaneous market evidence. The pilot had zero admitted game lines, moneylines or market prices. Scores do not supply win or blowout probabilities.

The publisher-described license is CC BY 4.0. The data are ESPN-derived via hoopR and packaged by SportsDataverse. The Lab verifies source bytes, normalizes the data and computes these research forecasts. No direct ESPN access or endorsement follows from that attribution. Scope for any future publisher capture or public data export must be evaluated independently.

## Private originals and final verification

The exact specification SHA-256 is `bf4c2db17a8f7cd1ed4f12ca3ae8f80666f72eb94665ebcb0be8da7c1d3a66ee`. Its separate private witness was independently read back by 23:14:25 UTC. Forecast generation completed at 23:17:01.143721 UTC. Packet SHA-256 `fd1ec46436c84dcfc06b56518adce70575a1fb818250f41353cdfa5a9ff81dc9` and canonical packet identity `463eb9b541a42a05ae828c48773449f86fc5ddfd5a80808e3c91304d8db2b725` were independently witnessed and read back by 23:17:28 UTC. The first scheduled tipoff was December 11 at 00:00 UTC. Exact earlier availability and prediction evidence are retained owner-private. No private page ID or original supplier body is part of this document.

After a native schedule and player-box final pack is legitimately captured, independently restore its retained registry and referenced archives. Feed those exact offline bytes into the following command once per event. The packet and witness must be the originals independently recovered from their respective evidence stores. For an archived attempt supply its exact `--archived-attempt-reference` from that registry. If no timely genuine native final capture covers the matchup, its grade stays pending until a reviewed source path qualifies.

```bash
python3 scripts/grade_nba_game_research.py \
  --packet "$PRIVATE/game-pregame-packet.json" \
  --witness "$PRIVATE/game-pregame-packet-witness.json" \
  --packet-sha256 fd1ec46436c84dcfc06b56518adce70575a1fb818250f41353cdfa5a9ff81dc9 \
  --specification-sha256 bf4c2db17a8f7cd1ed4f12ca3ae8f80666f72eb94665ebcb0be8da7c1d3a66ee \
  --retained-registry "$REGISTRY" --final-attempt-id "$ATTEMPT" \
  --archive-cache "$ARCHIVE_CACHE" --event-id "$EVENT" \
  --evidence-root "$PRIVATE_GRADES"
```

The grader checks the matched season, original tipoff, exact teams and side assignments, source clocks, final regular or overtime period, and both final player points totals. DNP points cannot be treated as scoring. Postponed, cancelled, missing, unresolved and nonfinal captures emit their own status without a statistical grade. A later verified change creates a new final and grade, each naming its predecessor. Repeating old or new exact evidence leaves already written records unchanged. The output is a private separate receipt chain. The script performs no collection, wagers, public export, or writes to production. It creates no recurring scheduler.

Track common-game head-to-head populations, winners and abstentions, with numerical bias, MAE and RMSE for both team scores, margin and total. Exact spreads and totals can be scored as wins, losses or pushes when genuinely admitted. A complete-slate success requires full coverage and all winners correct. This small prospective pilot provides an operating witness and descriptive scores after final verification.
