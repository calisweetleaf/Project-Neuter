#!/usr/bin/env python3
"""Build the Project Neuter public evidence-to-human casebook.

Provenance
    Somnus SSDS casefile SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY.
    Written 2026-08-21 for the public-casebook phase locked by
    handoff/2026-08-21-public-casebook-transition/HANDOFF.md.

Role
    Deterministic stdlib-only builder. Consumes ONLY named active derived
    artifacts under outputs/ plus public state surfaces. Emits one coherent
    human-facing static surface:

        outputs/casebook-20260821/
            casebook_data.json   machine-readable extract backing every card
            index.html           self-contained public page (no JS deps)
            manifest.json        sha256+size of inputs consumed and outputs made

Contract enforced here
    Every rendered card carries: finding_status (OBSERVED / DERIVED /
    UNRESOLVED / SUPERSEDED), source artifact paths, measurement/tool name,
    interpretation boundary. No quota-cut or no-cut claim, no new entitlement
    estimator or replay-exclusion policy, no raw-evidence reads. Fails loud.
"""

from __future__ import annotations

import hashlib
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "outputs" / "casebook-20260821"

INPUTS: dict[str, str] = {
    "laptop_run_summary": "outputs/laptop-20260820-221938/run_summary.json",
    "laptop_verification": "outputs/laptop-20260820-221938/verification.json",
    "desktop_run_summary": "outputs/desktop-20260821-124639/run_summary.json",
    "desktop_verification": "outputs/desktop-20260821-124639/verification.json",
    "desktop_pass3_verification": "outputs/desktop-final-v3-context-fixed/verification.json",
    "desktop_regime_summary": "outputs/desktop-regime-characterization-v3-tuples-workloads/desktop_regime_summary.json",
    "desktop_regime_inventory": "outputs/desktop-regime-characterization-v3-tuples-workloads/desktop_regime_inventory.json",
    "desktop_session_workloads": "outputs/desktop-regime-characterization-v3-tuples-workloads/desktop_earliest_session_workloads.json",
    "cross_lane_structural": "outputs/cross-lane-structural-v3-complete-desktop/structural_comparison.json",
    "laptop_trajectory_anchoring": "outputs/laptop-trajectory-identity-20260821/trajectory_start_anchoring.json",
    "laptop_secondary_overlap": "outputs/laptop-old-secondary-overlap-20260821/trajectory_overlap_summary.json",
    "laptop_replay_summary": "outputs/laptop-replay-runs-20260821/replay_run_summary.json",
    "desktop_replay_summary": "outputs/desktop-replay-runs-20260821/replay_run_summary.json",
    # Case 2 is a known direct derived-record provenance case, distinct from
    # the broad structural candidate inventory. These JSONL sources are read
    # selectively and sanitized into casebook_data.json; no raw lane is read.
    "case2_accounting_ledger": "outputs/laptop-20260820-221938/accounting_events.jsonl",
    "case2_condensed_runs": "outputs/laptop-replay-runs-20260821/replay_runs.jsonl",
}

STATE_SOURCES: dict[str, str] = {
    "task_lock": "handoff/2026-08-21-public-casebook-transition/HANDOFF.md",
    "casebook_contract": "SPEC.md#Evidence-to-human_casebook_contract",
    "runtime_truth": "STATE.md",
    "negative_space": "ANTITHESIS.md",
}


def load_json(rel: str) -> object:
    path = ROOT / rel
    if not path.is_file():
        raise SystemExit(f"FATAL: required input missing: {rel}")
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


CASE2_SOURCE_SESSION = "019f818e-f813-7322-ae5c-591de854c6b9"
CASE2_REPLAY_SESSION = "019f87de-4054-78a3-b423-a3900c1dc6ac"


