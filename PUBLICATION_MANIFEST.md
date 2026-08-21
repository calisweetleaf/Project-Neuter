# PUBLICATION MANIFEST — Project Neuter

Classification of repository artifacts for publication. Updated 2026-08-21
under explicit operator direction: this investigation, its methods, derived
artifacts, state surfaces, and public casebook are intended to be public. The
only non-public boundary is the actual retained raw installation evidence in
the desktop and laptop artifact trees.

**Legend:**

- `PUBLIC` — safe to publish as-is.
- `PRIVATE` — never published; reserved here for the two raw installation
  evidence trees only.
- `REDACTED_PUBLIC` — publishable after a narrow raw-content scan if a future
  artifact accidentally includes copied raw rollout material.
- `NOT_YET_PUBLIC` — not currently sensitive, but premature: unstable,
  pre-review, or tied to unresolved analysis. Publish later, deliberately.

## Root documentation

| Artifact | Class | Reason |
|---|---|---|
| `README.md` | PUBLIC | Public-facing presentation; provisional status stated; no raw data. |
| `STATUS.md` | PUBLIC | Condensed scientific state; uncertainty explicit. |
| `AGENTS.md` | PUBLIC | Navigation/doctrine; contains no evidence content. |
| `SPEC.md` | PUBLIC | Normative identity and invariants. |
| `ANTITHESIS.md` | PUBLIC | Failure grammar; no evidence content. |
| `SIC.md` | REDACTED_PUBLIC | Contains SSDS framing and TIM entries; check for operator-identifying detail before publishing. |
| `filetree.md` | PUBLIC | Topology + public/private boundary. |
| `PUBLICATION_MANIFEST.md` | PUBLIC | This file. |
| `collection_gaps.md` | NOT_YET_PUBLIC | Bootstrap-era OIR list; now mirrored in SIC.md §XIII. Superseded in place; publish only after pruning or replacing. |
| `project-neuter.zip` | NOT_YET_PUBLIC | Unknown mixed snapshot; inspect only for copied raw installation material before any release. |

## Living-codebase state

| Artifact | Class | Reason |
|---|---|---|
| `STATE.md` | PUBLIC | Exact runtime truth and finding-status boundary. |
| `MEMORY.md` | PUBLIC | Chronological project memory; append-oriented detail needed for auditability. |
| `CONTEXT.md` | PUBLIC | Traversable date/keyword/relation index into project memory. |
| `NOTEPAD.md` | PUBLIC | Active external cognition and next-action state; public process record. |

## Analysis frames

| Artifact | Class | Reason |
|---|---|---|
| `analysis/actor_profile.md` | NOT_YET_PUBLIC | Bootstrap-era; needs review for framing quality. |
| `analysis/contradiction_log.md` | PUBLIC | Rival-hypothesis ledger; already evidence-disciplined. |
| `analysis/incentive_matrix.md` | NOT_YET_PUBLIC | Speculative frames; publish only after alignment with current findings. |
| `analysis/scenarios.md` | NOT_YET_PUBLIC | Bootstrap scenarios; superseded by updated SIC.md §XII. |
| `analysis/tim.md` | NOT_YET_PUBLIC | Bootstrap TIM; superseded by SIC.md §III. |
| `analysis/topology.md` | NOT_YET_PUBLIC | Seed topology; stale (SRC statuses outdated). |
| `sources/source_matrix.md` | NOT_YET_PUBLIC | Bootstrap grading; superseded by SIC.md §X. |

## Tooling

