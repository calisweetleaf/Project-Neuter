# File Tree: SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY

**Root Path:** `/home/daeron/.codex/skills/custom/somnus-intelligent-workspace/casefiles/SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY`

**Phase note (2026-08-21):** laptop raw extraction COMPLETE; laptop analysis
PARTIALLY VALID (freeze revoked); desktop NOT STARTED; publication prep ACTIVE.

```
├── AGENTS.md                  # navigation, phase, doctrine, reading order
├── STATUS.md                  # fast human-facing scientific state
├── STATE.md                   # exact runtime truth (private)
├── SPEC.md                    # normative identity / evidence model / invariants
├── ANTITHESIS.md              # negative space / failure grammar
├── MEMORY.md                  # chronological history (private)
├── CONTEXT.md                 # relational index into MEMORY (private)
├── NOTEPAD.md                 # active working cognition (private)
├── README.md                  # public-facing presentation
├── SIC.md                     # SSDS case authority
├── PUBLICATION_MANIFEST.md    # artifact publication classification
├── filetree.md                # this topology map
├── collection_gaps.md         # bootstrap OIR list (now mirrored in SIC.md §XIII)
├── .gitignore                 # privacy boundary (evidence/, outputs/, private state)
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
├── outputs/                   # derived artifacts — private
│   ├── laptop-20260820-221938/  # Pass 1 extraction (ACTIVE substrate; 11 artifacts)
│   │                            #   accounting_events.jsonl = ledger used by audits
│   ├── pass2-final/             # Pass 2 hardening (superseded conclusions)
│   └── laptop-final/            # Pass 3 canonical (extraction valid; analysis
│                                #   disputed: envelope bridging, contaminated
│                                #   scope stats, nearest-rank medians)
│
├── handoff/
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
| What may ever become public | `PUBLICATION_MANIFEST.md` |
| Ledger for audits | `outputs/laptop-20260820-221938/accounting_events.jsonl` |

## Public / private boundary (summary)

- **Private, never public:** `evidence/` (raw session data), `outputs/`
  (derived forensics), `archive/`, `STATE.md`, `MEMORY.md`, `CONTEXT.md`,
  `NOTEPAD.md`, `handoff/`, `.commandcode/`, local zips.
- **Public candidates:** `README.md`, `STATUS.md`, `AGENTS.md`, `SPEC.md`,
  `ANTITHESIS.md`, `SIC.md`, `filetree.md`, `PUBLICATION_MANIFEST.md`,
  `analysis/`, `sources/`, `collection_gaps.md`, `tools/*.py`.
- Full per-artifact classification: `PUBLICATION_MANIFEST.md`.
