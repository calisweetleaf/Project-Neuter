# HANDOFF — Project Neuter, 2026-08-20 Laptop Freeze

> Internal restart packet. Not public documentation. Written at machine
> power-off. A fresh agent with zero conversational context must be able to
> resume the project correctly from this file plus the listed artifacts.

## Project objective

Determine whether OpenAI Codex usage-limit, quota-accounting, reset, and
telemetry behavior materially changed over time without clear disclosure, using
retained local evidence from two independent installations. The mission is to
determine WHAT changed — never to prove a pre-chosen conclusion.

Case ID: `SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY`

## Evidence lanes

- `evidence/artifacts/laptop/` — 2026-05-26 → 2026-08-12. 1.2 GB, 453 JSONL.
  The modern-regime lane. **ANALYZED. COMPLETE.**
- `evidence/artifacts/desktop/` — 2025-09-08 → 2026-08-04. 1.7 GB, 311 JSONL.
  The historical-baseline lane. **NOT STARTED.**
- Lane labels are provenance only. Desktop is the older lineage and is expected
  to expose the pre-limit-era accounting.
- Raw evidence is NEVER committed (`.gitignore`), never modified, never pushed.

## Laptop evidence span

2026-05-27T04:08:28Z → 2026-08-13T05:51:11Z. 69,489 token_count events,
451 rollout files, 4,743 distinct rate-limit observations, 2 corrupt raw lines
(recorded with reasons).

## Current project phase

LAPTOP = COMPLETE / FROZEN. DESKTOP = NOT STARTED.
Next: apply the frozen methodology unchanged to the desktop lane after resume.

## Canonical laptop output

`outputs/laptop-final/` — 14 artifacts + `analysis.db` (SQLite).
Prior runs preserved: `outputs/laptop-20260820-221938/` (Pass 1 streaming
extraction) and `outputs/pass2-final/` (Pass 2 hardening exploration; some of
its conclusions superseded).

## Frozen methodology status

FROZEN. Tool: `tools/pass3_finalize_laptop.py` v1.0.0.
Full definition and script hashes: `handoff/2026-08-20-laptop-freeze/METHODOLOGY_FREEZE.md`.

## Verifier status

PASS (canonical run). See `outputs/laptop-final/verification.json`.

## Exact major findings (accepted)

1. **July 12 accounting-topology migration (OBSERVED):** primary rate-limit
   window changed from 300 min (with 10080-min secondary) to 10080 min (with
   secondary null). First new-structure event 2026-07-12T19:15:48Z; last
   old-structure event 20:32:24Z. Overlap ~77 min across 7 straddling files.
   NOT an instantaneous global flip.
2. **Account-wide counter semantics:** the normal Codex weekly counter is an
   account-wide counter observed concurrently by multiple client streams.
   Stale/racy reads explain apparent percent oscillation (same-second 74↔75
   observed at a fixed reset).
3. **Bengalfox is a separate named-limit stratum:** `limit_id=codex_bengalfox` /
   `limit_name=GPT-5.3-Codex-Spark` (1695 reset values, small per-boundary use
   counts) was the source of the apparent reset-identity proliferation. It is
   excluded from general burn/harness/capacity comparisons.
4. **Aggregate slopes (tokens per 1%):**
   - Pro Lite old 10080-secondary: ~8.180M (n=319)
   - Pro Lite new 10080-primary: ~7.846M (n=570)
   - Pro Lite 300-primary: ~1.087M (n=1617; sliding-window estimator biased)
   - Plus 10080-primary: ~1.325M (n=109)
   - Free 43200-primary: ~31.9k (n=34)
   These do NOT by themselves support a large Pro Lite quota-size reduction.
5. **Harness amplification:** broad workload increase exists over the laptop
   period (±7 active days: 59 sessions before at 6.45M tokens/session median vs
   129 after at 13.2M), but it does NOT temporally coincide cleanly with the
   limit-cut window. The ±3 active-day comparison does NOT support attributing
   the limit-cut event to harness amplification.
6. **Plan chronology matches operator anchors:** prolite 2026-05-27 → 2026-08-07
   (~2.4 months; anchor said ~2 months); brief free blip 2026-07-07 (1 hour);
   plus from 2026-08-10.

## Findings superseded (do not resurrect)

- **Pass 2 "per-stream weekly" scope interpretation — SUPERSEDED.** The new
  10080-primary is NOT per-stream. See findings 2 and 3.
- Pass 2 capacity terminology: `sum(tokens)/sum(dpct)` was called a "harmonic
  mean". It is an **aggregate (weighted) slope**. Corrected everywhere in
  Pass 3.
- Pass 2 "per-stream estimator" for burn intervals — superseded by the envelope
  estimator in the frozen methodology.

## Explicitly preserved correction

**Harness amplification exists over the broader laptop period, but it does NOT
temporally coincide cleanly with the identified limit-cut window. The ±3
active-day comparison does not support claiming that harness amplification
caused the limit-cut event.**

Do not encode "harness amplification explains the limit cuts" as a conclusion.

Also preserved: the historical/community limit-cut event remains UNRESOLVED and
must not be explained away by the broad harness trend. Pro Lite slopes above do
not establish a large quota reduction by themselves. The limit-cut question is
open pending desktop chronology.

## Unresolved questions

1. Whether the historical/community limit-cut event corresponds to a real
   server-side quota reduction (needs desktop-era evidence and disclosure
   chronology).
2. Whether old-secondary and new-primary weekly counters measure the same
   entitlement (they are both account-wide and weekly-duration; treated as
   comparable but with the caveats in METHODOLOGY_FREEZE.md).
3. What the bengalfox/Spark named-limit actually meters (rarely-used stratum).
4. Whether the 300-min sliding-window envelope bias can be reduced with a
   dedicated sliding-window estimator (NOT required for desktop pass).

## Next action

Apply the frozen methodology to desktop after operator review. The frozen tool
hardcodes the laptop lane; the approved desktop step is to parameterize the lane
(`--lane`) WITHOUT changing estimator semantics, then run. See RESUME.md.

## Hard bans / things NOT to redo

- Do NOT begin desktop before operator review of this handoff.
- Do NOT re-run or re-derive the laptop lane (frozen; canonical artifacts exist).
- Do NOT modify the frozen methodology unless desktop exposes a genuinely
  incompatible historical schema (see RESUME.md conditions).
- Do NOT resurrect superseded findings (per-stream weekly scope; harmonic-mean
  terminology).
- Do NOT modify raw evidence, ever.
- Do NOT encode a predetermined conclusion (confirmation-bias guard).
- Do NOT initialize Git or push anything (operator does this).
- Do NOT create public-facing documentation from this packet.

## Exact resume command for desktop (after review)

```bash
# From the casefile root, after the approved lane parameterization:
python tools/pass3_finalize_laptop.py --root . --run-id desktop-final
# See RESUME.md and METHODOLOGY_FREEZE.md for the exact constraints.
```