| Artifact | Class | Reason |
|---|---|---|
| `tools/codex_forensics.py` | PUBLIC | Active runner; stdlib-only; contains no paths or secrets (verified). |
| `tools/pass3_finalize_laptop.py` | PUBLIC | Public code; its disputed estimator/static prose is explicitly documented. |
| `tools/pass2_harden_accounting.py` | PUBLIC | Public code; superseded conclusions remain labeled in state. |
| `tools/characterize_desktop_regimes.py` | PUBLIC | Derived-artifact-only historical regime/tuple/workload characterization. |
| `tools/compare_lane_structures.py` | PUBLIC | Derived-artifact-only structural lane comparison. |
| `tools/build_public_casebook.py` | PUBLIC | Deterministic stdlib-only renderer from named derived inputs; no raw reads. |
| `tools/pass4_forensic_findings.py` | PUBLIC | Active stdlib-only consolidated forensic findings pass; derived-ledger inputs only; inclusive/filtered sensitivity is explicit. |
| `tools/pass5_trajectory_envelopes.py` | PUBLIC | Derived-output-only exact-reset envelope and cluster-band extension; never assumes scope equivalence. |
| `tools/pass6_full_span_fragment_topology.py` | PUBLIC | Derived-output-only full-span same-reset fragment topology measurement; separates local spans from aggregate scope without reading raw evidence. |
| `tools/pass7_cross_session_coherence.py` | PUBLIC | Derived-ledger exact-reset cross-session displayed-percent coherence measurement with explicit inclusive/filtered sensitivity; no raw reads. |
| `tools/pass8_contamination_sensitivity.py` | PUBLIC | Derived Pass 4 four-view replay/duplicate sensitivity ladder and deterministic cluster bands; no raw reads. |
| `tools/pass9_topology_sensitivity.py`| `tools/pass10_reset_restamping.py` | PUBLIC | Derived-ledger reset-field dynamics audit; no raw reads. |
 | PUBLIC | Derived observed-isolation/overlap topology sensitivity; no raw reads. |
| `tools/codex_forensics_agents.py` | PUBLIC | Superseded skeleton retained as transparent history. |

## Evidence and outputs (hard boundary)

| Artifact | Class | Reason |
|---|---|---|
| `evidence/artifacts/laptop/**` | PRIVATE | Actual retained laptop installation/session telemetry. Never publish or copy raw content. |
| `evidence/artifacts/desktop/**` | PRIVATE | Actual retained desktop installation/session telemetry. Never publish or copy raw content. |
| `evidence/hashes.sha256` | PUBLIC | Evidence-integrity support surface; it contains no raw rollout bodies. |
| `outputs/**` | PUBLIC | Derived forensic results deliberately placed in the public investigation boundary by the operator. Use provenance links; do not replace them with copied raw rollouts. |
| `outputs/casebook-20260821/**` | PUBLIC | Frozen self-contained casebook v1.1, its machine-readable card data, and SHA-256 manifest; Case 2 is sanitized from existing derived records only. |
| `outputs/forensic-pass4-20260821/**` | PUBLIC | Active forensic findings package: Markdown conclusions, CSV/JSONL audit layer, timeline and sensitivity plots; no raw rollout bodies. |
| `outputs/forensic-pass5-trajectory-envelopes-20260821/**` | PUBLIC | Active trajectory-envelope findings, clustered 90% ratio bands, and plot; derived outputs only. |
| `outputs/forensic-pass6-full-span-fragment-topology-20260821/**` | PUBLIC | Derived trace of all same-exact-reset fragments around observed full spans, CSV topology counts, Markdown result, SVG, and source manifest; no raw rollout bodies. |
| `outputs/forensic-pass7-cross-session-coherence-20260821/**` | PUBLIC | Derived cross-session pair audit, coherence distributions, topology CSV, Markdown finding, SVG, and manifest; no raw rollout bodies. |
| `outputs/forensic-pass8-contamination-sensitivity-20260821/**` | PUBLIC | Derived interval contamination classifications, four-view workload/% ladders, comparison bands, Markdown finding, SVG, and manifest; no raw rollout bodies. |
| `outputs/forensic-pass9-topology-sensitivity-20260821/**`| `outputs/forensic-pass10-reset-restamping-20260821/**` | PUBLIC | Derived reset transition audit, summary, Markdown, and manifest; no raw bodies. |
 | PUBLIC | Derived interval topology classifications, sensitivity tables, SVG, Markdown, and manifest; no raw bodies. |
