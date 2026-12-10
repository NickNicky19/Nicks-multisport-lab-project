#!/usr/bin/env python3
"""Grade a witnessed game pilot packet offline from a retained final source pack."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from multisport_lab.integrity import canonical, _bounded_bytes, load_json
from multisport_lab.nba_game_research_grading import append_game_result
from multisport_lab.sdv_production_archive import FileArchive
from multisport_lab.sdv_production_runner import MAX_INDEX_BYTES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packet', type=Path, required=True)
    parser.add_argument('--witness', type=Path, required=True)
    parser.add_argument('--packet-sha256', required=True)
    parser.add_argument('--specification-sha256', required=True)
    parser.add_argument('--retained-registry', type=Path, required=True)
    parser.add_argument('--final-attempt-id', required=True)
    parser.add_argument('--archived-attempt-reference', type=Path)
    parser.add_argument('--event-id', required=True)
    parser.add_argument('--archive-cache', type=Path, required=True)
    parser.add_argument('--evidence-root', type=Path, required=True)
    args = parser.parse_args()
    if not args.archive_cache.is_dir():
        parser.error('--archive-cache must be an already restored archive directory')
    evidence = args.evidence_root.absolute()
    if evidence.is_relative_to(ROOT) or ROOT.is_relative_to(evidence):
        parser.error('--evidence-root must be outside the source repository and its parents')
    archive_chapter = load_json(args.archived_attempt_reference, max_bytes=4096) if args.archived_attempt_reference else None
    result = append_game_result(evidence,
                                raw=_bounded_bytes(args.packet, 512 * 1024),
                                witness=load_json(args.witness, max_bytes=8192),
                                packet_sha256=args.packet_sha256,
                                specification_sha256=args.specification_sha256,
                                registered_snapshot=load_json(args.retained_registry, max_bytes=MAX_INDEX_BYTES),
                                archive=FileArchive(args.archive_cache), event_id=args.event_id,
                                source_attempt_id=args.final_attempt_id, attempt_chapter_ref=archive_chapter)
    print(canonical(result).decode())


if __name__ == '__main__':
    main()
