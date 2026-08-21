# Project Neuter — Pass 12 Session-Nominal Continuity Sensitivity

## Method

This pass reconstructs local monotonic displayed-percent intervals **within one retained session and nominal stratum without using raw reset epoch as a partition key**. It breaks on visible percentage decreases, preserves those breaks, and reports inclusive plus the existing replay/duplicate-both-removed sensitivity. It can bridge an unobserved reset if no percentage decrease was retained, so it is explicitly a continuity sensitivity, not a trajectory/capacity estimator.

## Requested old-secondary → new-primary relation

| view | old tokens/% | new tokens/% | ratio | 90% session-cluster band | old/new intervals | old/new sessions |
|---|---:|---:|---:|---|---:|---:|
| inclusive | 3,531,252 | 1,214,818 | 0.34× | 0.20–0.70× | 102/3155 | 7/179 |
| both_removed | 3,531,252 | 955,503 | 0.27× | 0.14–0.61× | 102/523 | 7/64 |

## Boundary

This is the raw-reset-independent companion to Pass 4, not a replacement. Agreement or disagreement with reset-keyed values is measured sensitivity evidence. It does not identify a server counter or entitlement.

## Files

- `session_continuity_intervals.csv` — all locally monotonic session/nominal intervals without reset partition.
- `continuity_rejections.csv` — every retained percent-decrease break.
- `continuity_strata_ladder.csv`, `requested_relation_continuity.csv` — machine-readable results.