| `archive/` | NOT_YET_PUBLIC | Historical intake/provenance material; inspect only for copied raw installation material before a release. |
| `handoff/` | PUBLIC | Historical method and recovery record; freeze authority is revoked where stated. |
| `.commandcode/` | PUBLIC | Local orchestration history under operator's public-boundary instruction. |
| `data/code_analysis/` | PUBLIC | Empty reserved directory. |

## Privacy review findings (2026-08-21)

- **Tools:** no absolute `/home/...` paths, no secrets, no API-key patterns
  (grep-verified).
- **Derived findings:** usage values, session-derived aggregates, and concrete
  accounting details are intentionally public under operator direction.
- **Raw guardrail:** never publish the contents of
  `evidence/artifacts/laptop/**` or `evidence/artifacts/desktop/**`, and never
  copy raw rollout bodies into a casebook, screenshot annotation, or derived
  report.
- **Local ignore state:** `.gitignore` currently excludes the two raw trees,
  archives, and a small set of normalized session inventories. This is local
  release plumbing, not a statement that all derived outputs or state surfaces
  are private; do not alter it without an explicit release action.
- **Residual risk:** the only publication failure of concern is accidental raw
  installation-evidence inclusion. Every release check should test that exact
  path boundary, not relabel the investigation's derived work as private.

## Publication gate (when the time comes)

1. Confirm the release contains no files under `evidence/artifacts/laptop/` or
   `evidence/artifacts/desktop/` and no copied raw rollout bodies.
2. Publish the casebook, derived outputs, documentation, tools, state history,
   and provenance material as the operator chooses.
3. Preserve finding status: OBSERVED, DERIVED, HYPOTHESIS, SUPERSEDED, and
   UNRESOLVED must remain visible in public rendering.

| `tools/pass11_interval_reset_dynamics.py` | PUBLIC | Derived Pass 4/Pass 10 reset-dynamics sensitivity; no raw reads. |
| `outputs/forensic-pass11-interval-reset-dynamics-20260821/**` | PUBLIC | Derived interval dynamics classifications, numeric sensitivity, Markdown, manifest; no raw bodies. |

| `tools/pass12_session_continuity.py` | PUBLIC | Derived raw-reset-independent session continuity sensitivity; no raw writes. |
| `outputs/forensic-pass12-session-continuity-20260821/**` | PUBLIC | Derived continuity intervals, explicit breaks, sensitivity reports, manifest; no raw bodies. |

| `tools/pass13_consolidate_findings.py` | PUBLIC | Derived signed findings consolidation; no raw reads. |
| `outputs/forensic-pass13-consolidated-findings-20260821/**` | PUBLIC | Derived Markdown/CSV/SVG signed matrix and manifest; no raw bodies. |

Continuity audit 2026-08-21: Pass 4–13 output packages and mandated state surfaces verified structurally; this is operational provenance, not a new evidentiary claim.

Operator evidence-order correction: screenshots/public statements are deferred and must not be ingested into current local accounting analysis; script-derived telemetry analysis remains first.

| `tools/pass14_field_coverage.py` | PUBLIC | Derived-ledger field/tool coverage inventory; no raw writes. |
| `outputs/forensic-pass14-field-coverage-20260821/**` | PUBLIC | Derived field inventory/cross-reference and manifest; no raw bodies. |

| `HANDOFF.md` | PUBLIC | Current laptop-move resume packet and VS Code push checkpoint; contains no raw rollout bodies. |

Git diagnostic: local main is one commit ahead of live origin with later public work uncommitted. Push procedure must use normal commit/push after raw-boundary review; never force/rebase/reset.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.

GitHub transport exception completed: `coherence_pairs_5s.jsonl` (243.32 MB) remains locally retained and omitted from GitHub only; `PUBLISHING_EXCEPTION.md` documents regeneration/provenance. Public checkpoint pushed and synchronized with origin.
