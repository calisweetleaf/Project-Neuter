# STATE — Project Neuter

Exact runtime truth. Update whenever truth changes.
Historical and superseded detail lives in `MEMORY.md`, not here.

## Phase (2026-08-21)

- LAPTOP RAW EXTRACTION = **COMPLETE** (integrity-verified; hashes match freeze manifest).
- LAPTOP ANALYSIS = **PARTIALLY VALID / SCIENTIFIC FREEZE REVOKED.**
- DESKTOP = **INHERITED PIPELINE + DIRECT REGIME CHARACTERIZATION COMPLETE.**
  Base ledger: `outputs/desktop-20260821-124639/`; Pass 2:
  `outputs/desktop-pass2-v2-rejections-explicit/`; context-repaired Pass 3:
  `outputs/desktop-final-v3-context-fixed/`; direct regime report:
  `outputs/desktop-regime-characterization-v3-tuples-workloads/`. Early desktop rows omit
  `limit_id` and `plan_type`; null identity components remain explicit rather
  than causing those intervals to be silently discarded.
- PUBLIC CASEBOOK V1.1 = **FROZEN**. It is retained but not an active work
  surface.
- FORENSIC ACCOUNTING = **REACTIVATED BY EXPLICIT OPERATOR AUTHORITY**. The
  active task is a new cross-regime pass from the immutable Pass 1 ledgers.
  It must quantify inclusive and evidence-backed filtered comparisons with
  confidence/sensitivity bands, preserve every rejected/contaminated
  measurement with a reason, and deliver human-readable findings plus plots.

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
- `tools/pass3_finalize_laptop.py` — lane/source-run parameterized finalizer.
  **Analysis disputed**: static scope/chronology prose and its envelope
  estimator are not authoritative desktop interpretation. Desktop v3 repaired
  a context-loader indentation defect and loaded all 222 desktop rollouts that
  actually contain `turn_context` (not the former two-file subset).
- `tools/pass2_harden_accounting.py` — lane/source-run parameterized diagnostic
  pass. Its inherited scope/capacity interpretation remains superseded; desktop
  v2 nevertheless preserves every reported cycle/zero-token rejection as a
  reasoned row rather than silently counting it only in summary counters.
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
- **A universal restart-anchoring rule.** Exact new-primary reset epochs do
  not consistently first appear at a session start: 14/28 are first retained
  within 60 seconds of their observing session's first ledger event, while
  others are observed up to ~2.76 hours later. This is a limited observation
  test, not a server-reset timestamp.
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
6. Whether every long cross-session identical `last_usage.total_tokens`
   sequence is admissible as a replay/restamp exclusion. The structural
   detector finds 644 condensed runs of >=8 matching snapshots (including the
   25-snapshot Case 2 run), but retained telemetry alone does not establish
   that every such structural run is non-live accounting movement.

## Superseded (do not resurrect)

- Pass 2 "per-stream weekly" scope interpretation.
- "Harmonic mean" terminology for sum(tokens)/sum(dpct) → aggregate (weighted) slope.
- The frozen-methodology authority itself (revoked 2026-08-21; preserved
  historically in `handoff/2026-08-20-laptop-freeze/METHODOLOGY_FREEZE.md`).

## Current outputs

- `outputs/forensic-pass4-20260821/` — **ACTIVE** consolidated forensic
  findings package from `tools/pass4_forensic_findings.py`: 207,741 role
  observations, 25,820 exact epochs, 13,956 local intervals, 22 explicit
  fragment breaks, 14 configurations, 3 full displayed-percent spans; Markdown
  findings, CSV/JSONL audit layer, regime timeline and sensitivity SVGs.
- `outputs/forensic-pass5-trajectory-envelopes-20260821/` — **ACTIVE** exact
  reset candidate-envelope extension: 1,015 envelopes, 3 full observed
  0→100 envelopes, and 8 cross-regime inclusive/filtered clustered 90% bands.
