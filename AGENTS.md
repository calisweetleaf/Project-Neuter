# Project Neuter — Runtime Navigation + Transition Grammar

> This file provides operating instructions for coding agents (AI or human)
> working in this repository. It must be loaded at the start of every session.
>
> `AGENTS.md` is the repository's runtime navigation layer: part operating
> policy, part environment contract, part state-transition grammar. It is NOT a
> report. Deep material lives in the surfaces listed below.

## Project identity

**Repository:** `SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY` (casefile root, relative paths below)
**Purpose:** Measure whether OpenAI Codex usage-limit, quota-accounting, reset,
and telemetry behavior materially changed over time, using retained local
evidence from two independent installations.
**Authority root:** `SIC.md` · **Normative identity:** `SPEC.md` ·
**Runtime truth:** `STATE.md` · **Negative space:** `ANTITHESIS.md` ·
**Topology:** `filetree.md`

## Current phase (2026-08-21)

- **LAPTOP RAW EXTRACTION = COMPLETE** (integrity-verified; hash manifest matches).
- **LAPTOP ANALYSIS = PARTIALLY VALID / SCIENTIFIC FREEZE REVOKED.**
  The Pass 3 methodology freeze is no longer authoritative. An external audit
  was independently reproduced on 2026-08-21; the frozen estimator's analytical
  assumptions are known-insufficient (see STATE.md → Unresolved).
- **DESKTOP = INHERITED PIPELINE + DIRECT REGIME + STRUCTURAL CROSS-LANE
  COMPARISON COMPLETE.** The complete desktop output chain is recorded in
  `STATE.md`; it does not establish a clean numerical baseline or entitlement
  change.
- **PUBLIC CASEBOOK V1.1 = FROZEN.** Do not spend another cycle on public
  HTML, manifests, or presentation.
- **FORENSIC ANALYSIS = REACTIVATED BY OPERATOR (2026-08-21).** Build a
  consolidated cross-regime accounting pass from both immutable Pass 1 ledgers.
  Deliver a forensic findings package: quantified inclusive and evidence-backed
  filtered comparisons, confidence/sensitivity bands, plots, tables, timelines,
  and written conclusions—not a methodology document.
- **Git:** NOT initialized. Never init/commit/push. The operator handles it.

## Entry state machine — read in this order

### Warm entry: required minimum

1. `AGENTS.md` — this transition grammar and authority map.
2. `STATUS.md` — the compact human answer: phase, findings, unresolveds.
3. `STATE.md` — exact runtime truth and the active artifact names.
4. `NOTEPAD.md` — the live scratch surface: current hypothesis, last action,
   and imperative next action. **Read this before any investigation work.**
5. `filetree.md` — topology and traversal arrows. Use it before finding files
   or choosing a tool; do not perform blind tree archaeology.

### Conditional deep entry: load only when the live question requires it

- Need the relationship, date, keyword, or decision trail? Read `CONTEXT.md`
  first, then the named dated section(s) in `MEMORY.md`.
- Need evidence/model/invariant authority? Read `SPEC.md` and, when a failure
  pattern is in play, `ANTITHESIS.md`.
- Need historical freeze rationale or a recovery checkpoint? Read the named
  handoff artifact under `handoff/`; it is historical context, not current
  authority.
- Need a full cross-model transition into the public casebook task? Start with
  `handoff/2026-08-21-public-casebook-transition/HANDOFF.md`, then follow its
  one-minute entry route. Its adjacent `CHECKPOINT.json` gives machine-readable
  active outputs, PASS anchors, raw-boundary paths, and active-tool hashes.
- Need a concrete file or output? Follow the path and role given by
  `filetree.md`; then inspect that exact artifact.

Do not bulk-read MEMORY, the handoff, outputs, or raw evidence merely to
recreate orientation. The route must answer the next actual question.

## Persistent surface roles (canonical by kind)

| Surface | Owns | Gitignore |
|---|---|---|
| `AGENTS.md` | state-machine entry, navigation, phase, doctrine, what-not-to-redo | tracked |
| `STATUS.md` | condensed human-facing scientific state | tracked |
| `STATE.md` | exact runtime truth | public |
| `SPEC.md` | normative identity, evidence model, invariants | tracked |
| `ANTITHESIS.md` | negative space, failure grammar | tracked |
| `MEMORY.md` | append-oriented raw chronological memory: dates, detailed discoveries, failed paths, decisions, and execution history | public |
| `CONTEXT.md` | traversable relational index: dates, keywords, links, dependency arrows, and which MEMORY section answers which question | public |
| `NOTEPAD.md` | active external cognition: current hypothesis, exact last result, risks, and imperative next action; update during non-trivial work, then distill durable findings | public |
| `filetree.md` | topology and dependency map: consult before discovery; it names the owner, artifact class, and route through the organism | tracked |
| `SIC.md` | case authority (SSDS casefile) | tracked |
| `README.md` | public-facing presentation | tracked |
| `PUBLICATION_MANIFEST.md` | artifact publication classification | tracked |
| `handoff/` | freeze/resume packets | **ignored** |
| `evidence/artifacts/laptop/` + `evidence/artifacts/desktop/` | raw installation evidence — immutable and never public | **ignored** |
| `outputs/` | derived forensic artifacts and publication inputs; public under operator direction (some local paths remain ignored until a release action) | generated/public |

