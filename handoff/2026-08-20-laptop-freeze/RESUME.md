# RESUME — Project Neuter Fresh-Instance Procedure

Minimal restart procedure for a fresh agent with no conversational context.

## Read first, in this order

1. `AGENTS.md` — navigation + current phase (this repo's live state layer)
2. `handoff/2026-08-20-laptop-freeze/HANDOFF.md` — this freeze packet
3. `STATE.md` — exact runtime truth
4. `handoff/2026-08-20-laptop-freeze/METHODOLOGY_FREEZE.md` — frozen method
5. `handoff/2026-08-20-laptop-freeze/CHECKPOINT.json` — machine checkpoint
6. `outputs/laptop-final/run_summary.json` — canonical results summary
7. `filetree.md` — topology before wandering

Then, only if needed for detail: `MEMORY.md` (history), `SPEC.md` (normative
contract), `ANTITHESIS.md` (negative space), `NOTEPAD.md` (scratch).

## State

- LAPTOP = COMPLETE / FROZEN. Canonical: `outputs/laptop-final/`.
- DESKTOP = NOT STARTED. Do not begin without operator review.

## Exact desktop command (after review)

The frozen tool hardcodes the laptop lane. The approved desktop step:

1. Parameterize `tools/pass3_finalize_laptop.py` with `--lane laptop|desktop`
   (replacing the hardcoded `laptop` path selection). Do NOT change estimator
   semantics, interval rules, dedup handling, or scope semantics.
2. Run Pass 1 extraction first if desktop-derived events do not exist:
   `python tools/codex_forensics.py --lane desktop`
   (this writes `outputs/desktop-<run-id>/`).
3. Then run the finalizer against it:
   `python tools/pass3_finalize_laptop.py --lane desktop --root . --run-id desktop-final`
   (exact flags per the parameterized tool; do not invent new options).

Expected output location convention: `outputs/desktop-final/` (or
`outputs/desktop-<run-id>/` for Pass 1).

## When the methodology may be changed

Only if desktop exposes a genuinely incompatible historical schema. Examples:
- missing `last_token_usage` fields in older rollouts (2025-era `info: null`
  token_count rows already occur on desktop)
- structurally different rate-limit payloads that break identity extraction
- an incompatible timestamp format

Procedure: RECORD the incompatibility in NOTEPAD.md and a new
`handoff/<date>-<topic>/` note BEFORE modifying anything. Never silently adapt.

## Hard bans

- Methodology must NOT change merely because desktop produces different
  results.
- Do NOT re-run or re-derive the laptop lane.
- Do NOT resurrect superseded findings (per-stream weekly scope; harmonic-mean
  terminology).
- Do NOT modify raw evidence.
- Do NOT encode a predetermined conclusion.
- Do NOT initialize Git or push (operator does this).
- Do NOT begin desktop before operator review.
