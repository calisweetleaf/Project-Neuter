# STATE — Project Neuter

Exact runtime truth. Update whenever truth changes.
Historical and superseded detail lives in `MEMORY.md`, not here.

## Phase (2026-08-21)

- LAPTOP RAW EXTRACTION = **COMPLETE** (integrity-verified; hashes match freeze manifest).
- LAPTOP ANALYSIS = **PARTIALLY VALID / SCIENTIFIC FREEZE REVOKED.**
- DESKTOP = **NOT STARTED.**
- PUBLICATION PREP = **ACTIVE** (documentation/state only; no forensic analysis).

## Evidence

- `evidence/artifacts/laptop/` — 1.2 GB, 453 JSONL files, 375,889 rollout lines,
  1,141 history rows, 81 session_index rows. Sessions 2026-05-26 → 2026-08-12.
- `evidence/artifacts/desktop/` — 1.7 GB, 311 JSONL files, ~255k rollout lines,
  4,610 history rows, 14 session_index rows. Rollouts 2025-09-08 → 2026-08-04.
- Per-run evidence hashes: captured in `outputs/<run-id>/` (452 files hashed for
  the laptop run). `evidence/hashes.sha256` remains bootstrap-empty (known).

## Tooling

- `tools/codex_forensics.py` — **ACTIVE**. Streaming one-lane-per-run forensic
  runner, four agents (SessionReconstructor, Accounting, Regime, Verifier).
  Stdlib only. Lane-generic.
- `tools/pass3_finalize_laptop.py` — canonical-run finalizer. **Analysis
  disputed**: laptop-hardcoded (lane path, PASS1_RUN, JUL12, static
  scope/chronology stats) and its envelope estimator keyed on the nominal
  limiter tuple. Supersedes Pass 2 conclusions.
- `tools/pass2_harden_accounting.py` — diagnostic only; scope conclusion
  superseded.
- `tools/codex_forensics_agents.py` + `archive/token_forensics_agents.py` —
  reference material, not active.

## What is defensible today (OBSERVED / DERIVED, laptop lane)

- **Rate-limit topology change on 2026-07-12T19:15:48Z:** primary window
  300 min + secondary 10080 min → primary 10080 min + secondary null
  (prolite, `limit_id=codex`). Propagation overlap ~77 min, 7 straddling
  files. OBSERVED.
- **Plan chronology:** prolite 2026-05-27 → 2026-08-07; brief free blip
  2026-07-07 (~1 h); plus from 2026-08-10. Matches operator anchors.
- **Integer quantization:** `used_percent` is strictly integer 0–100 in all
  observations; dpct=1 intervals carry large relative error.
- **`codex_bengalfox` / `GPT-5.3-Codex-Spark` is a distinct named-limit
  stratum** (separate limit_id + limit_name, own reset epoch inventory).
- **Replayed/restamped accounting snapshots exist:** token_count sequences
  from earlier sessions (e.g. session 019f818e, 2026-07-20) reappear inside
  later rollouts (e.g. 019f87de, 2026-07-22) with identical usage values and
  new timestamps.
- **Multiple reset trajectories exist beneath the same nominal limiter tuple**
  `(limit_id, plan_type, role, window_minutes)`: 28 distinct raw reset epochs
  under plain codex/prolite/primary/10080 (vs 11 120s-buckets); up to 4
  concurrent trajectories at one wall-clock moment. The nominal tuple is NOT
  proven trajectory identity.
- **Broader workload/session amplification exists** across the laptop period;
  conventional-median recompute: ~7.21M → ~13.22M tokens/session (±7 active
  days, ~1.83x). It does NOT temporally coincide cleanly with the July 12
  topology change.

## Disputed / not defensible as published

- **Account-wide scope semantics** (Pass 3 narrative). Disputed by concurrent
  distinct reset trajectories and replay evidence.
- **Envelope-estimator interval validity.** 235/570 new-primary burn intervals
  accumulate tokens from 2+ distinct reset epochs (192 multi-file); 14/319
  old-secondary intervals likewise.
- **Scope reset-count statistics.** `old_secondary_10080.raw_reset_values=63`
  is the COMBINED plain-codex (23) + bengalfox (40) count — contaminated.
- **Harness median statistics.** Pass 3 `dist()` uses nearest-rank, not
  conventional median; reported 2.05x (±7) recomputes to ~1.83x.
- **The 8.180M vs 7.846M tokens/1% comparison** (old-secondary vs new-primary
  aggregate slopes). CONTAMINATED as published; do not cite as a finding.

## Unresolved

1. What server-side accounting semantics map model/harness work onto reported
   Codex usage percentages, and did effective or nominal entitlement materially
   change? (Central open question.)
2. Whether old-secondary (10080) and new-primary (10080) are scope-equivalent.
3. What the bengalfox/Spark stratum meters.
4. Whether replay/restamp events represent resume-replay, rollout merge, or
   something else; and how to filter them deterministically.
5. How to define trajectory identity that isolates burn intervals correctly
   (reset-epoch-exact with session-level jitter pairing is the leading
   candidate; not yet implemented).

## Superseded (do not resurrect)

- Pass 2 "per-stream weekly" scope interpretation.
- "Harmonic mean" terminology for sum(tokens)/sum(dpct) → aggregate (weighted) slope.
- The frozen-methodology authority itself (revoked 2026-08-21; preserved
  historically in `handoff/2026-08-20-laptop-freeze/METHODOLOGY_FREEZE.md`).

## Current outputs

- `outputs/laptop-20260820-221938/` — Pass 1 extraction (ACTIVE substrate).
- `outputs/pass2-final/` — hardening exploration (superseded conclusions).
- `outputs/laptop-final/` — canonical run (extraction valid; analysis disputed).
- `handoff/2026-08-20-laptop-freeze/` — freeze packet (historical context).

## Immediate next action

Methodology revision: trajectory-identity-aware burn estimator design, then
operator review, then desktop. No desktop run until review. No Git operations
(operator handles).

## Hard bans (unchanged)

Raw evidence immutable. No predetermined conclusion. No silent drops. No
desktop yet. No Git init/commit/push. No public docs that hide uncertainty.