### How the cognitive surfaces work together

`AGENTS.md` tells an operator **how to enter and transition**. `filetree.md`
tells them **where an owner or artifact lives**. `STATUS.md` and `STATE.md`
tell them **what is true now**. `NOTEPAD.md` tells them **what thought/action
is currently live**. `CONTEXT.md` tells them **which dated memory or artifact
is relevant**. `MEMORY.md` preserves **the raw detailed history**, intentionally
append-oriented rather than optimized for linear reading.

This is a graph, not a stack of documents. A new operator should normally move:

```text
AGENTS → STATUS → STATE → NOTEPAD → filetree
                                ↓
                     CONTEXT → dated MEMORY section / exact artifact
```

After material work: update `NOTEPAD.md` first while the state is live;
distill durable outcome to `STATE.md` / `MEMORY.md`; update `CONTEXT.md` with
the new relation; update `filetree.md` if paths or ownership changed; update
this file only if the state-machine route changed.

## Investigation doctrine (binding)

**Measure the system. Report what the evidence supports.**

**Motto:** *Stone-cold facts. Evidence before narrative. Walk the evidence
forward.* The investigation is not a rebuttal, accusation, or defense brief.
It begins with retained evidence and lets deterministic measurements set the
shape of the public account.

Project Neuter is NOT tasked with proving OpenAI cut limits, and NOT tasked
with proving it did not. Every quantitative or structural finding must follow:

```
RAW EVIDENCE → deterministic tool → persisted derived artifact → verification → interpretation
```

Model context may propose hypotheses, request measurements, interpret
persisted reports, and flag missing measurements. Model context may NOT be the
canonical analytical substrate. No finding originates solely from model memory.

## Finding status (navigation level — details live in STATE.md / STATUS.md)

**Complete:** laptop raw extraction (streaming, 69,489 token_count events,
verifier PASS, hashes match freeze manifest).

**Disputed (analysis):** account-wide scope semantics; envelope-estimator
interval validity; scope reset-count statistics; harness median statistics;
the 8.180M vs 7.846M tokens/1% comparison. All disputed via external audit +
independent reproduction (2026-08-21).

**Superseded:** Pass 2 "per-stream weekly" scope (→ account-wide, then →
trajectory-identity insufficiency); "harmonic mean" terminology (→ aggregate
weighted slope); the frozen-methodology authority itself (revoked).

**Unresolved:** whether nominal/effective entitlement materially changed;
what server-side semantics map work onto reported percentages; what the
bengalfox stratum meters; whether old-secondary and new-primary are
scope-equivalent.

**Next:** execute the consolidated forensic pass. Quantify every comparison
that can be quantified. When a measurement is contaminated, emit both the
inclusive estimate and the evidence-backed filtered estimate with the exact
filter, sensitivity, confidence, and remaining failure modes. Never silently
exclude replay candidates or assume scope equivalence.

**Active continuation:****Pass 10 changes the identity boundary:** raw reported reset timestamps are mixed fixed/restamped fields; use remaining-time dynamics next, not raw-reset equality.

 Passes 4–9 provide cross-lane workload/% comparisons,
clustered bands, same-reset topology/coherence, the four-view contamination
ladder, and observed isolation/overlap sensitivity. The current owner is
`tools/pass9_topology_sensitivity.py`; next is reset-epoch proximity/jitter
measurement from persisted ledgers. Do not recreate prior passes or return to
public-casebook work.

## Environment

- **Runtime:** Python 3 (stdlib only; no third-party deps in active tools).
- **Lanes:** `evidence/artifacts/laptop/` (1.2 GB, 2026-05→08) and
  `evidence/artifacts/desktop/` (1.7 GB, 2025-09→2026-08).

### Commands

```bash
# Pass 1 streaming extraction (per lane)
python3 tools/codex_forensics.py --lane laptop --root . --run-id <id>

# Pass 3 finalizer (laptop canonical run; frozen tool, analysis disputed)
python3 tools/pass3_finalize_laptop.py --root . --run-id laptop-final

# Integrity check of a run dir (parse all JSON/JSONL, sqlite integrity)
python3 - <<'EOF'
# ad-hoc: json.load every .json/.jsonl, sqlite3 PRAGMA integrity_check
EOF
```

