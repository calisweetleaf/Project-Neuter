#!/usr/bin/env python3
"""Measure reset-epoch trajectory starts from a Pass 1 accounting ledger.

This is a targeted laptop methodology-revision measurement, not a replacement
for Pass 1 or Pass 3.  It consumes the compact derived ledger only and writes
all findings under a new ``outputs/<run-id>/`` directory.

For each exact reset epoch under a nominal limiter tuple, the script records
the first observed event and compares it with the first ledger event in that
same session.  The comparison tests the limited observation hypothesis that a
new reset trajectory first becomes visible at, or shortly after, a client
session starts.  It does *not* claim to observe a server-side reset creation:
the first retained observation is only an upper bound on its age.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, Tuple


PASS1_RUN = "laptop-20260820-221938"
TARGET = ("codex", "prolite", "primary", 10080)
THRESHOLDS_SECONDS = (1, 5, 30, 60, 300)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def role_rows(event: Dict[str, Any]) -> Iterable[Tuple[Tuple[str, str, str, int], int, float]]:
    for role in ("primary", "secondary"):
        reset = event.get(f"{role}_reset")
        window = event.get(f"{role}_window")
        if reset is None or window is None:
            continue
        try:
            reset_epoch = int(round(float(reset)))
            window_minutes = int(window)
        except (TypeError, ValueError):
            continue
        yield (
            (str(event.get("limit_id") or ""), str(event.get("plan_type") or ""), role, window_minutes),
            reset_epoch,
            float(event["ts_epoch"]),
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--source-run", default=PASS1_RUN)
    parser.add_argument("--run-id", required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    ledger = root / "outputs" / args.source_run / "accounting_events.jsonl"
    out_dir = root / "outputs" / args.run_id
    if not ledger.is_file():
        raise SystemExit(f"missing derived ledger: {ledger}")
    if out_dir.exists():
        raise SystemExit(f"output exists; refusing overwrite: {out_dir}")
    out_dir.mkdir(parents=True)

    session_start: Dict[str, float] = {}
    trajectories: Dict[Tuple[Tuple[str, str, str, int], int], Dict[str, Any]] = {}
    nominal_counts: Counter[Tuple[str, str, str, int]] = Counter()
    row_count = 0
    malformed = 0

    with ledger.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
                ts = float(event["ts_epoch"])
                session_id = str(event["session_id"])
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                malformed += 1
                continue
            row_count += 1
            session_start[session_id] = min(session_start.get(session_id, math.inf), ts)
            for nominal, reset_epoch, event_ts in role_rows(event):
                nominal_counts[nominal] += 1
                key = (nominal, reset_epoch)
                candidate = {
                    "nominal": nominal,
                    "reset_epoch": reset_epoch,
                    "first_observed_ts": event_ts,
                    "first_observed_file": event.get("file"),
                    "first_observed_line": event.get("line"),
                    "first_observed_session_id": session_id,
                    "first_observed_pct": event.get(f"{nominal[2]}_pct"),
                }
                prior = trajectories.get(key)
                if prior is None or (event_ts, str(event.get("file")), event.get("line", 0)) < (
                    prior["first_observed_ts"], str(prior["first_observed_file"]), prior["first_observed_line"]
                ):
                    trajectories[key] = candidate

    target_rows = []
    all_by_nominal: Dict[Tuple[str, str, str, int], list[Dict[str, Any]]] = defaultdict(list)
    for record in trajectories.values():
        session_ts = session_start[record["first_observed_session_id"]]
        offset = record["first_observed_ts"] - session_ts
        record = dict(record)
        record["nominal"] = {
            "limit_id": record["nominal"][0],
            "plan_type": record["nominal"][1],
            "role": record["nominal"][2],
            "window_minutes": record["nominal"][3],
        }
        record["first_observed_at"] = iso(record.pop("first_observed_ts"))
        record["session_first_ledger_event_at"] = iso(session_ts)
        record["offset_from_session_first_event_seconds"] = round(offset, 3)
        all_by_nominal[(record["nominal"]["limit_id"], record["nominal"]["plan_type"], record["nominal"]["role"], record["nominal"]["window_minutes"])].append(record)
        if (record["nominal"]["limit_id"], record["nominal"]["plan_type"], record["nominal"]["role"], record["nominal"]["window_minutes"]) == TARGET:
            target_rows.append(record)

    target_rows.sort(key=lambda r: (r["first_observed_at"], r["reset_epoch"]))
    for index, record in enumerate(target_rows, 1):
        record["trajectory_ordinal"] = index

    summaries = []
    for nominal, records in sorted(all_by_nominal.items()):
        offsets = sorted(r["offset_from_session_first_event_seconds"] for r in records)
        summaries.append({
            "nominal": {"limit_id": nominal[0], "plan_type": nominal[1], "role": nominal[2], "window_minutes": nominal[3]},
            "ledger_role_observations": nominal_counts[nominal],
            "exact_reset_epochs": len(records),
            "first_observation_offsets_seconds": {
                "min": offsets[0], "median": (offsets[(len(offsets)-1)//2] + offsets[len(offsets)//2]) / 2,
                "max": offsets[-1],
                "at_or_under_seconds": {str(t): sum(o <= t for o in offsets) for t in THRESHOLDS_SECONDS},
            },
        })

    target_offsets = [r["offset_from_session_first_event_seconds"] for r in target_rows]
    result = {
        "schema_version": 1,
        "measurement": "trajectory_start_anchoring",
        "source": {
            "run_id": args.source_run,
            "relative_ledger": f"outputs/{args.source_run}/accounting_events.jsonl",
            "sha256": sha256_file(ledger),
        },
        "method": {
            "trajectory_identity": "exact (limit_id, plan_type, role, window_minutes, reset_epoch)",
            "session_start": "earliest retained accounting-ledger event for session_id",
            "anchoring_test": "first retained observation of an exact reset epoch minus session_start of the observing session",
            "interpretation_boundary": "A small offset supports only session-observation co-occurrence; it cannot establish server-side reset creation or client restart causality.",
        },
        "input": {"ledger_rows": row_count, "malformed_ledger_rows": malformed, "sessions_with_ledger_events": len(session_start), "exact_reset_trajectories": len(trajectories)},
        "target": {"nominal": {"limit_id": TARGET[0], "plan_type": TARGET[1], "role": TARGET[2], "window_minutes": TARGET[3]}, "trajectory_count": len(target_rows), "offsets_seconds": target_offsets, "at_or_under_seconds": {str(t): sum(o <= t for o in target_offsets) for t in THRESHOLDS_SECONDS}},
        "nominal_summaries": summaries,
        "finding_status": "measurement only; no scope or reset-causality conclusion",
    }
    with (out_dir / "trajectory_start_anchoring.json").open("w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    with (out_dir / "trajectory_start_anchoring_target.jsonl").open("w", encoding="utf-8") as handle:
        for row in target_rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    manifest = {name: {"sha256": sha256_file(out_dir / name), "bytes": (out_dir / name).stat().st_size} for name in ("trajectory_start_anchoring.json", "trajectory_start_anchoring_target.jsonl")}
    with (out_dir / "manifest.json").open("w", encoding="utf-8") as handle:
        json.dump({"schema_version": 1, "files": manifest}, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
