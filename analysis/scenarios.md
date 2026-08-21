# Scenario Analysis (Alpha/Beta/Gamma) — SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY

## Alpha — Material undisclosed quota-accounting changes
- **Initial confidence:** Not assessed; seed-only.
- **Core idea:** Codex usage limits, quota denominators, accounting, reset behavior, or telemetry materially changed over time without clear user disclosure, recoverable from differential comparison of SRC-001 vs. SRC-002 against the disclosure baseline.
- **Needed evidence:** Version-anchored installation inventories, state/telemetry file mapping, release-note recovery, delta analysis between eras.

## Beta — Disclosed or incidental change drift
- **Initial confidence:** Not assessed; live rival.
- **Core idea:** Observed quota-behavior differences trace to disclosed changelogs, plan/tier differences, feature gating, or bugfixes — no material undisclosed regime change.
- **Needed evidence:** Changelog/release-note coverage, version anchoring, tier/plan context for both installations.

## Gamma — Client telemetry is not authoritative accounting
- **Initial confidence:** Not assessed; black-swan hypothesis.
- **Core idea:** Client-side quota/limit telemetry is an unreliable or manipulated surface — divergent from, or adaptive against, server-side accounting — making local state misleading evidence for the mission question.
- **Needed evidence:** Cross-checks between local records and any server-visible accounting, sampling/lag analysis, signs of adaptive or truncated client counters.
