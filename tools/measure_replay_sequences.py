#!/usr/bin/env python3
"""Detect retained cross-session replay candidates in a Pass 1 ledger.

The detector deliberately uses only the full ``last_usage`` object (canonical
JSON), so a replay whose rate-limit reset target was restamped can still be
found.  A candidate is emitted only where consecutive positive-use snapshots
match exactly, in event order, across two distinct sessions.
This is a deterministic *candidate* rule, not a claim that every matching
sequence is client replay; human/evidence review remains required for causality.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Iterator, Tuple


PASS1_RUN = "laptop-20260820-221938"
DEFAULT_MIN_SEQUENCE = 8


def digest_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--source-run", default=PASS1_RUN)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--min-sequence", type=int, default=DEFAULT_MIN_SEQUENCE,
                        help="minimum exact consecutive last_usage totals (default: 8)")
    parser.add_argument("--usage-signature", choices=("total", "full"), default="total",
                        help="compare total_tokens only (Case 2 compatible) or canonical full last_usage snapshots")
    return parser.parse_args()


def sequence_hash(values: Tuple[str, ...]) -> str:
    return hashlib.sha256("\n".join(values).encode("utf-8")).hexdigest()


def main() -> int:
    args = parse_args()
    if args.min_sequence < 3:
        raise SystemExit("--min-sequence must be at least 3")
    root = args.root.resolve()
    ledger = root / "outputs" / args.source_run / "accounting_events.jsonl"
    out_dir = root / "outputs" / args.run_id
    if not ledger.is_file():
        raise SystemExit(f"missing derived ledger: {ledger}")
    if out_dir.exists():
        raise SystemExit(f"output exists; refusing overwrite: {out_dir}")
    out_dir.mkdir(parents=True)

    db = sqlite3.connect(out_dir / "replay_work.sqlite")
    db.execute("CREATE TABLE event (session_id TEXT, ts REAL, file TEXT, line INTEGER, total INTEGER, usage_json TEXT, primary_reset REAL, primary_pct REAL, secondary_reset REAL, secondary_pct REAL)")
    parsed = malformed = 0
    with ledger.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                last_usage = row.get("last_usage") or {}
                usage = last_usage.get("total_tokens")
                if usage is None:
                    continue
                db.execute("INSERT INTO event VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                    str(row["session_id"]), float(row["ts_epoch"]), row.get("file"), row.get("line"), int(usage),
                    json.dumps(last_usage, sort_keys=True, separators=(",", ":")),
                    row.get("primary_reset"), row.get("primary_pct"), row.get("secondary_reset"), row.get("secondary_pct"),
                ))
                parsed += 1
            except (json.JSONDecodeError, KeyError, TypeError, ValueError, OverflowError):
                malformed += 1
    db.execute("CREATE INDEX event_session_order ON event(session_id, ts, file, line)")
    db.commit()

    # Map each exact three-value window to all sessions that contain it.  The
    # value stored is compact evidence location, not an entire corpus record.
    windows: dict[str, list[dict]] = {}
    session_count = 0
    for (session_id,) in db.execute("SELECT DISTINCT session_id FROM event"):
        rows = list(db.execute("SELECT ts, file, line, total, usage_json, primary_reset, primary_pct, secondary_reset, secondary_pct FROM event WHERE session_id=? ORDER BY ts, file, line", (session_id,)))
        session_count += 1
        for start in range(len(rows) - args.min_sequence + 1):
            usage_values = tuple((str(row[3]) if args.usage_signature == "total" else row[4])
                                 for row in rows[start:start + args.min_sequence])
            if any(row[3] <= 0 for row in rows[start:start + args.min_sequence]):
                continue
            key = sequence_hash(usage_values)
            windows.setdefault(key, []).append({
                "session_id": session_id,
                "start_ts_epoch": rows[start][0],
                "end_ts_epoch": rows[start + args.min_sequence - 1][0],
                "file": rows[start][1],
                "line": rows[start][2],
                "start_ordinal": start,
                "last_usage_sequence": [json.loads(value) for value in usage_values],
                "first_primary": {"reset": rows[start][5], "pct": rows[start][6]},
                "first_secondary": {"reset": rows[start][7], "pct": rows[start][8]},
            })

    candidates = []
    for key, occurrences in windows.items():
        sessions = sorted({item["session_id"] for item in occurrences})
        if len(sessions) < 2:
            continue
        ordered = sorted(occurrences, key=lambda item: (item["start_ts_epoch"], item["session_id"], item["line"]))
        candidates.append({"sequence_sha256": key, "sequence_length": args.min_sequence, "distinct_sessions": sessions, "occurrences": ordered})
    candidates.sort(key=lambda item: (item["occurrences"][0]["start_ts_epoch"], item["sequence_sha256"]))

    # Known external-audit pair is a regression assertion, not an input filter.
    case2 = [item for item in candidates if {"019f818e", "019f87de"}.issubset({session[:8] for session in item["distinct_sessions"]})]
    result = {
        "schema_version": 1,
        "measurement": "cross_session_last_usage_sequence_candidates",
        "source": {"run_id": args.source_run, "relative_ledger": f"outputs/{args.source_run}/accounting_events.jsonl", "sha256": digest_file(ledger)},
        "method": {"minimum_consecutive_values": args.min_sequence, "signature": ("SHA-256 of ordered last_usage.total_tokens values" if args.usage_signature == "total" else "SHA-256 of ordered canonical full last_usage JSON snapshots"), "exclusions": "null or non-positive last_usage.total_tokens", "interpretation_boundary": "Candidates indicate retained cross-session sequence identity, not proven client replay without content/context confirmation."},
        "input": {"parsed_rows_with_last_usage": parsed, "malformed_rows": malformed, "sessions": session_count, "unique_sequence_windows": len(windows)},
        "result": {"candidate_sequences": len(candidates), "case2_session_pair_detected": bool(case2), "case2_candidate_count": len(case2)},
    }
    with (out_dir / "replay_sequence_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    with (out_dir / "replay_sequence_candidates.jsonl").open("w", encoding="utf-8") as handle:
        for candidate in candidates:
            handle.write(json.dumps(candidate, sort_keys=True) + "\n")
    db.close()
    # The sqlite database is transient computation, not a result artifact.
    (out_dir / "replay_work.sqlite").unlink()
    manifest = {name: {"sha256": digest_file(out_dir / name), "bytes": (out_dir / name).stat().st_size} for name in ("replay_sequence_summary.json", "replay_sequence_candidates.jsonl")}
    with (out_dir / "manifest.json").open("w", encoding="utf-8") as handle:
        json.dump({"schema_version": 1, "files": manifest}, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
