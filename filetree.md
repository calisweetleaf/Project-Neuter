# File Tree: SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY

**Root Path:** `/home/daeron/.codex/skills/custom/somnus-intelligent-workspace/casefiles/SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY`

**Phase note (2026-08-21):** laptop raw extraction COMPLETE; laptop analysis
PARTIALLY VALID (freeze revoked); desktop inherited pipeline + direct regime
characterization + structural cross-lane comparison complete; public
forensic accounting Pass 4 ACTIVE; casebook v1.1 FROZEN.

## Traversal arrows — use these before browsing

This map is not a decorative tree. It is the repository's pathfinder.

```text
AGENTS.md
  └─ entry/state machine → STATUS.md → STATE.md → NOTEPAD.md
                                                └─ current live action

filetree.md
  └─ exact owner/path → source, tool, output, or state surface

CONTEXT.md
  └─ keyword/date/relation → exact dated section in MEMORY.md

STATE.md / STATUS.md
  └─ named active artifact → outputs/<run-id>/ → manifest + source tool
```

**Traversal rule:** read the minimum surface that can change the next decision.
Do not bulk-read `MEMORY.md`, handoff packets, raw evidence, or all
outputs. Follow the arrows to the exact owner. During non-trivial work, keep
`NOTEPAD.md` current; when the work becomes durable, distill it into `STATE.md`,
`MEMORY.md`, and `CONTEXT.md` according to their separate roles.