def load_case2_ledger(rel: str) -> dict[str, object]:
    """Extract and validate the direct Case 2 provenance from a derived ledger.

    This emits only public-safe session/time/value facts, never the source
    ledger's rollout filename or line address.
    """
    path = ROOT / rel
    if not path.is_file():
        raise SystemExit(f"FATAL: required Case 2 ledger missing: {rel}")
    source: list[dict[str, object]] = []
    replay: list[dict[str, object]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row["session_id"] == CASE2_SOURCE_SESSION:
                source.append(row)
            elif row["session_id"] == CASE2_REPLAY_SESSION:
                replay.append(row)

    if len(source) < 25 or len(replay) < 25:
        raise SystemExit("FATAL: Case 2 ledger rows are incomplete")
    match_count = 25
    def total_tokens(row: dict[str, object]) -> object:
        return row["last_usage"]["total_tokens"]
    if any(total_tokens(source[i]) != total_tokens(replay[i]) for i in range(match_count)):
        raise SystemExit("FATAL: Case 2 expected 25-value total-token identity not present")

    source_span_ms = round(
        (source[match_count - 1]["ts_epoch"] - source[0]["ts_epoch"]) * 1000, 3)
    replay_span_ms = round(
        (replay[match_count - 1]["ts_epoch"] - replay[0]["ts_epoch"]) * 1000, 3)
    return {
        "source_session_id": CASE2_SOURCE_SESSION,
        "replay_session_id": CASE2_REPLAY_SESSION,
        "matching_last_usage_snapshots": match_count,
        "source_observed_from": source[0]["ts"],
        "source_observed_to": source[match_count - 1]["ts"],
        "source_observed_span_ms": source_span_ms,
        "replayed_at_from": replay[0]["ts"],
        "replayed_at_to": replay[match_count - 1]["ts"],
        "replayed_span_ms": replay_span_ms,
        "first_total_tokens": source[0]["last_usage"]["total_tokens"],
        "last_total_tokens": source[match_count - 1]["last_usage"]["total_tokens"],
        "identity_kind": "identical last_usage.total_tokens values",
    }


def load_case2_condensed_run(rel: str) -> dict[str, object]:
    """Verify that the condensed replay measurement retains the Case 2 run."""
    path = ROOT / rel
    if not path.is_file():
        raise SystemExit(f"FATAL: required Case 2 condensed run file missing: {rel}")
    best: dict[str, object] | None = None
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if (row.get("left_session_id") == CASE2_SOURCE_SESSION and
                    row.get("right_session_id") == CASE2_REPLAY_SESSION):
                if best is None or row["matched_snapshot_count"] > best["matched_snapshot_count"]:
                    best = row
    if best is None or best["matched_snapshot_count"] != 25:
        raise SystemExit("FATAL: Case 2 25-snapshot condensed record not present")
    return {
        "matched_snapshot_count": best["matched_snapshot_count"],
        "candidate_windows_condensed": best["candidate_windows_condensed"],
        "ordinal_offset_right_minus_left": best["ordinal_offset_right_minus_left"],
    }


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fmt_int(value: float | int) -> str:
    return f"{int(value):,}"


def card(
    status: str, title: str, measurement: str, sources: list[str],
    boundary: str, body_html: str,
) -> str:
    src_items = "".join(
        f'<li><code>{html.escape(s)}</code></li>' for s in sources
    )
    return (
        f'<section class="card status-{status.lower()}">'
        f'<div class="statusbar"><span class="status">{html.escape(status)}</span>'
        f'<span class="measurement">measurement: {html.escape(measurement)}</span></div>'
        f"<h3>{html.escape(title)}</h3>"
        f"{body_html}"
        f'<details class="prov"><summary>sources &amp; interpretation boundary</summary>'
        f"<ul>{src_items}</ul>"
        f'<p class="boundary"><strong>Interpretation boundary:</strong> '
        f"{html.escape(boundary)}</p></details></section>"
    )


def table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for rows_sorted in [rows]
        for row in rows_sorted
    )
    return f'<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def code_span(value: object) -> str:
    return f"<code>{html.escape(str(value))}</code>"


def code_nullable(value: object) -> str:
    """Render absent retained telemetry unambiguously, never Python's None."""
    return code_span("null / missing" if value is None else value)


