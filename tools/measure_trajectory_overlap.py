#!/usr/bin/env python3
"""Measure overlapping exact reset-epoch observation windows from Pass 1.

An overlap means two distinct reset epochs beneath the same nominal limiter
tuple were observed at the same retained wall-clock time.  It proves neither
the ownership nor server semantics of either counter, but it falsifies a
single-trajectory model for that tuple over the overlapping interval.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PASS1_RUN = "laptop-20260820-221938"
DEFAULT_TARGET = ("codex", "prolite", "secondary", 10080)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--source-run", default=PASS1_RUN)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--limit-id", default=DEFAULT_TARGET[0])
    parser.add_argument("--plan-type", default=DEFAULT_TARGET[1])
    parser.add_argument("--role", choices=("primary", "secondary"), default=DEFAULT_TARGET[2])
    parser.add_argument("--window-minutes", type=int, default=DEFAULT_TARGET[3])
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def iso(value: float) -> str:
    return datetime.fromtimestamp(value, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    ledger = root / "outputs" / args.source_run / "accounting_events.jsonl"
    out = root / "outputs" / args.run_id
    if not ledger.is_file():
        raise SystemExit(f"missing derived ledger: {ledger}")
    if out.exists():
        raise SystemExit(f"output exists; refusing overwrite: {out}")
    out.mkdir(parents=True)
    # ``<null>`` names an actually absent field rather than the literal text;
    # early desktop telemetry predates populated limit_id/plan_type metadata.
    limit_id = None if args.limit_id == "<null>" else args.limit_id
    plan_type = None if args.plan_type == "<null>" else args.plan_type
    target = (limit_id, plan_type, args.role, args.window_minutes)
    reset_key, window_key = f"{args.role}_reset", f"{args.role}_window"
    epochs: dict[int, dict[str, Any]] = {}
    malformed = matched = 0
    with ledger.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                window = row.get(window_key)
                if window is None:
                    continue
                if (row.get("limit_id"), row.get("plan_type"), args.role, int(window)) != target:
                    continue
                reset = int(round(float(row[reset_key])))
                ts = float(row["ts_epoch"])
            except (json.JSONDecodeError, TypeError, ValueError, KeyError):
                malformed += 1
                continue
            matched += 1
            current = epochs.setdefault(reset, {"reset_epoch": reset, "first_ts_epoch": ts, "last_ts_epoch": ts, "observations": 0, "sessions": set(), "files": set()})
            current["first_ts_epoch"] = min(current["first_ts_epoch"], ts)
            current["last_ts_epoch"] = max(current["last_ts_epoch"], ts)
            current["observations"] += 1
            current["sessions"].add(row.get("session_id"))
            current["files"].add(row.get("file"))
    windows = []
    for item in epochs.values():
        windows.append({
            "reset_epoch": item["reset_epoch"], "first_observed_at": iso(item["first_ts_epoch"]), "last_observed_at": iso(item["last_ts_epoch"]),
            "first_ts_epoch": item["first_ts_epoch"], "last_ts_epoch": item["last_ts_epoch"], "observations": item["observations"],
            "distinct_sessions": len(item["sessions"]), "distinct_files": len(item["files"]),
        })
    windows.sort(key=lambda item: (item["first_ts_epoch"], item["reset_epoch"]))
    overlaps = []
    active = []
    for window in windows:
        active = [previous for previous in active if previous["last_ts_epoch"] >= window["first_ts_epoch"]]
        for previous in active:
            start = max(previous["first_ts_epoch"], window["first_ts_epoch"])
            end = min(previous["last_ts_epoch"], window["last_ts_epoch"])
            overlaps.append({"reset_epoch_a": previous["reset_epoch"], "reset_epoch_b": window["reset_epoch"], "overlap_start_at": iso(start), "overlap_end_at": iso(end), "overlap_seconds": round(end - start, 3)})
        active.append(window)
    result = {
        "schema_version": 1, "measurement": "exact_reset_epoch_observation_window_overlap",
        "source": {"run_id": args.source_run, "relative_ledger": f"outputs/{args.source_run}/accounting_events.jsonl", "sha256": sha256(ledger)},
        "target": {"limit_id": target[0], "plan_type": target[1], "role": target[2], "window_minutes": target[3]},
        "method": {"trajectory_identity": "exact reset epoch within target nominal tuple", "window": "minimum to maximum retained observation timestamp per exact reset epoch", "interpretation_boundary": "Overlap falsifies a single trajectory for the nominal tuple over the observed interval; it does not establish account scope or server-side counter semantics."},
        "input": {"matched_observations": matched, "malformed_matching_rows": malformed, "exact_reset_epochs": len(windows)},
        "result": {"overlapping_epoch_pairs": len(overlaps), "max_concurrent_exact_epochs": max((sum(w["first_ts_epoch"] <= point <= w["last_ts_epoch"] for w in windows) for point in [x["first_ts_epoch"] for x in windows]), default=0)},
    }
    with (out / "trajectory_overlap_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True); handle.write("\n")
    with (out / "trajectory_observation_windows.jsonl").open("w", encoding="utf-8") as handle:
        for window in windows:
            handle.write(json.dumps(window, sort_keys=True) + "\n")
    with (out / "trajectory_overlap_pairs.jsonl").open("w", encoding="utf-8") as handle:
        for overlap in overlaps:
            handle.write(json.dumps(overlap, sort_keys=True) + "\n")
    files = ["trajectory_overlap_summary.json", "trajectory_observation_windows.jsonl", "trajectory_overlap_pairs.jsonl"]
    with (out / "manifest.json").open("w", encoding="utf-8") as handle:
        json.dump({"schema_version": 1, "files": {name: {"sha256": sha256(out / name), "bytes": (out / name).stat().st_size} for name in files}}, handle, indent=2, sort_keys=True); handle.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
