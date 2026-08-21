# METHODOLOGY FREEZE — Project Neuter, 2026-08-20

Frozen laptop methodology. Desktop MUST inherit this unchanged unless it
exposes a genuinely incompatible historical schema (see RESUME.md conditions).

## Frozen tool

- Script: `tools/pass3_finalize_laptop.py` (v1.0.0)
- SHA-256: `a82ec1ba11545e4b1d13808bd392b6c86c0f3156f8548b87daf12343605ad2c3`
- Consumes Pass 1 extraction: `tools/codex_forensics.py` (v0.2.0)
  SHA-256: `fa2419b67bbd93a0229bf00f01fb373ccc5dedfbda3c7ccfc52d6d6c9ca5589b`
  Input: `outputs/laptop-20260820-221938/accounting_events.jsonl` (+ sessions/
  session_accounting from the same run).
- Pass 2 script (`tools/pass2_harden_accounting.py`,
  SHA-256 `caa2b6e76cd647d70068e46fd69bebbf62d6b32140706d64b50ec4b630963163`)
  is diagnostic only; its scope conclusion is superseded.

## Invocation (laptop canonical run)

```bash
python tools/pass3_finalize_laptop.py --root . --run-id laptop-final
```

## Estimator semantics

- **Burn = envelope estimator per accounting identity.**
  Identity = `(limit_id, plan_type, role, window_minutes)` where role is
  primary or secondary.
- A burn interval closes when `used_percent` exceeds the running max for that
  identity. Interval tokens = sum of `last_token_usage.total_tokens` of all
  non-duplicate events accumulated since the previous max. `total_token_usage`
  (cumulative snapshots) are NEVER summed.
- `tokens_per_pct = request_tokens / delta_pct`.
- **Aggregate slope** (capacity) = `sum(request_tokens)/sum(delta_pct)` across
  an identity's intervals. Terminology: aggregate (weighted) slope. NOT a
  harmonic mean. NOT a point estimate times 100.
- pct values at-or-below the running max are absorbed as stale/racy reads
  (weekly fixed windows) or window aging (sliding windows) and their tokens
  remain in the accumulator.

## Interval acceptance/rejection rules

ACCEPT only when, between two consecutive pct observations of one identity:
- pct increased (strictly greater than running max)
- accumulated tokens > 0
- event is not an exact-duplicate signature member
- no reset-cluster change (reset values clustered at 120s tolerance; a cluster
  change closes the span as a cycle boundary)

REJECT (every rejection written to `rejected_intervals.jsonl` with role, file,
session_id, span_start_ts, span_end_ts, window_identity, reason):
- `cycle_boundary_reset_change` — reset cluster changed mid-span
- `zero_tokens` — pct increased with zero accumulated tokens

Duplicate events (exact signature duplicates) are skipped silently but counted
(`duplicates_skipped`) and balanced in the verifier.

## Bengalfox handling

- `limit_id=codex_bengalfox` / `limit_name=GPT-5.3-Codex-Spark` is a separate
  named-limit stratum. It is EXCLUDED from general burn, harness, and capacity.
- It may appear in its own burn identity if present in desktop data; never
  merge it with plain `codex` identities.

## Quantization treatment

- `used_percent` is strictly integer 0–100 (verified across all observations).
- Never report tokens-per-1% as having sub-percent precision. All results are
  distributions (n, median, mean, p10/p25/p75/p90, min, max, stdev, iqr) plus
  the aggregate slope.

## Accounting-scope semantics (frozen)

- The normal Codex weekly counter (old 10080-secondary and new 10080-primary)
  is an ACCOUNT-WIDE counter observed concurrently by multiple client streams.
- Same-reset percent oscillation and jittered reset values are stale/racy
  concurrent reads, NOT independent entitlements.
- The 300-minute primary is a sliding window; its envelope slope is
  upper-bound-biased and flagged as such.
- Pass 2's "per-stream weekly" interpretation is SUPERSEDED. Do not resurrect.

## Known limitations (recorded in run_summary.limitations)

1. Integer-quantized percents; dpct=1 intervals carry large relative error.
2. 300-min primary is sliding; envelope absorbs aging → upper-bound-biased.
3. Weekly windows are fixed-boundary; envelope is defensible.
4. Account-wide counters observed concurrently; individual reads stale/racy.
5. Harness after-window confounded by plan change prolite→plus 2026-08-10.
6. Activity gap 2026-07-15T06:09Z → 2026-07-20T21:59Z limits ±7 windows.
7. Bengalfox/Spark stratum excluded from general comparisons.

## Desktop MUST inherit unchanged

- Envelope estimator, identity tuple, interval accept/reject rules.
- Duplicate skipping and verifier balance checks.
- Quantization-aware reporting (distributions + aggregate slope).
- Bengalfox stratum exclusion.
- Scope semantics (account-wide, concurrent observation).
- Hard bans (no raw-evidence modification, no predetermined conclusion,
  no silent drops).

Desktop-specific allowances: lane parameterization (`--lane`), desktop
`resets_in_seconds` normalization (already handled in Pass 1 extraction),
and desktop rollouts nesting under year/month/day (already handled).
