"""Read-only backfill of an existing owner's authored NFL Website history."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import subprocess

from multisport_lab.integrity import IntegrityError, canonical, utc
from multisport_lab.market_archive import MAX_ROWS, retain_partition

SHA = re.compile(r"[a-f0-9]{40}")
BOARD_PATH = "output/data/week.json"
MAX_BOARD = 8 * 1024 * 1024


def board_objects(repo, revision):
    if not SHA.fullmatch(revision):
        raise IntegrityError("Pin the exact NFL Website Git revision for private import")
    result = subprocess.run(["git", "-C", str(repo), "log", "--no-renames", "--raw", "--no-abbrev",
                             "--format=REV %H %cI", "--full-history", revision, "--", BOARD_PATH],
                            check=True, capture_output=True, text=True)
    histories = []
    current = None
    for line in result.stdout.splitlines():
        if line.startswith("REV "):
            _, commit, clock = line.split()
            current = commit, clock
        elif line.startswith(":"):
            _, _, _, blob, status = line.split()[:5]
            if status in {"A", "M"} and blob != "0"*40:
                if not current or not SHA.fullmatch(blob) or not SHA.fullmatch(current[0]):
                    raise IntegrityError("Invalid exact NFL Website Git history")
                histories.append((*current, blob))
    if not histories or len(histories) > 4096:
        raise IntegrityError("Missing or oversized NFL Website Git provenance inventory")
    return histories


def board_rows(raw, *, commit, commit_clock, blob):
    if sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() != blob:
        raise IntegrityError("NFL Website board differs from its expected Git blob")
    board = json.loads(raw)
    season, week = int(board["season"]), int(board["week"])
    generated = board.get("generated_at")
    if generated is not None:
        utc(generated)
    utc(commit_clock)
    events = {str(game["id"]): game for game in board["games"]}
    if len(events) != len(board["games"]):
        raise IntegrityError("Ambiguous duplicate game identity in NFL Website board")
    body_hash = sha256(raw).hexdigest()
    gaps = Counter()
    for p_index, player in enumerate(board["players"]):
        if not player.get("game_id") or not player.get("id"):
            gaps["MISSING_EXACT_PLAYER_OR_EVENT"] += len(player["props"])
            continue
        event_id, player_id = str(player["game_id"]), str(player["id"])
        game = events.get(event_id)
        if game is None or not game.get("kickoff"):
            gaps["NO_VERIFIED_BOARD_GAME_CLOCK"] += len(player["props"])
            continue
        pre_by_board_clock = bool(generated and game.get("state") == "pre"
                                  and utc(generated) <= utc(commit_clock) < utc(game["kickoff"]))
        for index, prop in enumerate(player["props"]):
            base = dict(sport="NFL", league="NFL", provider="NickNicky19/nicks-expert-nfl-picks",
                        event_namespace="espn", event_id=event_id, subject_namespace="nfl-site-player",
                        subject_id=player_id, category=prop["key"], period="UNKNOWN", variant="UNKNOWN",
                        availability="UNKNOWN", phase="UNKNOWN", source_observed_at=None,
                        first_seen_at=None, retrieved_at=None, issued_at=None, scheduled_at=game["kickoff"],
                        actual_start_at=None, source_body_sha256=body_hash, source_revision=commit,
                        source_row_key=f"players/{p_index}/props/{index}", rules_revision=None,
                        import_scope="PRIVATE_REPLAY")
            metadata = {"source_blob":blob, "git_commit_at":commit_clock, "board_generated_at":generated,
                        "season":season, "week":week, "board_state":game.get("state"),
                        "player_name":player.get("name"), "team":player.get("team"),
                        "opponent":player.get("opp"), "pre_by_board_clock":pre_by_board_clock}
            source = prop.get("line_from")
            if source == "dk" and prop.get("line") is not None:
                yield base | dict(product="DraftKings via ESPN (board attribution)", threshold=str(prop["line"]),
                                  side="UNKNOWN", price=None, source_fields=metadata | {"dk_open":prop.get("dk_open")})
            sleeper = prop.get("sleeper") or {}
            if sleeper.get("line") is not None:
                for side in ("over", "under"):
                    value = sleeper.get(side)
                    yield base | dict(product="Sleeper (board attribution)", threshold=str(sleeper["line"]),
                                      side=side.upper(), price={"unit":"ENTRY_MULTIPLIER","value":str(value)} if value is not None else None,
                                      source_fields=metadata)
            elif source == "sleeper" and prop.get("line") is not None:
                yield base | dict(product="Sleeper (board attribution)", threshold=str(prop["line"]),
                                  side="UNKNOWN", price=None, source_fields=metadata)
            elif source not in {"dk","sleeper"}:
                gaps["UNMAPPED_SOURCE"] += 1
    return gaps


def archive_history(repo, revision, destination):
    destination.mkdir(mode=0o700, parents=True, exist_ok=True)
    board_index, partitions, buffered = [], [], []
    totals = Counter()
    with subprocess.Popen(["git", "--no-lazy-fetch", "-C", str(repo), "cat-file", "--batch"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as git:
        for commit, clock, blob in board_objects(repo, revision):
            git.stdin.write((blob+"\n").encode()); git.stdin.flush()
            header = git.stdout.readline().split()
            if len(header) != 3 or header[1] != b"blob" or not 0 < int(header[2]) <= MAX_BOARD:
                raise IntegrityError("Retain the bounded exact Git board blob before private replay: "+blob)
            raw = git.stdout.read(int(header[2]))
            if git.stdout.read(1) != b"\n":
                raise IntegrityError("Incomplete original NFL board bytes")
            count = 0
            observations = board_rows(raw, commit=commit, commit_clock=clock, blob=blob)
            while True:
                try:
                    row = next(observations)
                except StopIteration as completed:
                    gaps = completed.value
                    break
                count += 1
                totals[row["product"]] += 1
                totals["PROVIDER_SOURCE_CLOCK_PRESENT"] += row["source_observed_at"] is not None
                buffered.append(row)
                if len(buffered) == MAX_ROWS:
                    partitions.append(retain_partition(destination/"rows", buffered))
                    buffered.clear()
            board_index.append({"commit":commit,"commit_at":clock,"git_blob":blob,"source_sha256":sha256(raw).hexdigest(),
                                "source_bytes":len(raw),"normalized_rows":count,"gaps":dict(gaps)})
        git.stdin.close()
        if git.wait():
            raise IntegrityError("Exact local Git board read failed")
    if buffered:
        partitions.append(retain_partition(destination/"rows", buffered))
    manifest = {"schema_version":"nml-nfl-owner-board-archive-v1","revision":revision,
                "scope":"OWNER_PRIVATE_BOARD_REPLAY", "boards":board_index,"partitions":partitions,"totals":dict(totals)}
    raw = canonical(manifest)
    path = destination/("manifest-"+sha256(raw).hexdigest()+".json")
    try:
        with path.open("xb") as output:
            output.write(raw)
    except FileExistsError:
        if path.read_bytes() != raw:
            raise IntegrityError("Existing immutable board manifest differs")
    print(json.dumps({"manifest":str(path),"boards":len(board_index),"totals":dict(totals),
                      "partitions":len(partitions),"wire_bytes":sum(row["bytes"] for row in partitions),
                      "source_bytes":sum(row["source_bytes"] for row in board_index)},sort_keys=True))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--destination", type=Path, required=True)
    args = parser.parse_args()
    archive_history(args.repo, args.revision, args.destination)