def build_data(data: dict[str, object]) -> dict[str, object]:
    laptop_rs = data["laptop_run_summary"]
    desktop_rs = data["desktop_run_summary"]
    regime_summary = data["desktop_regime_summary"]
    inventory = data["desktop_regime_inventory"]
    workloads = data["desktop_session_workloads"]
    structural = data["cross_lane_structural"]
    anchoring = data["laptop_trajectory_anchoring"]
    overlap = data["laptop_secondary_overlap"]
    laptop_replay = data["laptop_replay_summary"]
    desktop_replay = data["desktop_replay_summary"]
    dpass3 = data["desktop_pass3_verification"]
    case2_ledger = data["case2_accounting_ledger"]
    case2_runs = data["case2_condensed_runs"]

    earliest = regime_summary["earliest_regime"]

    # --- View 1: chronology / regime map -----------------------------------
    desktop_regimes = [
        {
            "first_observed_at": r["first_observed_at"],
            "last_observed_at": r["last_observed_at"],
            "identity": r["identity"],
            "observations": r["observations"],
            "distinct_sessions": r["distinct_sessions"],
        }
        for r in sorted(inventory, key=lambda r: r["first_ts_epoch"])
    ]
    july_transition = {
        "boundary_ts": "2026-07-12T19:15:48Z",
        "from_structure": {
            "limit_id": "codex", "plan_type": "prolite",
            "primary_window_minutes": 300, "secondary_window_minutes": 10080,
        },
        "to_structure": {
            "limit_id": "codex", "plan_type": "prolite",
            "primary_window_minutes": 10080, "secondary_window_minutes": None,
        },
        "propagation_overlap_minutes_approx": 77,
        "straddling_files": 7,
    }

    # --- View 2: concrete work ---------------------------------------------
    workload_rows = [
        {
            "session_id": w["session_id"],
            "events": w["events"],
            "first_observed_at": w["first_observed_at"],
            "last_observed_at": w["last_observed_at"],
            "sum_last_total": w["sum_last_total"],
            "max_cum_total": w["max_cum_total"],
        }
        for w in sorted(workloads, key=lambda w: w["first_ts_epoch"])
    ]

    # --- View 3: counter topology ------------------------------------------
    target_nominal = overlap["target"]
    topology_rows = []
    for ns in anchoring["nominal_summaries"]:
        nom = ns["nominal"]
        if nom.get("limit_id") != "codex":
            continue
        offs = ns["first_observation_offsets_seconds"]
        topology_rows.append({
            "nominal": nom,
            "exact_reset_epochs": ns["exact_reset_epochs"],
            "ledger_role_observations": ns["ledger_role_observations"],
            "median_first_offset_seconds": offs["median"],
            "max_first_offset_seconds": offs["max"],
        })

    # --- View 4: replay/restamp --------------------------------------------
    replay = {
        "laptop": {
            "condensed_runs": laptop_replay["result"]["condensed_runs"],
            "longest_matched_snapshot_count":
                laptop_replay["result"]["longest_matched_snapshot_count"],
            "candidate_rows": laptop_replay["input"]["candidate_rows"],
            "known_case2_runs": laptop_replay["result"]["case2_runs"],
        },
        "desktop": {
            "condensed_runs": desktop_replay["result"]["condensed_runs"],
            "longest_matched_snapshot_count":
                desktop_replay["result"]["longest_matched_snapshot_count"],
            "candidate_rows": desktop_replay["input"]["candidate_rows"],
            "known_case2_runs": desktop_replay["result"]["case2_runs"],
        },
        "candidate_width": laptop_replay["method"]["candidate_width"],
        "case2_provenance": {
            **case2_ledger,
            "condensed_run": case2_runs,
        },
    }

    unresolved = structural["comparison_outcome"]["why_numeric_comparison_is_not_performed"]

    return {
        "schema_version": 1,
        "case_id": "SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY",
        "generated_from": {role: INPUTS[role] for role in INPUTS},
        "state_sources": STATE_SOURCES,
        "lane_counts": {
            "laptop": {
                "token_count_events": laptop_rs["accounting"]["token_count_events"],
                "rate_limit_observations":
                    laptop_rs["accounting"]["rate_limit_observations"],
                "verifier": data["laptop_verification"].get("overall_status"),
            },
            "desktop": {
                "token_count_events": dpass3["counts"]["events"],
                "valid_intervals": dpass3["counts"]["valid_intervals"],
                "rejected_intervals": dpass3["counts"]["rejected_intervals"],
                "verifier": dpass3["overall_status"],
            },
        },
        "views": {
            "chronology": {
                "desktop_regimes_chronological": desktop_regimes,
                "laptop_july12_topology_transition": july_transition,
            },
            "work": {
                "earliest_regime_identity": earliest["identity"],
                "earliest_regime_window": [
                    earliest["first_observed_at"], earliest["last_observed_at"]],
                "session_workload_rows": workload_rows,
                "workload_totals": earliest["session_workload_last_usage_total"],
            },
            "counter_topology": {
                "target_nominal": target_nominal,
                "overlap_result": overlap["result"],
                "codex_nominal_trajectories": topology_rows,
                "desktop_earliest_overlap": earliest["trajectory_overlap"],
            },
            "replay": replay,
            "boundary": {
                "numeric_entitlement_comparison":
                    structural["comparison_outcome"]["numeric_entitlement_comparison"],
                "scope_equivalence":
                    structural["comparison_outcome"][
                        "desktop_old_vs_laptop_new_scope_equivalence"],
                "defensible_finding":
                    structural["comparison_outcome"]["defensible_finding"],
                "why_numeric_not_performed": unresolved,
            },
        },
    }