```
├── AGENTS.md                  # navigation, phase, doctrine, reading order
├── STATUS.md                  # fast human-facing scientific state
├── STATE.md                   # exact runtime truth (public)
├── SPEC.md                    # normative identity / evidence model / invariants
├── ANTITHESIS.md              # negative space / failure grammar
├── MEMORY.md                  # chronological history (public, append-oriented)
├── CONTEXT.md                 # relational index into MEMORY (public)
├── NOTEPAD.md                 # active working cognition (public)
├── README.md                  # public-facing presentation
├── SIC.md                     # SSDS case authority
├── PUBLICATION_MANIFEST.md    # artifact publication classification
├── filetree.md                # this topology map
├── collection_gaps.md         # bootstrap OIR list (now mirrored in SIC.md §XIII)
├── .gitignore                 # privacy boundary (raw evidence/artifacts lanes)
│
├── analysis/                  # investigative frames (bootstrap-era)
│   ├── actor_profile.md
│   ├── contradiction_log.md   # C-001, C-002 — live rival hypotheses
│   ├── incentive_matrix.md
│   ├── scenarios.md           # Alpha/Beta/Gamma
│   ├── tim.md                 # temporal intelligence matrix (bootstrap entries)
│   └── topology.md            # seed information topology
│
├── sources/
│   └── source_matrix.md       # SRC-001/SRC-002 admiralty grading (bootstrap-era)
│
├── tools/
│   ├── codex_forensics.py          # ACTIVE streaming 4-agent runner (lane-generic)
│   ├── pass3_finalize_laptop.py    # canonical finalizer (analysis disputed;
│   │                               #   laptop-hardcoded constants)
│   ├── pass2_harden_accounting.py  # diagnostic only; conclusions superseded
│   ├── measure_trajectory_starts.py # active exact-epoch start measurement
│   ├── measure_trajectory_overlap.py # active exact-epoch overlap measurement
│   ├── measure_replay_sequences.py  # active structural replay candidates
│   ├── condense_replay_sequences.py # condenses overlapping replay windows
│   ├── characterize_desktop_regimes.py # desktop chronology/tuple/workload stage
│   ├── compare_lane_structures.py # read-derived structural lane comparison
│   ├── build_public_casebook.py # ACTIVE deterministic public casebook builder
│   ├── pass4_forensic_findings.py # ACTIVE consolidated forensic findings pass
│   ├── pass5_trajectory_envelopes.py # ACTIVE exact-reset envelopes + clustered sensitivity bands
│   ├── pass6_full_span_fragment_topology.py # ACTIVE same-reset full-span fragment topology measurement
│   ├── pass7_cross_session_coherence.py # ACTIVE exact-reset cross-session percentage coherence measurement
│   ├── pass8_contamination_sensitivity.py # ACTIVE four-view replay/duplicate sensitivity ladder
│   ├── pass9_topology_sensitivity.py│   ├── pass10_reset_restamping.py # ACTIVE reset-field fixed/restamped dynamics audit
 # ACTIVE observed isolated/overlapped sensitivity
│   ├── codex_forensics_agents.py   # superseded skeleton (reference only)
│   └── __pycache__/
│
├── evidence/                  # raw evidence — IMMUTABLE, NEVER PUBLIC
│   ├── artifacts/
│   │   ├── laptop/            # 1.2 GB · 453 rollout JSONL · 2026-05→08
│   │   │   ├── history.jsonl          # 1,141 rows
│   │   │   ├── session_index.jsonl    # 81 rows
│   │   │   └── sessions/YYYY/MM/DD/rollout-*.jsonl
│   │   └── desktop/           # 1.7 GB · 311 rollout JSONL · 2025-09→2026-08
│   │       ├── history.jsonl          # 4,610 rows
│   │       ├── session_index.jsonl    # 14 rows
│   │       └── 2025/ + 2026/          # non-nested year/month/day layout
│   ├── screenshots/           # empty (reserved)
│   ├── transcripts/           # empty (reserved)
│   └── hashes.sha256          # bootstrap-empty (known gap; per-run hashes live
│                              #   in outputs/<run-id>/ instead)
│
├── outputs/                   # derived artifacts — public under operator direction
│   ├── laptop-20260820-221938/  # Pass 1 extraction (ACTIVE substrate; 11 artifacts)
│   │                            #   accounting_events.jsonl = ledger used by audits
│   ├── pass2-final/             # Pass 2 hardening (superseded conclusions)
│   ├── laptop-final/            # Pass 3 canonical (extraction valid; analysis
│                                #   disputed: envelope bridging, contaminated
│                                #   scope stats, nearest-rank medians)
│   ├── laptop-trajectory-identity-20260821/ # active start-anchoring report
│   ├── laptop-old-secondary-overlap-20260821/ # active overlap report
│   ├── laptop-replay-sequences-20260821/ # preliminary replay signature probe
│   ├── laptop-replay-total-8-v2-20260821/ # active replay candidates
│   ├── laptop-replay-runs-20260821/ # condensed replay-run inventory
│   ├── desktop-20260821-124639/ # desktop base compact ledger, verifier PASS
│   ├── desktop-final/ # retained null-metadata verifier failure
│   ├── desktop-final-v2/ # retained prior finalizer PASS (partial context load)
│   ├── desktop-final-v3-context-fixed/ # finalizer PASS; all context files loaded
│   ├── desktop-pass2-20260821/ # retained Pass 2 first output (silent reject rows)
│   ├── desktop-pass2-v2-rejections-explicit/ # Pass 2, all rejects persisted
│   ├── desktop-regime-characterization-20260821/ # retained first direct report
│   ├── desktop-regime-characterization-v2-exact-tuples/ # retained tuple report
│   ├── desktop-regime-characterization-v3-tuples-workloads/ # active direct report
│   ├── cross-lane-structural-20260821/ # retained first structural report
│   ├── cross-lane-structural-v2-exact-tuples/ # retained tuple-linked comparison
│   ├── cross-lane-structural-v3-complete-desktop/ # active no-numeric-claim comparison
│   ├── forensic-pass4-20260821/ # ACTIVE Markdown findings, CSV/JSONL audit, timeline and sensitivity plots
│   ├── forensic-pass5-trajectory-envelopes-20260821/ # ACTIVE trajectory findings, bootstrap bands, ratio plot
│   ├── forensic-pass6-full-span-fragment-topology-20260821/ # ACTIVE full-span same-reset traces, topology table, SVG
│   ├── forensic-pass7-cross-session-coherence-20260821/ # ACTIVE 5s pair audit, coherence tables, topology, SVG
│   ├── forensic-pass8-contamination-sensitivity-20260821/ # ACTIVE four-view interval/comparison sensitivity bands
│   ├── forensic-pass9-topology-sensitivity-20260821/│   ├── forensic-pass10-reset-restamping-20260821/ # ACTIVE reset dynamics audit/summary
 # ACTIVE topology sensitivity tables/plot
│   └── casebook-20260821/ # ACTIVE public evidence-to-human casebook (v1.1)
│                          #   index.html + casebook_data.json + manifest.json
│
├── handoff/
│   ├── 2026-08-21-public-casebook-transition/ # active thick cross-model packet
│   │   ├── HANDOFF.md                          # task lock + full product/evidence map
│   │   └── CHECKPOINT.json                     # machine-readable active anchors
│   └── 2026-08-20-laptop-freeze/  # freeze packet (historical context now)
│       ├── HANDOFF.md
│       ├── ARTIFACT_MANIFEST.md
│       ├── METHODOLOGY_FREEZE.md   # revoked as analytical authority
│       ├── RESUME.md
│       └── CHECKPOINT.json
│
├── archive/                   # local-only intake material
│   ├── openai-siccoi.zip
│   └── token_forensics_agents.py  # Moonshine-era reference
│
├── data/
│   └── code_analysis/         # empty (reserved)
│
├── .commandcode/              # local agent state (taste) — not publication material
│
└── project-neuter.zip         # local snapshot archive
```