- `outputs/forensic-pass6-full-span-fragment-topology-20260821/` — completed
  precision topology measurement from `tools/pass6_full_span_fragment_topology.py`.
  The three core Pass 4 observed 0→100 local fragments share exact reset
  candidates with 2/4/13 session fragments, 1/4/52 overlap pairs, and maximum
  observed client concurrency 2/3/8. Parallel local workloads are 3,807,632 /
  62,621,945 / 45,757,161 tokens (0.04× / 1.16× / 0.79× of core); no fragment
  has the existing named replay/duplicate flag. This is client-observation
  topology, not server scope or account capacity.
- `outputs/forensic-pass7-cross-session-coherence-20260821/` — completed
  derived-ledger coherence measurement from
  `tools/pass7_cross_session_coherence.py`: 543,748 five-second cross-session
  pairs across 1,794 multi-session exact reset candidates. Desktop old
  null/null strata are highly coherent (primary 84.7%, secondary 93.9% exact
  agreement); laptop Pro Lite inclusive strata are mixed and replay-exposed,
  while named filtered sensitivity is much more coherent. This proves a mixed
  client-observation pattern only, not server scope/capacity.
- `outputs/forensic-pass8-contamination-sensitivity-20260821/` — completed
  four-view sensitivity ladder from `tools/pass8_contamination_sensitivity.py`.
  For desktop old-secondary 10079 → laptop new-primary 10080 it quantifies
  20.77× inclusive, 16.35× replay-only removed, 17.26× duplicate-only removed,
  and 16.48× both removed, each with a deterministic 90% cluster band. Every
  local interval is classified rather than silently excluded.

- `outputs/laptop-20260820-221938/` — Pass 1 extraction (ACTIVE substrate).
- `outputs/pass2-final/` — hardening exploration (superseded conclusions).
- `outputs/laptop-final/` — canonical run (extraction valid; analysis disputed).
- `outputs/laptop-trajectory-identity-20260821/` — exact-epoch trajectory
  start anchoring measurement (valid, limited observation test).
- `outputs/laptop-old-secondary-overlap-20260821/` — old-secondary exact-epoch
  observation-window overlap measurement (valid; 10 epoch pairs, max 3
  concurrent).
- `outputs/laptop-replay-total-8-v2-20260821/` +
  `outputs/laptop-replay-runs-20260821/` — reproducible structural replay-run
  measurement (valid; no automatic burn exclusion adopted).
- `outputs/laptop-replay-sequences-20260821/`,
  `outputs/laptop-replay-sequences-8-20260821/`, and
  `outputs/laptop-replay-full-usage-8-20260821/` — retained exploratory
  signature probes. The total-only signature finds Case 2; the full-snapshot
  signature does not. Neither is an adopted filtering rule.
- `outputs/desktop-20260821-124639/` — desktop base four-agent compact ledger
  and verifier PASS.
- `outputs/desktop-final/` — retained first desktop finalizer attempt; verifier
  FAIL made the early null-metadata schema explicit.
- `outputs/desktop-final-v2/` — desktop finalizer after nullable metadata
  validation was made explicit; verifier PASS (4,681 valid intervals, 1,407
  explicit rejections).
- `outputs/desktop-final-v3-context-fixed/` — authoritative desktop Pass 3
  rerun after all available desktop `turn_context` files were loaded; verifier
  PASS (4,681 valid, 1,407 explicit rejections; JSON/JSONL + SQLite PASS).
- `outputs/desktop-pass2-v2-rejections-explicit/` — desktop Pass 2 diagnostic
  run: 3,801 primary + 1,429 secondary intervals; 131 rejected intervals
  persisted with reasons (129 cycle boundaries, 2 zero-token increases).
- `outputs/desktop-regime-characterization-v3-tuples-workloads/` — direct
  desktop ledger chronology/regime report. It persists 6,352 exact raw
  limit/reset tuples and workload rows for all 8 candidate-regime sessions.
  Earliest observed regime is null/null + 299/10079 from 2025-10-02 to
  2025-10-30 (3,428 observations); its 310/154 normalized primary/secondary
  reset epochs overlap heavily (max concurrency 27/39), so it is not a clean
  counter-identity baseline for a numerical entitlement estimate.