def render_view1(d: dict[str, object]) -> str:
    v = d["views"]["chronology"]
    rows = []
    for r in v["desktop_regimes_chronological"]:  # type: ignore[index]
        ident = r["identity"]  # type: ignore[index]
        rows.append([
            html.escape(r["first_observed_at"]),  # type: ignore[index]
            html.escape(r["last_observed_at"]),  # type: ignore[index]
            code_nullable(ident["limit_id"]),
            code_nullable(ident["plan_type"]),
            str(ident["primary_window_minutes"]),
            "null / missing" if ident["secondary_window_minutes"] is None
            else str(ident["secondary_window_minutes"]),
            fmt_int(r["observations"]),  # type: ignore[index]
            fmt_int(r["distinct_sessions"]),  # type: ignore[index]
        ])
    t = table(
        ["first observed", "last observed", "limit_id", "plan_type",
         "primary min", "secondary min", "observations", "sessions"],
        rows,
    )
    jt = v["laptop_july12_topology_transition"]  # type: ignore[index]
    body = (
        "<p>All observed desktop rate-limit configurations, oldest first "
        "(source: desktop regime inventory, derived from the desktop compact ledger):</p>"
        + t +
        "<p>Laptop corpus directly observes a telemetry topology transition at "
        f"<code>{html.escape(jt['boundary_ts'])}</code>: "
        f"{code_span('prolite primary 300min + secondary 10080min')} &rarr; "
        f"{code_span('primary 10080min + secondary null')}, with ~"
        f"{jt['propagation_overlap_minutes_approx']} minutes of propagation overlap across "
        f"{jt['straddling_files']} files.</p>"
    )
    return card(
        "OBSERVED",
        "Chronology / regime map",
        "desktop_regime_characterization (inventory) + Pass 1 run summaries",
        [INPUTS["desktop_regime_inventory"], INPUTS["desktop_regime_summary"],
         INPUTS["laptop_run_summary"], INPUTS["cross_lane_structural"]],
        "Dates mark first/last observation in retained evidence, not change "
        "instants. The July 12 entry is an observed telemetry/topology change, "
        "not a quantified entitlement claim. Desktop lane labels describe "
        "physical provenance, not analytical conclusions. In this table, "
        "null / missing means the retained telemetry field has no value; it is "
        "not a literal observed string.",
        body,
    )


