#!/usr/bin/env python3
"""Characterize desktop accounting regimes from an existing compact ledger.

This read-derived stage never accesses raw evidence.  It inventories every
observed `(limit_id, plan_type, primary_window, secondary_window)` structure,
selects the earliest observed rate-limit regime without assuming that the
desktop lane is wholly historical, and records its trajectory, overlap,
counter-movement, workload, and replay context.  It deliberately produces no
cross-device comparison and no entitlement conclusion.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_SOURCE_RUN = "desktop-20260821-124639"


def iso(value: float | None) -> str | None:
    if value is None:
        return None
    return datetime.fromtimestamp(value, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def label(value: Any) -> str:
    return "<null>" if value is None else str(value)


def median(values: list[float]) -> float | None:
    return statistics.median(values) if values else None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--source-run", default=DEFAULT_SOURCE_RUN)
    parser.add_argument("--replay-run", default="desktop-replay-runs-20260821")
    parser.add_argument("--run-id", required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    source_dir = root / "outputs" / args.source_run
    ledger = source_dir / "accounting_events.jsonl"
    sessions_path = source_dir / "session_accounting.json"
    replay_path = root / "outputs" / args.replay_run / "replay_run_summary.json"
    out = root / "outputs" / args.run_id
    for path in (ledger, sessions_path, replay_path):
        if not path.is_file():
            raise SystemExit(f"missing required derived input: {path}")
    if out.exists():
        raise SystemExit(f"output exists; refusing overwrite: {out}")
    out.mkdir(parents=True)

    regimes: dict[tuple[Any, Any, Any, Any], dict[str, Any]] = {}
    malformed = 0
    ledger_rows = rate_rows = 0
    with ledger.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                ts = float(row["ts_epoch"])
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                malformed += 1
                continue
            ledger_rows += 1
            pwin, swin = row.get("primary_window"), row.get("secondary_window")
            if pwin is None and swin is None:
                continue
            rate_rows += 1
            key = (row.get("limit_id"), row.get("plan_type"), pwin, swin)
            state = regimes.setdefault(key, {
                "first_ts": ts, "last_ts": ts, "observations": 0,
                "sessions": set(), "files": set(), "primary_pcts": set(),
                "secondary_pcts": set(), "primary_resets": set(), "secondary_resets": set(),
            })
            state["first_ts"] = min(state["first_ts"], ts)
            state["last_ts"] = max(state["last_ts"], ts)
            state["observations"] += 1
            state["sessions"].add(row.get("session_id"))
            state["files"].add(row.get("file"))
            if row.get("primary_pct") is not None:
                state["primary_pcts"].add(row["primary_pct"])
            if row.get("secondary_pct") is not None:
                state["secondary_pcts"].add(row["secondary_pct"])
            if row.get("primary_reset") is not None:
                state["primary_resets"].add(row["primary_reset"])
            if row.get("secondary_reset") is not None:
                state["secondary_resets"].add(row["secondary_reset"])

    inventory = []
    for key, state in regimes.items():
        inventory.append({
            "identity": {"limit_id": key[0], "plan_type": key[1], "primary_window_minutes": key[2], "secondary_window_minutes": key[3]},
            "first_observed_at": iso(state["first_ts"]), "last_observed_at": iso(state["last_ts"]),
            "first_ts_epoch": state["first_ts"], "last_ts_epoch": state["last_ts"],
            "observations": state["observations"], "distinct_sessions": len(state["sessions"]), "distinct_files": len(state["files"]),
            "primary_percent_range": ([min(state["primary_pcts"]), max(state["primary_pcts"])] if state["primary_pcts"] else None),
            "secondary_percent_range": ([min(state["secondary_pcts"]), max(state["secondary_pcts"])] if state["secondary_pcts"] else None),
            "raw_primary_reset_values": len(state["primary_resets"]), "raw_secondary_reset_values": len(state["secondary_resets"]),
        })
    inventory.sort(key=lambda item: (item["first_ts_epoch"], label(item["identity"]["limit_id"]), label(item["identity"]["plan_type"])))
    earliest = inventory[0]
    target = earliest["identity"]

    # Second compact-ledger pass, restricted to the evidence-selected earliest
    # structure.  This remains bounded by the candidate's own observations.
    epoch_windows = {"primary": {}, "secondary": {}}
    exact_reset_tuples: dict[str, dict[str, dict[str, Any]]] = {"primary": {}, "secondary": {}}
    target_sessions: set[str] = set()
    movement = {"primary": Counter(), "secondary": Counter()}
    previous: dict[tuple[str, int], tuple[float, float]] = {}
    with ledger.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                ts = float(row["ts_epoch"])
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                continue
            if (row.get("limit_id"), row.get("plan_type"), row.get("primary_window"), row.get("secondary_window")) != (
                target["limit_id"], target["plan_type"], target["primary_window_minutes"], target["secondary_window_minutes"]):
                continue
            if row.get("session_id"):
                target_sessions.add(row["session_id"])
            for role in ("primary", "secondary"):
                reset, pct = row.get(f"{role}_reset"), row.get(f"{role}_pct")
                if reset is None or pct is None:
                    continue
                try:
                    epoch = int(round(float(reset)))
                    percent = float(pct)
                except (TypeError, ValueError):
                    continue
                # Preserve every exact raw reset value separately from the
                # integer-normalized trajectory identity used for overlap.
                # The raw tuple export makes the normalization boundary
                # inspectable rather than silently collapsing it.
                raw_key = json.dumps(reset, sort_keys=True, separators=(",", ":"))
                raw = exact_reset_tuples[role].setdefault(raw_key, {
                    "identity": target,
                    "role": role,
                    "window_minutes": target[f"{role}_window_minutes"],
                    "raw_reset": reset,
                    "integer_normalized_reset_epoch": epoch,
                    "first_ts": ts,
                    "last_ts": ts,
                    "observations": 0,
                })
                raw["first_ts"] = min(raw["first_ts"], ts)
                raw["last_ts"] = max(raw["last_ts"], ts)
                raw["observations"] += 1
                window = epoch_windows[role].setdefault(epoch, {"first": ts, "last": ts, "observations": 0})
                window["first"] = min(window["first"], ts); window["last"] = max(window["last"], ts); window["observations"] += 1
                pkey = (role, epoch)
                old = previous.get(pkey)
                if old is not None:
                    if percent > old[1]: movement[role]["increases"] += 1
                    elif percent < old[1]: movement[role]["decreases"] += 1
                    else: movement[role]["unchanged"] += 1
                previous[pkey] = (ts, percent)

    overlap_report = {}
    for role, epochs in epoch_windows.items():
        windows = sorted(((epoch, value["first"], value["last"], value["observations"]) for epoch, value in epochs.items()), key=lambda x: (x[1], x[0]))
        active: list[tuple[int, float, float, int]] = []
        pairs = 0; max_concurrent = 0
        for window in windows:
            active = [item for item in active if item[2] >= window[1]]
            pairs += len(active)
            active.append(window)
            max_concurrent = max(max_concurrent, len(active))
        overlap_report[role] = {
            "integer_normalized_reset_epochs": len(windows),
            "exact_raw_reset_tuples": len(exact_reset_tuples[role]),
            "overlapping_epoch_pairs": pairs,
            "max_concurrent_epochs": max_concurrent,
            "counter_movement": {
                "increases": movement[role]["increases"],
                "decreases": movement[role]["decreases"],
                "unchanged": movement[role]["unchanged"],
            },
        }

    session_accounting = json.load(sessions_path.open())
    session_workloads = []
    for sid in sorted(target_sessions):
        if sid not in session_accounting:
            continue
        accounting = session_accounting[sid]
        session_workloads.append({
            "session_id": sid,
            "first_ts_epoch": accounting.get("first_ts"),
            "first_observed_at": iso(accounting.get("first_ts")),
            "last_ts_epoch": accounting.get("last_ts"),
            "last_observed_at": iso(accounting.get("last_ts")),
            "events": accounting.get("events", 0),
            "sum_last_input": accounting.get("sum_last_input", 0),
            "sum_last_cached": accounting.get("sum_last_cached", 0),
            "sum_last_output": accounting.get("sum_last_output", 0),
            "sum_last_reasoning": accounting.get("sum_last_reasoning", 0),
            "sum_last_total": accounting.get("sum_last_total", 0),
            "max_cum_total": accounting.get("max_cum_total", 0),
        })
    workload = [float(item["sum_last_total"] or 0) for item in session_workloads]
    replay = json.load(replay_path.open())
    candidate = {
        "identity": target, "first_observed_at": earliest["first_observed_at"], "last_observed_at": earliest["last_observed_at"],
        "observations": earliest["observations"], "target_sessions": len(target_sessions),
        "trajectory_overlap": overlap_report,
        "session_workload_last_usage_total": {"n": len(workload), "sum": sum(workload), "median": median(workload), "mean": statistics.fmean(workload) if workload else None, "min": min(workload) if workload else None, "max": max(workload) if workload else None, "boundary": "whole-session totals for sessions that contain the candidate regime; a session may contain other observed structures."},
        "session_workload_artifact": "desktop_earliest_session_workloads.json",
        "replay_context": {"source_run": args.replay_run, "condensed_runs": replay["result"]["condensed_runs"], "longest_matched_snapshot_count": replay["result"]["longest_matched_snapshot_count"], "boundary": "cross-session structural candidates, not an automatic exclusion policy."},
        "assessment": "The earliest observed desktop rate-limit regime is structurally identified. Its numerical burn rows require trajectory identity assessment before use as a baseline; this report supplies that assessment without producing cross-device synthesis.",
    }
    summary = {"schema_version": 1, "measurement": "desktop_regime_characterization", "source": {"run_id": args.source_run, "relative_ledger": f"outputs/{args.source_run}/accounting_events.jsonl", "sha256": sha256(ledger)}, "input": {"ledger_rows": ledger_rows, "malformed_ledger_rows": malformed, "rate_limit_rows": rate_rows, "observed_regimes": len(inventory)}, "method": {"regime_identity": "(limit_id, plan_type, primary_window_minutes, secondary_window_minutes)", "historical_candidate_rule": "earliest observed rate-limit regime; lane label is not used as a regime assumption", "trajectory_identity": "integer-normalized reset epoch within the evidence-selected regime", "cross_device": "not performed"}, "earliest_regime": candidate}
    for name, value in (("desktop_regime_inventory.json", inventory), ("desktop_earliest_regime.json", candidate), ("desktop_regime_summary.json", summary)):
        with (out / name).open("w", encoding="utf-8") as handle:
            json.dump(value, handle, indent=2, sort_keys=True); handle.write("\n")
    with (out / "desktop_earliest_exact_reset_tuples.jsonl").open("w", encoding="utf-8") as handle:
        rows = []
        for role in ("primary", "secondary"):
            for item in exact_reset_tuples[role].values():
                rows.append({
                    **item,
                    "first_observed_at": iso(item.pop("first_ts")),
                    "last_observed_at": iso(item.pop("last_ts")),
                })
        rows.sort(key=lambda item: (item["role"], item["integer_normalized_reset_epoch"], str(item["raw_reset"])))
        for item in rows:
            json.dump(item, handle, sort_keys=True)
            handle.write("\n")
    with (out / "desktop_earliest_session_workloads.json").open("w", encoding="utf-8") as handle:
        json.dump(session_workloads, handle, indent=2, sort_keys=True)
        handle.write("\n")
    files = ["desktop_regime_inventory.json", "desktop_earliest_regime.json", "desktop_regime_summary.json", "desktop_earliest_exact_reset_tuples.jsonl", "desktop_earliest_session_workloads.json"]
    with (out / "manifest.json").open("w", encoding="utf-8") as handle:
        json.dump({"schema_version": 1, "files": {name: {"sha256": sha256(out / name), "bytes": (out / name).stat().st_size} for name in files}}, handle, indent=2, sort_keys=True); handle.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
