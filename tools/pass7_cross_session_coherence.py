#!/usr/bin/env python3
"""Project Neuter Pass 7: exact-reset cross-session observation coherence.

Consumes only persisted Pass 1 accounting ledgers and replay-run inventories.
It quantifies how close *client-observed displayed percentages* are when two
different sessions report the same exact reset candidate near one another in
time. It neither equates reports with a server counter nor uses a coherence
result as a replay policy or entitlement estimate.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "laptop_ledger": "outputs/laptop-20260820-221938/accounting_events.jsonl",
    "desktop_ledger": "outputs/desktop-20260821-124639/accounting_events.jsonl",
    "laptop_replay_runs": "outputs/laptop-replay-runs-20260821/replay_runs.jsonl",
    "desktop_replay_runs": "outputs/desktop-replay-runs-20260821/replay_runs.jsonl",
}
TOLERANCES = (1, 5, 30, 60)
AUDIT_TOLERANCE = 5


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def label(value: object) -> str:
    return "null/missing" if value is None else str(value)


def iso(epoch: float) -> str:
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            try:
                yield line_number, json.loads(line)
            except json.JSONDecodeError as exc:
                raise SystemExit(f"FATAL malformed JSONL {path}:{line_number}: {exc}")


def replay_sessions(path: Path) -> set[str]:
    sessions: set[str] = set()
    for _, row in read_jsonl(path):
        sessions.add(row["left_session_id"])
        sessions.add(row["right_session_id"])
    return sessions


def percentile(values: list[float], fraction: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[round((len(ordered) - 1) * fraction)]


def write_csv(path: Path, rows: list[dict]) -> None:
    fields = sorted({field for row in rows for field in row})
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def coherence_stats(pairs: list[dict]) -> dict:
    diffs = [row["pct_abs_diff"] for row in pairs]
    return {
        "pairs": len(pairs),
        "same_pct_pairs": sum(diff == 0 for diff in diffs),
        "same_pct_fraction": sum(diff == 0 for diff in diffs) / len(diffs) if diffs else None,
        "within_1pct_fraction": sum(diff <= 1 for diff in diffs) / len(diffs) if diffs else None,
        "within_5pct_fraction": sum(diff <= 5 for diff in diffs) / len(diffs) if diffs else None,
        "median_abs_pct_diff": statistics.median(diffs) if diffs else None,
        "p10_abs_pct_diff": percentile(diffs, 0.10),
        "p90_abs_pct_diff": percentile(diffs, 0.90),
    }


def svg_histogram(path: Path, title: str, rows: list[dict]) -> None:
    """Small deterministic 0–100% absolute-difference histograms, all/filter."""
    width, height, left, baseline = 1220, 620, 85, 525
    views = [("inclusive", rows), ("filtered", [r for r in rows if not r["replay_exposed"] and not r["duplicate_exposed"]])]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
        '<style>text{font-family:system-ui;font-size:11px;fill:#182230}.t{font-size:18px;font-weight:700}.s{font-size:10px}.a{fill:#2563eb}.b{fill:#b45309}</style>',
        f'<text x="20" y="28" class="t">{title}</text>',
        '<text x="20" y="48" class="s">Each bar is a displayed-percent absolute difference for cross-session observations no more than five seconds apart under an exact shared reset candidate. Not a server-scope test.</text>',
    ]
    for view_index, (view, values) in enumerate(views):
        counts = Counter(int(r["pct_abs_diff"]) for r in values)
        maximum = max(counts.values(), default=1)
        y_offset = 70 + view_index * 235
        parts.append(f'<text x="20" y="{y_offset}" class="t" style="font-size:14px">{view}: {len(values):,} pairs</text>')
        for bucket in range(0, 101):
            x = left + bucket * 10.5
            count = counts.get(bucket, 0)
            h = 155 * count / maximum
            parts.append(f'<rect class="{"a" if view_index == 0 else "b"}" x="{x:.1f}" y="{y_offset + 180 - h:.1f}" width="8" height="{h:.1f}"/>')
        for tick in (0, 10, 25, 50, 75, 100):
            x = left + tick * 10.5
            parts.append(f'<text x="{x-5:.1f}" y="{y_offset + 198}">{tick}</text>')
        parts.append(f'<text x="20" y="{y_offset + 216}" class="s">0 = same displayed percentage; 100 = opposite ends of the displayed scale.</text>')
    parts.append('</svg>')
    path.write_text("".join(parts), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--run-id", default="forensic-pass7-cross-session-coherence-20260821")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    out = root / "outputs" / args.run_id
    out.mkdir(parents=True, exist_ok=True)

    replay = {
        "laptop": replay_sessions(root / SOURCES["laptop_replay_runs"]),
        "desktop": replay_sessions(root / SOURCES["desktop_replay_runs"]),
    }
    events: list[dict] = []
    for lane, source_name in (("laptop", "laptop_ledger"), ("desktop", "desktop_ledger")):
        for _, event in read_jsonl(root / SOURCES[source_name]):
            for role in ("primary", "secondary"):
                pct = event.get(role + "_pct")
                reset = event.get(role + "_reset")
                window = event.get(role + "_window")
                if pct is None or reset is None or window is None:
                    continue
                events.append({
                    "lane": lane,
                    "session_id": event["session_id"],
                    "ts": float(event["ts_epoch"]),
                    "limit_id": label(event.get("limit_id")),
                    "plan_type": label(event.get("plan_type")),
                    "role": role,
                    "window_minutes": int(window),
                    "reset_epoch": float(reset),
                    "pct": float(pct),
                    "last_tokens": float((event.get("last_usage") or {}).get("total_tokens") or 0),
                    "file": event["file"],
                    "line": event["line"],
                })

    # Same exact event signature used by Pass 4. It is a visible flag, not a
    # deletion condition; filtered sensitivity requires both known conditions.
    signatures = Counter(
        (r["file"], r["ts"], r["last_tokens"], r["pct"], r["reset_epoch"], r["role"])
        for r in events
    )
    for event in events:
        event["session_in_replay_run"] = event["session_id"] in replay[event["lane"]]
        event["duplicate_event"] = signatures[(event["file"], event["ts"], event["last_tokens"], event["pct"], event["reset_epoch"], event["role"])] > 1

    groups: dict[tuple, list[dict]] = defaultdict(list)
    for event in events:
        key = (event["lane"], event["limit_id"], event["plan_type"], event["role"], event["window_minutes"], event["reset_epoch"])
        groups[key].append(event)

    topology_rows: list[dict] = []
    # All tolerance-pair lists are held only as audit records for 5s. The
    # broader tolerances are aggregated so outputs remain inspectable rather
    # than emitting an unreadable multi-million-row duplicate audit stream.
    aggregate: dict[tuple, dict[int, list[dict]]] = defaultdict(lambda: {t: [] for t in TOLERANCES})
    audit_pairs: list[dict] = []
    multi_session_keys = 0

    for key, rows in sorted(groups.items()):
        rows.sort(key=lambda r: (r["ts"], r["file"], r["line"]))
        sessions = {r["session_id"] for r in rows}
        if len(sessions) < 2:
            continue
        multi_session_keys += 1
        lane, limit_id, plan_type, role, window, reset = key
        topology_rows.append({
            "lane": lane, "limit_id": limit_id, "plan_type": plan_type,
            "role": role, "window_minutes": window, "reset_epoch": reset,
            "observations": len(rows), "sessions": len(sessions),
            "first_observed": iso(rows[0]["ts"]), "last_observed": iso(rows[-1]["ts"]),
            "pct_min": min(r["pct"] for r in rows), "pct_max": max(r["pct"] for r in rows),
        })
        active: deque[dict] = deque()
        for current in rows:
            while active and current["ts"] - active[0]["ts"] > max(TOLERANCES):
                active.popleft()
            for prior in active:
                if prior["session_id"] == current["session_id"]:
                    continue
                dt = current["ts"] - prior["ts"]
                difference = abs(current["pct"] - prior["pct"])
                pair = {
                    "lane": lane, "limit_id": limit_id, "plan_type": plan_type,
                    "role": role, "window_minutes": window, "reset_epoch": reset,
                    "left_session_id": prior["session_id"], "right_session_id": current["session_id"],
                    "left_ts": iso(prior["ts"]), "right_ts": iso(current["ts"]),
                    "delta_seconds": round(dt, 3), "left_pct": prior["pct"], "right_pct": current["pct"],
                    "pct_abs_diff": difference,
                    "replay_exposed": prior["session_in_replay_run"] or current["session_in_replay_run"],
                    "duplicate_exposed": prior["duplicate_event"] or current["duplicate_event"],
                }
                stratum = (lane, limit_id, plan_type, role, window)
                for tolerance in TOLERANCES:
                    if dt <= tolerance:
                        aggregate[stratum][tolerance].append(pair)
                if dt <= AUDIT_TOLERANCE:
                    audit_pairs.append(pair)
            active.append(current)

    summary_rows: list[dict] = []
    for stratum in sorted(aggregate):
        for tolerance in TOLERANCES:
            pairs = aggregate[stratum][tolerance]
            filtered = [r for r in pairs if not r["replay_exposed"] and not r["duplicate_exposed"]]
            common = dict(zip(("lane", "limit_id", "plan_type", "role", "window_minutes"), stratum), tolerance_seconds=tolerance)
            for view, selected in (("inclusive", pairs), ("filtered", filtered)):
                summary_rows.append({
                    **common, "view": view, **coherence_stats(selected),
                    "replay_exposed_pairs": sum(r["replay_exposed"] for r in pairs),
                    "duplicate_exposed_pairs": sum(r["duplicate_exposed"] for r in pairs),
                })

    # Audit layer: all 5-second pairs sorted deterministically. JSONL preserves
    # every row that enters the principal point-pair calculation.
    audit_pairs.sort(key=lambda r: (r["lane"], r["limit_id"], r["plan_type"], r["role"], r["window_minutes"], r["reset_epoch"], r["left_ts"], r["right_ts"], r["left_session_id"], r["right_session_id"]))
    with (out / "coherence_pairs_5s.jsonl").open("w", encoding="utf-8") as stream:
        for row in audit_pairs:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    write_csv(out / "coherence_summary.csv", summary_rows)
    write_csv(out / "exact_reset_multisession_topology.csv", topology_rows)
    svg_histogram(out / "coherence_abs_difference_5s.svg", "Exact-reset cross-session displayed-percent coherence", audit_pairs)

    def fmt(value: float | None) -> str:
        return "—" if value is None else f"{value:.3f}"

    headline = [r for r in summary_rows if r["tolerance_seconds"] == 5]
    markdown = [
        "# Project Neuter — Pass 7 Cross-Session Exact-Reset Coherence",
        "",
        "## Question",
        "",
        "Pass 6 established that exact reset candidates can be observed in overlapping session fragments. This pass asks a narrower, measurable question: when different sessions report the same exact reset near one another in time, are the client-visible displayed percentages equal, close, or divergent? The measurement is descriptive client telemetry, not a claim that the sessions share a server-side counter.",
        "",
        "## Measurement contract",
        "",
        "- Every retained role observation from the two Pass 1 derived ledgers is keyed by lane + nominal metadata + role + window + **exact reset**.",
        "- A pair contains observations from different sessions under that key and within 1, 5, 30, or 60 seconds. The complete 5-second pair population is preserved in `coherence_pairs_5s.jsonl`.",
        "- `inclusive` includes all such pairs. `filtered` removes only pairs exposed by an existing replay-run session inventory or an exact duplicate event signature, matching Pass 4's named sensitivity conditions. It does not call the remainder clean.",
        "",
        "## Five-second cross-session coherence by observed stratum",
        "",
        "| lane | limit | plan | role/window | view | pairs | same % | within 1% | within 5% | median | p10–p90 | replay exposed | duplicate exposed |",
        "|---|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|",
    ]
    for row in headline:
        markdown.append(
            f"| {row['lane']} | {row['limit_id']} | {row['plan_type']} | {row['role']}/{row['window_minutes']}m | {row['view']} | {row['pairs']:,} | {row['same_pct_fraction'] or 0:.1%} | {row['within_1pct_fraction'] or 0:.1%} | {row['within_5pct_fraction'] or 0:.1%} | {fmt(row['median_abs_pct_diff'])} | {fmt(row['p10_abs_pct_diff'])}–{fmt(row['p90_abs_pct_diff'])} | {row['replay_exposed_pairs']:,} | {row['duplicate_exposed_pairs']:,} |"
        )
    markdown += [
        "",
        "## Reading the result",
        "",
        f"The audit contains **{len(audit_pairs):,}** five-second cross-session observation pairs across **{multi_session_keys:,}** exact-reset candidates with two or more sessions. Exact displayed-percent agreement is positive evidence that multiple sessions can expose the same visible snapshot. Divergence is positive evidence that sharing an exact reset value does not force client-visible percentage equality. Neither pattern, alone or together, identifies server accounting scope, request execution, or subscription capacity.",
        "",
        "The inclusive/filtered difference measures only the contribution of the two named contamination signals. It must be read beside Pass 6 fragment overlap and Pass 5 envelope bands; no automatic replay exclusion is adopted here.",
        "",
        "## Files",
        "",
        "- `coherence_summary.csv` — four time tolerances × inclusive/filtered distributions per observed stratum.",
        "- `coherence_pairs_5s.jsonl` — complete audit population for the principal five-second calculation.",
        "- `exact_reset_multisession_topology.csv` — every exact-reset candidate with multiple retained sessions.",
        "- `coherence_abs_difference_5s.svg` — inclusive and filtered percent-difference histograms.",
    ]
    (out / "cross_session_coherence_findings.md").write_text("\n".join(markdown) + "\n", encoding="utf-8")

    sources = {name: root / path for name, path in SOURCES.items()}
    manifest = {
        "sources": {name: {"sha256": sha256(path), "bytes": path.stat().st_size} for name, path in sources.items()},
        "counts": {
            "role_observations": len(events),
            "multi_session_exact_resets": multi_session_keys,
            "audit_pairs_5s": len(audit_pairs),
            "summary_rows": len(summary_rows),
        },
        "outputs": sorted(path.name for path in out.iterdir() if path.name != "manifest.json"),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