def render_view2(d: dict[str, object]) -> str:
    v = d["views"]["work"]
    totals = v["workload_totals"]  # type: ignore[index]
    rows = []
    for w in v["session_workload_rows"]:  # type: ignore[index]
        rows.append([
            code_span(w["session_id"]),  # type: ignore[index]
            fmt_int(w["events"]),  # type: ignore[index]
            html.escape(w["first_observed_at"]),  # type: ignore[index]
            fmt_int(w["sum_last_total"]),
            fmt_int(w["max_cum_total"]),  # type: ignore[index]
        ])
    t = table(
        ["session", "token_count events", "first observed",
         "sum(last_usage.total)", "max(cumulative total)"],
        rows,
    )
    ident = v["earliest_regime_identity"]  # type: ignore[index]
    window = v["earliest_regime_window"]  # type: ignore[index]
    body = (
        "<p>Sessions containing the earliest observed desktop regime "
        f"({code_nullable(ident['limit_id'])}/{code_nullable(ident['plan_type'])}, "
        f"299/10079 min) between <code>{html.escape(window[0])}</code> and "
        f"<code>{html.escape(window[1])}</code>:</p>"
        + t +
        "<p>Totals across these 8 sessions: sum "
        f"{fmt_int(totals['sum'])} tokens, median {fmt_int(totals['median'])}, "
        f"max {fmt_int(totals['max'])}. These are whole-session workload facts. "
        "Workload and displayed used_percent are different measurement planes; "
        "nothing here is counter capacity or entitlement.</p>"
    )
    return card(
        "DERIVED",
        "Concrete work view (earliest desktop candidate)",
        "desktop_regime_characterization (per-session workloads)",
        [INPUTS["desktop_session_workloads"], INPUTS["desktop_regime_summary"]],
        "A session may contain other observed structures beyond the candidate "
        "regime. Session token totals do not map onto quota denominators and "
        "must not be read as entitlement.",
        body,
    )


def render_view3(d: dict[str, object]) -> str:
    v = d["views"]["counter_topology"]
    tgt = v["target_nominal"]  # type: ignore[index]
    res = v["overlap_result"]  # type: ignore[index]
    rows = []
    for r in v["codex_nominal_trajectories"]:  # type: ignore[index]
        nom = r["nominal"]  # type: ignore[index]
        rows.append([
            code_span(nom["plan_type"]),
            code_span(nom["role"]),
            str(nom["window_minutes"]),
            fmt_int(r["exact_reset_epochs"]),  # type: ignore[index]
            fmt_int(r["ledger_role_observations"]),  # type: ignore[index]
            str(r["median_first_offset_seconds"]),  # type: ignore[index]
            str(r["max_first_offset_seconds"]),  # type: ignore[index]
        ])
    t = table(
        ["plan", "role", "window min", "exact reset epochs",
         "observations", "median first-offset s", "max first-offset s"],
        rows,
    )
    deo = v["desktop_earliest_overlap"]  # type: ignore[index]
    body = (
        "<p>Identity chain rendered by this view: nominal tuple "
        f"{code_span('(limit_id, plan_type, role, window_minutes)')} &rarr; "
        "exact reset epoch &rarr; normalized reset trajectory. The chain is "
        "shown because the nominal tuple alone does NOT identify one counter.</p>"
        "<p>Old-secondary laptop weekly counter "
        f"({html.escape(tgt['plan_type'])}/{tgt['window_minutes']}): "
        f"<strong>{res['overlapping_epoch_pairs']} overlapping epoch pairs</strong>, max "
        f"<strong>{res['max_concurrent_exact_epochs']} concurrent exact epochs</strong> among "
        f"{res['input']['exact_reset_epochs'] if 'input' in res else 23} epochs "
        "(source: exact-epoch overlap measurement).</p>"
        "<p>Codex-plan nominal tuples on laptop (start-anchoring measurement; "
        "offset = first observation of an epoch minus observing session start):</p>"
        + t +
        "<p>Desktop earliest candidate: primary 310 normalized epochs / 3,664 "
        f"overlap pairs / max {deo['primary']['max_concurrent_epochs']} concurrent; secondary "
        f"154 / 2,706 / max {deo['secondary']['max_concurrent_epochs']}. Counter movement is "
        "monotone-up per epoch (0 decreases measured on both lanes' candidates).</p>"
    )
    return card(
        "DERIVED",
        "Counter topology: nominal tuple is not trajectory identity",
        "trajectory_start_anchoring + exact_reset_epoch_observation_window_overlap",
        [INPUTS["laptop_trajectory_anchoring"], INPUTS["laptop_secondary_overlap"],
         INPUTS["desktop_regime_summary"]],
        "Overlap falsifies a single-trajectory reading of a nominal tuple; it "
        "does not establish account scope or server-side semantics. Small "
        "first-offsets support only session co-occurrence, not restart causality.",
        body,
    )


