#!/usr/bin/env python3
"""Condense overlapping fixed-width replay-sequence candidates into runs.

``measure_replay_sequences.py`` emits every matching width-N window.  Long
replays therefore appear as many overlapping candidates.  This post-processor
collapses candidates with the same cross-session ordinal offset into maximal
contiguous runs, preserving the original candidate file as provenance.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--source-run", required=True, help="run containing replay_sequence_candidates.jsonl")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--minimum-run", type=int, default=8)
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    source = root / "outputs" / args.source_run / "replay_sequence_candidates.jsonl"
    out = root / "outputs" / args.run_id
    if not source.is_file():
        raise SystemExit(f"missing candidate source: {source}")
    if out.exists():
        raise SystemExit(f"output exists; refusing overwrite: {out}")
    if args.minimum_run < 8:
        raise SystemExit("--minimum-run must be >= 8")
    out.mkdir(parents=True)
    pairs: dict[tuple[str, str, int], dict[int, tuple[dict, dict]]] = defaultdict(dict)
    candidate_rows = 0
    for line in source.open(encoding="utf-8"):
        candidate = json.loads(line)
        candidate_rows += 1
        occurrences = candidate["occurrences"]
        for i, first in enumerate(occurrences):
            for second in occurrences[i + 1:]:
                if first["session_id"] == second["session_id"]:
                    continue
                left, right = sorted((first, second), key=lambda item: item["session_id"])
                key = (left["session_id"], right["session_id"], right["start_ordinal"] - left["start_ordinal"])
                pairs[key][left["start_ordinal"]] = (left, right)
    runs = []
    for (left_session, right_session, offset), starts in pairs.items():
        ordered = sorted(starts)
        block = []
        for start in ordered + [None]:
            if start is not None and (not block or start == block[-1] + 1):
                block.append(start)
                continue
            if block:
                length = len(block) + 7  # candidate windows are fixed at 8
                if length >= args.minimum_run:
                    left, right = starts[block[0]]
                    runs.append({
                        "left_session_id": left_session, "right_session_id": right_session,
                        "ordinal_offset_right_minus_left": offset, "matched_snapshot_count": length,
                        "candidate_windows_condensed": len(block),
                        "left_start": {key: left[key] for key in ("start_ts_epoch", "file", "line", "start_ordinal")},
                        "right_start": {key: right[key] for key in ("start_ts_epoch", "file", "line", "start_ordinal")},
                    })
            block = []
            if start is not None:
                block.append(start)
    runs.sort(key=lambda row: (-row["matched_snapshot_count"], row["left_start"]["start_ts_epoch"], row["left_session_id"], row["right_session_id"]))
    case2 = [row for row in runs if {row["left_session_id"][:8], row["right_session_id"][:8]} == {"019f818e", "019f87de"}]
    summary = {
        "schema_version": 1, "measurement": "condensed_cross_session_sequence_runs",
        "source": {"run_id": args.source_run, "relative_candidates": f"outputs/{args.source_run}/replay_sequence_candidates.jsonl", "sha256": sha256(source)},
        "method": {"candidate_width": 8, "run_identity": "same ordered session pair and same start-ordinal offset with consecutive source windows", "interpretation_boundary": "A run is a compact structural replay candidate, not a server-accounting conclusion."},
        "input": {"candidate_rows": candidate_rows, "cross_session_pair_offset_groups": len(pairs)},
        "result": {"condensed_runs": len(runs), "case2_runs": len(case2), "longest_matched_snapshot_count": runs[0]["matched_snapshot_count"] if runs else 0},
    }
    with (out / "replay_run_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True); handle.write("\n")
    with (out / "replay_runs.jsonl").open("w", encoding="utf-8") as handle:
        for run in runs:
            handle.write(json.dumps(run, sort_keys=True) + "\n")
    files = ["replay_run_summary.json", "replay_runs.jsonl"]
    with (out / "manifest.json").open("w", encoding="utf-8") as handle:
        json.dump({"schema_version": 1, "files": {name: {"sha256": sha256(out / name), "bytes": (out / name).stat().st_size} for name in files}}, handle, indent=2, sort_keys=True); handle.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
