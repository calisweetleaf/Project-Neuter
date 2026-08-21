"""Project Neuter structural cross-lane comparison.

Consumes only already-persisted derived artifacts.  It deliberately does not
read raw evidence, recompute burn slopes, exclude replay candidates, or make an
entitlement claim.  Its role is to preserve the comparison boundary between the
historical desktop regime and the laptop-new regime after both lanes have been
through their applicable analysis stages.
"""

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any, Dict


CASE_ID = "SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY"
TOOL = "compare_lane_structures"
VERSION = "1.0.0"


def load(path: Path) -> Any:
    with path.open() as fh:
        return json.load(fh)


def fingerprint(path: Path, root: Path) -> Dict[str, Any]:
    return {
        "relative_path": str(path.relative_to(root)),
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def main(root: Path, out_dir: Path, desktop_regime_run: str) -> Dict[str, Any]:
    paths = {
        "desktop_base": root / "outputs/desktop-20260821-124639/run_summary.json",
        "desktop_regime": root / "outputs" / desktop_regime_run / "desktop_regime_summary.json",
        "desktop_replay": root / "outputs/desktop-replay-runs-20260821/replay_run_summary.json",
        "laptop_base": root / "outputs/laptop-20260820-221938/run_summary.json",
        "laptop_new_trajectory": root / "outputs/laptop-trajectory-identity-20260821/trajectory_start_anchoring.json",
        "laptop_old_secondary": root / "outputs/laptop-old-secondary-overlap-20260821/trajectory_overlap_summary.json",
        "laptop_replay": root / "outputs/laptop-replay-runs-20260821/replay_run_summary.json",
    }
    for key, path in paths.items():
        if not path.is_file():
            raise SystemExit(f"missing required derived artifact [{key}]: {path}")

    desktop_base = load(paths["desktop_base"])
    desktop_regime = load(paths["desktop_regime"])
    desktop_replay = load(paths["desktop_replay"])
    laptop_base = load(paths["laptop_base"])
    laptop_new = load(paths["laptop_new_trajectory"])
    laptop_old = load(paths["laptop_old_secondary"])
    laptop_replay = load(paths["laptop_replay"])

    earliest = desktop_regime["earliest_regime"]
    laptop_new_target = laptop_new["target"]
    desktop_overlap = earliest["trajectory_overlap"]
    laptop_old_overlap = laptop_old["result"]

    report = {
        "case_id": CASE_ID,
        "tool": TOOL,
        "version": VERSION,
        "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "comparison_kind": "structural chronology and counter-identity comparison",
        "inputs": {key: fingerprint(path, root)
                   for key, path in paths.items()},
        "lane_coverage": {
            "desktop": {
                "base_run": desktop_base["run_id"],
                "token_count_events": desktop_base["accounting"]["token_count_events"],
                "rate_limit_observations": desktop_base["accounting"]["rate_limit_observations"],
                "earliest_observed_regime": {
                    "identity": earliest["identity"],
                    "first_observed_at": earliest["first_observed_at"],
                    "last_observed_at": earliest["last_observed_at"],
                    "observations": earliest["observations"],
                    "sessions": earliest["target_sessions"],
                },
            },
            "laptop": {
                "base_run": laptop_base["run_id"],
                "token_count_events": laptop_base["accounting"]["token_count_events"],
                "rate_limit_observations": laptop_base["accounting"]["rate_limit_observations"],
                "selected_new_trajectory_target": laptop_new_target["nominal"],
                "selected_new_exact_reset_epochs": laptop_new_target["trajectory_count"],
                "measurement_boundary": laptop_new["finding_status"],
            },
        },
        "counter_identity_comparison": {
            "desktop_historical_candidate": {
                "identity": earliest["identity"],
                "primary": desktop_overlap["primary"],
                "secondary": desktop_overlap["secondary"],
                "baseline_status": "NOT_CLEAN",
                "reason": (
                    "Multiple overlapping integer-normalized reset epochs occur "
                    "under the candidate regime, so the nominal tuple does not "
                    "identify one counter trajectory."
                ),
            },
            "laptop_new_target": {
                "identity": laptop_new_target["nominal"],
                "exact_reset_epochs": laptop_new_target["trajectory_count"],
                "anchoring_boundary": laptop_new["method"]["interpretation_boundary"],
            },
            "laptop_old_secondary_control": {
                "identity": laptop_old["target"],
                "exact_reset_epochs": laptop_old["input"]["exact_reset_epochs"],
                "overlap": laptop_old_overlap,
                "interpretation_boundary": laptop_old["method"]["interpretation_boundary"],
            },
        },
        "replay_context": {
            "desktop": desktop_replay["result"],
            "laptop": laptop_replay["result"],
            "boundary": (
                "Both lanes contain structural cross-session sequence candidates. "
                "They are retained context only; no candidate is automatically "
                "excluded as non-live accounting."
            ),
        },
        "comparison_outcome": {
            "structural_comparison": "COMPLETE",
            "numeric_entitlement_comparison": "NOT_PERFORMED",
            "desktop_old_vs_laptop_new_scope_equivalence": "NOT_ESTABLISHED",
            "why_numeric_comparison_is_not_performed": [
                "The earliest observed desktop historical candidate has severe reset-epoch overlap.",
                "Desktop historical records omit limit_id and plan_type, preventing nominal identity equivalence to the selected laptop target.",
                "Both lanes retain replay/restamp candidates without an evidence-backed exclusion policy.",
                "Existing laptop estimator and scope semantics are disputed; their aggregate slopes are not entitlement measurements.",
            ],
            "defensible_finding": (
                "The desktop corpus provides direct historical evidence of an older "
                "299/10079 dual-window configuration predating the laptop corpus, "
                "but it does not provide a clean pre-change numerical counter "
                "baseline under the retained evidence."
            ),
            "next_decision_surface": (
                "A numerical old-versus-new claim requires an operator-approved, "
                "trajectory-identity and replay-admissibility methodology; no such "
                "method is introduced by this report."
            ),
        },
    }
    out_dir.mkdir(parents=True, exist_ok=False)
    out = out_dir / "structural_comparison.json"
    with out.open("w") as fh:
        json.dump(report, fh, indent=2, sort_keys=True)
    manifest = {
        "schema_version": 1,
        "files": {
            out.name: {
                "bytes": out.stat().st_size,
                "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
            }
        },
    }
    with (out_dir / "manifest.json").open("w") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=True)
    return report


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Project Neuter structural lane comparison")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--desktop-regime-run", default="desktop-regime-characterization-v2-exact-tuples")
    return ap.parse_args()


if __name__ == "__main__":
    args = parse_args()
    report = main(args.root, args.root / "outputs" / args.run_id, args.desktop_regime_run)
    print(json.dumps({"run_id": args.run_id,
                      "structural_comparison": report["comparison_outcome"]["structural_comparison"],
                      "numeric_entitlement_comparison": report["comparison_outcome"]["numeric_entitlement_comparison"]},
                     indent=2))