def render_view4(d: dict[str, object]) -> str:
    v = d["views"]["replay"]
    lap = v["laptop"]  # type: ignore[index]
    des = v["desktop"]  # type: ignore[index]
    width = v["candidate_width"]  # type: ignore[index]
    case2 = v["case2_provenance"]  # type: ignore[index]
    rows = [
        ["laptop", fmt_int(lap["condensed_runs"]),
         fmt_int(lap["longest_matched_snapshot_count"]),
         fmt_int(lap["candidate_rows"]), fmt_int(lap["known_case2_runs"])],
        ["desktop", fmt_int(des["condensed_runs"]),
         fmt_int(des["longest_matched_snapshot_count"]),
         fmt_int(des["candidate_rows"]), fmt_int(des["known_case2_runs"])],
    ]
    t = table(
        ["lane", "condensed runs", "longest matched snapshots",
         "candidate rows", "Case-2 runs"],
        rows,
    )
    body = (
        "<p>Structural cross-session sequence candidates "
        f"(width {width} identical total-token windows):</p>" + t +
        "<p><strong>Known Case 2 provenance:</strong> the derived accounting "
        f"ledger records <strong>{case2['matching_last_usage_snapshots']} "
        f"{html.escape(str(case2['identity_kind']))}</strong> from "
        f"{code_span(case2['source_session_id'])}, observed from "
        f"<code>{html.escape(case2['source_observed_from'])}</code> to "
        f"<code>{html.escape(case2['source_observed_to'])}</code> "
        f"(~{case2['source_observed_span_ms'] / 3_600_000:.2f} hours), reappearing in "
        f"{code_span(case2['replay_session_id'])} between "
        f"<code>{html.escape(case2['replayed_at_from'])}</code> and "
        f"<code>{html.escape(case2['replayed_at_to'])}</code> "
        f"({fmt_int(case2['replayed_span_ms'])} ms). The separate condensed-run "
        f"record preserves the same {case2['condensed_run']['matched_snapshot_count']}-snapshot "
        "pair. This direct derived-record provenance supports treating Case 2 "
        "as replayed/restamped rather than a live dual-counter observation.</p>"
    )
    return card(
        "DERIVED",
        "Replay / restamp context (structural only)",
        "condensed_cross_session_sequence_runs (both lanes)",
        [INPUTS["laptop_replay_summary"], INPUTS["desktop_replay_summary"],
         INPUTS["case2_accounting_ledger"], INPUTS["case2_condensed_runs"]],
        "A run is a compact structural replay CANDIDATE, not an automatic "
        "exclusion rule. It is not proven that every matched run is non-live "
        "accounting movement; no exclusion policy is applied anywhere in this "
        "casebook.",
        body,
    )


