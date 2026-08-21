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
- **DESKTOP = NOT STARTED.** Do not begin. Methodology revision comes first.
- **PUBLICATION PREP = ACTIVE.** Documentation/state task only. No forensic
  analysis in this phase.
- **Git:** NOT initialized. Never init/commit/push. The operator handles it.

## Exact reading order (fresh agent)

1. `AGENTS.md` — this file
2. `STATUS.md` — fastest human answer to "where are we"
3. `STATE.md` — exact present truth
4. `handoff/2026-08-20-laptop-freeze/HANDOFF.md` — freeze-context (historical)
5. `NOTEPAD.md` — active working cognition (REQUIRED during investigation)
6. `SPEC.md` — normative identity/architecture
7. `ANTITHESIS.md` — negative space / failure grammar
8. `filetree.md` — topology (REQUIRED before blind filesystem traversal)
9. `MEMORY.md` → `CONTEXT.md` — history/relations, only as needed

## Persistent surface roles (canonical by kind)

| Surface | Owns | Gitignore |
|---|---|---|
| `AGENTS.md` | navigation, phase, doctrine, what-not-to-redo | tracked |
| `STATUS.md` | condensed human-facing scientific state | tracked |
| `STATE.md` | exact runtime truth | **ignored** (private) |
| `SPEC.md` | normative identity, evidence model, invariants | tracked |
| `ANTITHESIS.md` | negative space, failure grammar | tracked |
| `MEMORY.md` | chronological history of decisions/discoveries | **ignored** (private) |
| `CONTEXT.md` | relational index into MEMORY | **ignored** (private) |
| `NOTEPAD.md` | active working scratch (never canon) | **ignored** (private) |
| `filetree.md` | repository topology map | tracked |
| `SIC.md` | case authority (SSDS casefile) | tracked |
| `README.md` | public-facing presentation | tracked |
| `PUBLICATION_MANIFEST.md` | artifact publication classification | tracked |
| `handoff/` | freeze/resume packets | **ignored** |
| `evidence/` | raw evidence — immutable, never public | **ignored** |
| `outputs/` | derived forensic artifacts | **ignored** |

## Investigation doctrine (binding)

**Measure the system. Report what the evidence supports.**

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

**Next:** trajectory-identity methodology revision → desktop lane → cross-lane
comparison. All after operator review.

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
- Never begin desktop before methodology revision + operator review.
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
