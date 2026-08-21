# Project Neuter — Pass 10 Reported Reset Restamping Dynamics

## Question

Earlier passes used exact reported reset values as a conservative observation key. This pass asks whether the client reports a fixed reset epoch or repeatedly restamps a reset value as observations occur. It does not infer server behavior; it measures the serialized client field.

## Consecutive same-session transitions

A transition is **restamped/remaining-stable** when reported-reset change matches observation-time change within 0.01 seconds. It is **fixed-reset** when reported reset itself remains within 0.01 seconds. All remaining transitions are kept as `other_transition`.

| lane | limit | plan | role/window | transitions | restamped stable | fixed reset | other | restamped % | fixed % | median |Δremaining| | p90 |Δremaining| |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| desktop | null/missing | null/missing | primary/299m | 3,420 | 1,666 | 3 | 1,751 | 48.7% | 0.1% | 3.000 | 68.000 |
| desktop | null/missing | null/missing | secondary/10079m | 3,420 | 1,665 | 4 | 1,751 | 48.7% | 0.1% | 3.000 | 68.000 |
| laptop | codex | prolite | primary/300m | 24,505 | 4,569 | 19,522 | 414 | 18.6% | 79.7% | 7.679 | 35.399 |
| laptop | codex | prolite | primary/10080m | 38,320 | 16,363 | 18,554 | 3,403 | 42.7% | 48.4% | 3.200 | 22.261 |
| laptop | codex | prolite | secondary/10080m | 24,505 | 4,575 | 19,823 | 107 | 18.7% | 80.9% | 7.679 | 35.306 |

## What this changes

A reported reset value that advances with the observation timestamp while remaining time is stable is not a fixed raw epoch suitable for unqualified trajectory identity. It is evidence of client-field restamping or recomputation. This does not erase previous local interval measurements; it narrows their reset-key interpretation. Future clustering must use measured remaining-time dynamics and report any grouping as sensitivity, rather than calling raw reset-value equality or inequality server identity.

## Files

- `reset_transition_audit.csv` — every consecutive same-session derived-ledger reset transition.
- `reset_dynamics_summary.csv` — all observed strata.