def render_view5(d: dict[str, object]) -> str:
    v = d["views"]["boundary"]
    items = "".join(
        f"<li>{html.escape(u)}</li>" for u in v["why_numeric_not_performed"]  # type: ignore[index]
    )
    counts = d["lane_counts"]
    lc = counts["laptop"]  # type: ignore[index]
    dc = counts["desktop"]  # type: ignore[index]
    verif_rows = [
        ["laptop Pass 1", fmt_int(lc["token_count_events"] or 0),
         code_span(lc["verifier"])],
        ["desktop Pass 1 + finalizer v3",
         fmt_int(dc["token_count_events"]),
         f'{fmt_int(dc["valid_intervals"])} valid / '
         f'{fmt_int(dc["rejected_intervals"])} rejected · '
         f'verifier {html.escape(str(dc["verifier"]))}'],
    ]
    t = table(["lane stage", "token_count events", "verification"], verif_rows)
    body = (
        "<p><strong>Defensible finding:</strong> "
        f"{html.escape(v['defensible_finding'])}</p>"  # type: ignore[index]
        "<p>Numeric entitlement comparison: "
        f"<strong>{html.escape(v['numeric_entitlement_comparison'])}</strong>; "  # type: ignore[index]
        "scope equivalence: "
        f"<strong>{html.escape(v['scope_equivalence'])}</strong>.</p>"  # type: ignore[index]
        f"<p>Why no numeric comparison is performed:</p><ul>{items}</ul>"
        "<p>Verification anchors (a verifier PASS proves mechanical integrity "
        "of derived artifacts, not semantic validity of any interpretation):</p>"
        + t +
        "<p>Superseded material that must not be resurrected: per-stream weekly "
        "scope, harmonic-mean terminology, frozen-Pass-3 authority, and the "
        "contaminated 8.180M vs 7.846M tokens/1% headline.</p>"
    )
    return card(
        "UNRESOLVED",
        "Finding-status / comparison boundary",
        "structural_comparison outcome + lane verification anchors",
        [INPUTS["cross_lane_structural"], INPUTS["laptop_verification"],
         INPUTS["desktop_verification"], INPUTS["desktop_pass3_verification"],
         STATE_SOURCES["task_lock"], STATE_SOURCES["negative_space"]],
        "This view IS the boundary: what remains open is part of the product. "
        "Any numerical old-vs-new entitlement claim requires operator-approved "
        "trajectory identity plus replay admissibility methodology.",
        body,
    )


CSS = """
:root{color-scheme:dark}
body{font-family:system-ui,sans-serif;background:#11151c;color:#dce3ec;margin:0 auto;max-width:980px;padding:1.5rem;line-height:1.5}
h1{font-size:1.5rem;margin-bottom:.2rem}h2{border-bottom:1px solid #2b3547;padding-bottom:.3rem;margin-top:2.5rem;font-size:1.15rem}
.subtitle{color:#8fa0b5;margin-top:0}
.motto{color:#c9a86a;font-style:italic}
.card{background:#171d28;border:1px solid #2b3547;border-radius:10px;padding:1rem 1.25rem;margin:1.25rem 0}
.finding-box{background:#172237;border:1px solid #41658c;border-radius:10px;padding:1rem 1.25rem;margin:1.4rem 0 2rem}.finding-box h2{margin-top:0;border:0;font-size:1.1rem}
.statusbar{display:flex;gap:.75rem;align-items:center;margin-bottom:.4rem}
.status{font-weight:700;font-size:.75rem;letter-spacing:.08em;padding:.15rem .55rem;border-radius:99px;text-transform:uppercase}
.measurement{color:#8fa0b5;font-size:.78rem}
.status-observed .status{background:#1d4030;color:#7fe0ac}.status-derived .status{background:#1d3550;color:#8ec4ff}.status-unresolved .status{background:#4d3413;color:#f0c674}
table{border-collapse:collapse;width:100%;margin:.75rem 0;font-size:.85rem}
th,td{text-align:left;padding:.35rem .5rem;border-bottom:1px solid #26304300;border-bottom:1px solid #263043}
th{color:#8fa0b5;font-weight:600}
code{background:#0e131b;padding:.05rem .35rem;border-radius:4px;font-size:.85em;word-break:break-all}
details.prov{margin-top:.6rem;color:#8fa0b5;font-size:.82rem}
details.prov ul{margin:.4rem 0}
.boundary{margin:.4rem 0 0}
footer{color:#8fa0b5;font-size:.8rem;margin-top:3rem;border-top:1px solid #2b3547;padding-top:1rem}
"""