- `outputs/cross-lane-structural-v3-complete-desktop/` — validated structural comparison
  of completed desktop and laptop derived outputs. It establishes that the
  desktop older 299/10079 configuration predates the laptop corpus, but not
  nominal/scope equivalence or a numerical entitlement comparison.
- `handoff/2026-08-21-public-casebook-transition/` — active thick transition
  packet for a different model entering the public casebook phase. `HANDOFF.md`
  is the human packet; `CHECKPOINT.json` holds active output paths, PASS
  anchors, raw-boundary paths, and source hashes.
- `handoff/2026-08-20-laptop-freeze/` — freeze packet (historical context).
- `outputs/casebook-20260821/` — FROZEN public evidence-to-human casebook
  (built by `tools/build_public_casebook.py`). Contains `index.html`
  (self-contained static page: chronology/regime map, concrete work view,
  counter topology view, replay/restamp view, finding-status/boundary view;
  every card carries finding status + source paths + measurement name +
  interpretation boundary), `casebook_data.json` (machine-readable extract),
  and `manifest.json` (15 consumed-input SHA-256s + output hashes). V1.1's
  two additional derived inputs are the Case 2 accounting ledger and condensed
  replay-run record; it publishes only a sanitized selection of their session,
  timestamp, and total-token facts. Build is deterministic (rerun
  byte-identical), reads no raw evidence, and makes no numerical entitlement
  claim.

- **Pass 9** — `outputs/forensic-pass9-topology-sensitivity-20260821/` — completed observed-isolated versus observed-overlapped sensitivity. 4,933/9,023 intervals respectively; the old-secondary comparator has no overlapped intervals, so only isolated ratios are defined.

## Immediate next action- **Pass 10** — `outputs/forensic-pass10-reset-restamping-20260821/`: reported reset field is mixed fixed/restamped; old desktop is 48.7% restamped and 0.1% fixed. Exact raw reset is now observation partition only.



Measure reset-epoch proximity/jitter clusters per nominal stratum. Quantify the
empirical distribution of reset gaps in seconds, minutes, and days; report
workload/% comparisons within exact resets, close reset groups, and distant
reset groups only as sensitivity views. Do not merge resets into identity by
assumption, and do not return to public-casebook work, infer a quota cut, or
perform Git operations.

## Hard bans (unchanged)

Raw evidence immutable. No predetermined conclusion. No silent drops. No
automated replay exclusion. No Git init/commit/push. No public docs that hide
uncertainty.

- **Pass 11** — `outputs/forensic-pass11-interval-reset-dynamics-20260821/`: matched mixed/other dynamics class preserves 15.37× inclusive / 14.62× both-removal requested ratio; unmatched classes have no fabricated ratio.

- **Pass 12** — `outputs/forensic-pass12-session-continuity-20260821/`: raw-reset-independent session continuity gives 0.34× inclusive / 0.27× both-removed versus Pass 4 reset-keyed >1 ratios. Numerical entitlement direction is not stable under defensible local partitions.

- **Pass 13** — `outputs/forensic-pass13-consolidated-findings-20260821/`: authoritative local-telemetry matrix. Opposite signs mean entitlement direction unresolved; external/server semantics or controlled experiment required. **Operator correction:** external ingestion is deferred; first complete script-only local coverage/cross-reference analysis.

- **Continuity audit** — Pass 4–13 output declarations, active tools, and all ten required state surfaces mechanically verified after consolidation.

- **Pass 14** — `outputs/forensic-pass14-field-coverage-20260821/`: 27 derived-ledger field paths per lane and no active-script lexical gaps. Next is internal script-generated analytical visual synthesis only.

- **Laptop-move handoff** — root `HANDOFF.md` is current and contains the exact resume route, substantive findings, raw boundary, next action, and VS Code push procedure.

- **Git diagnostic** — live origin is not ahead; local main has existing unpushed `91c743e` plus later uncommitted forensic work. Commit public scope then push normally; no force pull/rebase/reset.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.

- **Git push complete** — `main` and live `origin/main` synchronized after the final handoff push. Pass 7 243.32 MB pair audit retained locally/ignored as documented GitHub-size transport exception.
