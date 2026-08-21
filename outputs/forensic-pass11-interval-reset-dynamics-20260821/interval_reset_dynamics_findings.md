# Project Neuter — Pass 11 Interval Reset-Dynamics Sensitivity

## Scope

Pass 10 showed that raw reset values can be fixed or restamped. This pass **does not rebuild or replace** Pass 4 local intervals. It attaches the directly observed consecutive-transition dynamics inside each existing interval, then splits the existing old-secondary → new-primary comparison by evidence class. A class describes the retained transitions inside an interval; it does not prove server counter identity.

## Requested relation

| dynamics evidence | contamination | old tokens/% | new tokens/% | ratio | 90% cluster band | old/new intervals |
|---|---|---:|---:|---:|---|---:|
| fixed_only | inclusive | — | 1,039,273 | — | — | 0/1214 |
| fixed_only | both_removed | — | 982,995 | — | — | 0/301 |
| restamped_only | inclusive | — | 1,643,428 | — | — | 0/28 |
| restamped_only | both_removed | — | 203,653 | — | — | 0/1 |
| mixed_or_other | inclusive | 40,748 | 626,394 | 15.37× | 10.67–21.50× | 150/1044 |
| mixed_or_other | both_removed | 40,748 | 595,696 | 14.62× | 8.72–22.72× | 150/313 |
| no_internal_transition | inclusive | — | 872,736 | — | — | 0/1654 |
| no_internal_transition | both_removed | — | 63,850 | — | — | 0/56 |

## Boundary

Interval evidence classes: {'fixed_only': 7585, 'mixed_or_other': 3104, 'no_internal_transition': 3232, 'restamped_only': 35}. This pass makes reset dynamics visible alongside prior numerical results; it does not retroactively bless the raw-reset partition or create a new trajectory merge rule.

## Files

- `interval_reset_dynamics_classification.csv` — every existing local interval plus its contained reset transition evidence.
- `dynamics_sensitivity_ladder.csv` — stratum measurements for four dynamics classes and inclusive/both-removed views.
- `requested_relation_dynamics_sensitivity.csv` — the requested comparison with deterministic cluster bands.