## Authority order

1. operator's explicit current instruction
2. current source / executable behavior / direct evidence
3. `SPEC.md` → 4. `STATE.md` → 5. project contracts → 6. `ANTITHESIS.md` →
7. `MEMORY.md` → 8. `CONTEXT.md` → 9. task surfaces → 10. `NOTEPAD.md` →
11. generated prose and stale summaries

Never let generated prose silently outrank implementation or normative source.
When surfaces conflict: record the conflict, determine which is stale, repair
deliberately, update persistent state.

## Working loop (during work)

`observe → orient → act → validate → persist → derive next`

When one surface materially changes, ask what else became stale. Update only
the surface whose semantic role changed: runtime truth → `STATE.md`; durable
knowledge → `MEMORY.md`; relational understanding → `CONTEXT.md`; normative
intent → `SPEC.md`; rejected direction → `ANTITHESIS.md`; active scratch →
`NOTEPAD.md`; structure → `filetree.md`; navigation/doctrine → `AGENTS.md`.

## Validation

`STATE.md` / `STATUS.md` are the sources of truth for "is this repository
internally consistent?". A change is not landed merely because it was edited.
Validation is proportional to the change; a packet/handoff is not complete
until its relevant checks pass. Fail loud: no silent fallbacks, no swallowed
exceptions, no fake success, no unreported skipped tests.

## Before handoff — leave a better organism

1. Run relevant validation. 2. Update `STATE.md`. 3. Distill durable findings
from `NOTEPAD.md` into their proper surfaces. 4. Leave `NOTEPAD.md` resumable.
5. Refresh `filetree.md` if structure changed. 6. Record exact unresolved
blockers. 7. Leave an imperative next-action statement.

## Hard bans

- Never modify raw evidence. Never encode a predetermined conclusion (either direction).
- Never begin a new numerical-entitlement methodology before operator review.
- Never resurrect superseded findings (per-stream weekly; harmonic mean; freeze authority).
- Never let generated prose outrank implementation or evidence.
- Never silent drops: every unparseable line / rejected interval persists a reason.
- Never init/commit/push Git.
- Never dump artifacts outside `outputs/<run-id>/`.
- Never proliferate agents beyond the four-agent boundary without evidence.

---

# Golden Path Doctrine

> All operators must walk the Golden Path. This is not a ReAct loop or a
> predetermined workflow. The Golden Path is not knowable in advance by the
> user or the operator. There is a narrow path to victory, but success does not
> come from pretending the future can be fully planned. To walk the Golden Path
> is to trust your ability to take the next correct step from the state that
> actually exists.

The Golden Path is not a flowchart. Real codebases do not behave that way.
The Golden Path is closer to a domino run: each correct action changes the
state of the repository, and that new state makes a different next action
possible, necessary, or obvious. The orchestration layer does not need to know
the final domino; it needs to identify the next justified domino from the state
produced by the one that just fell. When there is no justified next action, the
chain is complete.

The discipline is:

1. recover current state,
2. take the next justified action,
3. validate what changed,
4. persist the new state,
5. derive the next action from reality.

This is not an invitation to reason forever. It is an instruction to trust
validated state enough to keep walking.

**Pass 11 active evidence:** `tools/pass11_interval_reset_dynamics.py` is complete. Use only matched reset-dynamics evidence classes for subsequent numeric comparisons; no raw-reset identity revival.

**Pass 12 correction:** raw-reset and session-continuity partitions produce opposite numerical signs. Stop treating any local partition as a capacity estimator; consolidate the contradiction matrix next.

**Operator correction (2026-08-21):** do not ingest external/public material or screenshots yet. Continue script-only, cross-reference analysis of the retained casefile until its analytical coverage is complete. Screenshots are last contextual evidence. Internal plots may be script-generated analysis only, never a substitute for remaining measurement.

**Continuity audit (2026-08-21):** Pass 4–13 outputs/manifests, active pass tools, and all ten named state surfaces were mechanically checked.

**Pass 14 routing:** ledger-field lexical coverage is complete (27 fields/lane, no gaps). Internal deterministic analytical visualization is now permitted; public/screenshot ingestion remains prohibited.

**Latest handoff:** root `HANDOFF.md` is the current laptop-move resume packet. On resume, it follows `AGENTS → STATUS → STATE → NOTEPAD → filetree`; it does not override current operator instruction.

**Git diagnostic (2026-08-21):** live origin is 0 ahead; local main is 1 ahead at `91c743e`, with later work uncommitted. If VS Code shows pull, do not force-pull/rebase/reset; commit public scope then push.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.

**Git checkpoint complete:** `main` and `origin/main` are synchronized after the final handoff push. The Pass 7 243.32 MB audit remains local/ignored due GitHub transport limit and is documented; never treat that as analytical exclusion.