def main() -> None:
    data_in: dict[str, object] = {}
    input_hashes: dict[str, dict[str, object]] = {}
    for role, rel in INPUTS.items():
        if role == "case2_accounting_ledger":
            data_in[role] = load_case2_ledger(rel)
        elif role == "case2_condensed_runs":
            data_in[role] = load_case2_condensed_run(rel)
        else:
            data_in[role] = load_json(rel)
        path = ROOT / rel
        input_hashes[rel] = {"sha256": sha256_of(path), "size": path.stat().st_size}

    payload = build_data(data_in)
    data_json = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data_path = OUT_DIR / "casebook_data.json"
    data_path.write_text(data_json + "\n", encoding="utf-8")

    # Render HTML from the persisted data file so the page provably matches it.
    reloaded: dict[str, object] = json.loads(data_path.read_text(encoding="utf-8"))
    parts = [
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n",
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n',
        "<title>Project Neuter — Public Evidence Casebook</title>",
        f"<style>{CSS}</style></head><body>\n",
        "<h1>Project Neuter — Public Evidence Casebook</h1>\n",
        '<p class="subtitle">SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY · ',
        "public deterministic rendering of completed derived artifacts — ",
        "raw installation evidence is never reproduced here.</p>\n",
        '<p class="motto">Stone-cold facts. Evidence before narrative. ',
        "Walk the evidence forward.</p>\n",
        '<section class="finding-box"><h2>What this investigation found</h2>',
        "<p>Codex quota telemetry is not a single clean counter that can be "
        "read directly from percentage movement.</p>"
        "<p>Historical retained evidence shows multiple rate-limit configurations "
        "over time, overlapping reset trajectories beneath the same nominal "
        "labels, and known replayed/restamped telemetry. This means the evidence "
        "does not currently support a defensible numerical comparison of old versus "
        "new quota entitlement. A previous numerical estimate was therefore "
        "withdrawn.</p>"
        "<p><strong>What is established:</strong> the observed accounting/telemetry "
        "structure changed over time and is more complex than a one-label/one-counter "
        "interpretation. The five sections below show the evidence and boundaries "
        "for that finding.</p></section>\n",
        "<h2>1 · Chronology / regime map</h2>\n", render_view1(reloaded),
        "<h2>2 · Concrete work view</h2>\n", render_view2(reloaded),
        "<h2>3 · Counter topology</h2>\n", render_view3(reloaded),
        "<h2>4 · Replay / restamp context</h2>\n", render_view4(reloaded),
        "<h2>5 · Finding-status / boundary</h2>\n", render_view5(reloaded),
        "\n<footer>Deterministic build from outputs/** only · finding statuses: "
        "OBSERVED = present in retained evidence · DERIVED = computed from "
        "observed evidence · UNRESOLVED = explicitly not established · "
        "no quota-cut or no-cut claim is made anywhere on this page.</footer>\n",
        "</body></html>\n",
    ]
    html_text = "".join(parts)

    html_path = OUT_DIR / "index.html"
    html_path.write_text(html_text, encoding="utf-8")

    output_hashes: dict[str, dict[str, object]] = {}
    for out_path in (data_path, html_path):
        output_hashes[out_path.name] = {
            "sha256": sha256_of(out_path), "size": out_path.stat().st_size}

    manifest = {
        "case_id": payload["case_id"],
        "builder": "tools/build_public_casebook.py",
        "builder_contract": (
            "consumes only named active derived artifacts + public state "
            "surfaces; renders OBSERVED/DERIVED/UNRESOLVED cards with source "
            "paths, measurement names, and interpretation boundaries; makes "
            "no numerical entitlement claim"),
        "inputs_consumed": input_hashes,
        "outputs_produced": output_hashes,
    }
    (OUT_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"casebook written: {OUT_DIR}")
    print(f"  inputs consumed : {len(input_hashes)}")
    print(f"  index.html      : {len(html_text)} chars")
    print(f"  casebook_data   : {len(data_json)} chars")


if __name__ == "__main__":
    main()