## Navigation shortcuts

| Want | Go to |
|---|---|
| "Where are we right now?" | `STATUS.md` |
| Exact truth, disputed items, next action | `STATE.md` |
| How to operate in this repo | `AGENTS.md` |
| What must never happen | `ANTITHESIS.md` |
| What happened and why | `MEMORY.md` → `CONTEXT.md` |
| What is technically normative | `SPEC.md` |
| Active thinking / next measurements | `NOTEPAD.md` |
| Case authority / ROE | `SIC.md` |
| Public posture | `README.md` |
| Publication boundary / public artifact policy | `PUBLICATION_MANIFEST.md` |
| Ledger for audits | `outputs/laptop-20260820-221938/accounting_events.jsonl` |

## Public / private boundary (summary)

- **Private, never public:** only the retained raw installation evidence at
  `evidence/artifacts/laptop/**` and `evidence/artifacts/desktop/**`.
- **Public under operator direction:** derived `outputs/`, docs/state surfaces,
  tools, handoff/provenance packets, analysis, sources, and the public
  casebook to be built from derived artifacts. These can contain concrete usage
  values because the operator has explicitly placed that material in the public
  investigation boundary; they must not embed or copy raw rollout content.
- Full per-artifact classification: `PUBLICATION_MANIFEST.md`.

Pass 11: `tools/pass11_interval_reset_dynamics.py` → `outputs/forensic-pass11-interval-reset-dynamics-20260821/` — matched reset-dynamics sensitivity.

Pass 12: `tools/pass12_session_continuity.py` → `outputs/forensic-pass12-session-continuity-20260821/` — raw-reset-independent continuity sensitivity.

Pass 13: `tools/pass13_consolidate_findings.py` → `outputs/forensic-pass13-consolidated-findings-20260821/` — signed local-telemetry finding matrix and resolution requirements.

Continuity audit: Pass 4–13 outputs + active pass tools + ten state surfaces verified after Pass 13.

Evidence order: script-only retained-telemetry analysis first; screenshots/public statements last.

Pass 14: `tools/pass14_field_coverage.py` → `outputs/forensic-pass14-field-coverage-20260821/` — derived-ledger field/tool coverage gate for internal visuals.

├── HANDOFF.md # CURRENT laptop-move packet: resume route, findings, raw boundary, VS Code push checkpoint

Git diagnostic: live origin 0 ahead; local `91c743e` 1 ahead plus uncommitted current work. Normal VS Code commit/push only; no force/rebase/reset.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.

Git checkpoint: public snapshot pushed and synchronized with origin; Pass 7 243.32 MB audit retained locally/ignored as documented GitHub transport exception.
