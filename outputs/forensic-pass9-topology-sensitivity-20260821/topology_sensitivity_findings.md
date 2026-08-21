# Project Neuter — Pass 9 Observed Topology Sensitivity

## Question

Passes 6–7 show that sessions can overlap under one exact reset and can show either coherent or divergent displayed percentages. This pass quantifies the existing workload/% comparisons separately for locally **observed-isolated** and **observed-overlapped** intervals. An isolated interval only lacks a retained other-session interval overlap; it is not a unique server trajectory or capacity.

## Requested old-secondary → new-primary relation

| topology | contamination view | old tokens/% | new tokens/% | ratio | 90% cluster band | old/new intervals |
|---|---|---:|---:|---:|---|---:|
| observed_isolated | inclusive | 40,748 | 2,479,908 | 60.86× | 24.11–127.53× | 150/146 |
| observed_isolated | replay_removed | 40,748 | 2,465,479 | 60.51× | 28.05–121.45× | 150/33 |
| observed_isolated | duplicate_removed | 40,748 | 2,051,042 | 50.34× | 27.37–85.19× | 150/97 |
| observed_isolated | both_removed | 40,748 | 2,465,479 | 60.51× | 29.04–134.24× | 150/33 |
| observed_overlapped | inclusive | — | 792,958 | — | — | 0/3794 |
| observed_overlapped | replay_removed | — | 607,101 | — | — | 0/644 |
| observed_overlapped | duplicate_removed | — | 669,713 | — | — | 0/3446 |
| observed_overlapped | both_removed | — | 611,929 | — | — | 0/638 |

## Reading boundary

Of **13,956** Pass 4 local intervals, **4,933** are observed-isolated and **9,023** have at least one retained cross-session same-exact-reset interval overlap. This is a real topology sensitivity split, not a filter policy. The same replay/duplicate conditions remain visible within each topology row.

## Files

- `interval_topology_classification.csv` — every local interval and its retained-overlap count.
- `topology_sensitivity_ladder.csv` — every stratum × topology × contamination view.
- `comparison_topology_sensitivity.csv` and `comparison_topology_bands.svg` — all comparisons and deterministic cluster bands.
