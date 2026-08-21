# Project Neuter — Pass 8 Contamination Sensitivity Ladder

## What this adds

Pass 4 published an inclusive view and a combined replay/duplicate-filtered view. This pass decomposes that binary sensitivity into four visible calculations: **inclusive**, **replay-run sessions removed only**, **exact duplicate events removed only**, and **both conditions removed**. No view is declared privileged or clean. All values remain workload per locally observed displayed-percent movement, not quota capacity.

## Old/new ratios with 90% session/reset-cluster bands

| comparison | view | old tokens/% | new tokens/% | ratio | 90% band | old/new intervals | old/new clusters |
|---|---|---:|---:|---:|---|---:|---:|
| desktop oldest primary 299 → laptop old primary 300 | inclusive | 14,347 | 483,695 | 33.71× | 26.13–42.55× | 127/3627 | 117/176 |
| desktop oldest primary 299 → laptop old primary 300 | replay_removed | 14,347 | 525,616 | 36.64× | 26.32–49.64× | 127/2037 | 117/128 |
| desktop oldest primary 299 → laptop old primary 300 | duplicate_removed | 14,347 | 483,678 | 33.71× | 26.59–43.41× | 127/3554 | 117/176 |
| desktop oldest primary 299 → laptop old primary 300 | both_removed | 14,347 | 525,616 | 36.64× | 26.57–49.35× | 127/2037 | 117/128 |
| desktop oldest secondary 10079 → laptop old secondary 10080 | inclusive | 40,748 | 2,806,899 | 68.88× | 52.00–87.73× | 150/761 | 135/141 |
| desktop oldest secondary 10079 → laptop old secondary 10080 | replay_removed | 40,748 | 2,903,730 | 71.26× | 47.77–104.93× | 150/416 | 135/103 |
| desktop oldest secondary 10079 → laptop old secondary 10080 | duplicate_removed | 40,748 | 2,789,151 | 68.45× | 52.14–90.69× | 150/712 | 135/141 |
| desktop oldest secondary 10079 → laptop old secondary 10080 | both_removed | 40,748 | 2,903,730 | 71.26× | 48.51–103.06× | 150/416 | 135/103 |
| desktop oldest primary 299 → laptop new primary 10080 | inclusive | 14,347 | 846,246 | 58.98× | 45.74–74.35× | 127/3940 | 117/295 |
| desktop oldest primary 299 → laptop new primary 10080 | replay_removed | 14,347 | 666,126 | 46.43× | 31.02–70.45× | 127/677 | 117/91 |
| desktop oldest primary 299 → laptop new primary 10080 | duplicate_removed | 14,347 | 703,436 | 49.03× | 38.17–62.76× | 127/3543 | 117/292 |
| desktop oldest primary 299 → laptop new primary 10080 | both_removed | 14,347 | 671,488 | 46.80× | 31.84–70.20× | 127/671 | 117/91 |
| desktop oldest secondary 10079 → laptop new primary 10080 | inclusive | 40,748 | 846,246 | 20.77× | 16.19–25.92× | 150/3940 | 135/295 |
| desktop oldest secondary 10079 → laptop new primary 10080 | replay_removed | 40,748 | 666,126 | 16.35× | 10.80–23.11× | 150/677 | 135/91 |
| desktop oldest secondary 10079 → laptop new primary 10080 | duplicate_removed | 40,748 | 703,436 | 17.26× | 13.81–21.95× | 150/3543 | 135/292 |
| desktop oldest secondary 10079 → laptop new primary 10080 | both_removed | 40,748 | 671,488 | 16.48× | 11.27–24.05× | 150/671 | 135/91 |

## Requested desktop-old secondary → laptop-new primary relation

The four numbers below are the answer under each named contamination view. Their spread is itself a measurement of sensitivity, not uncertainty to be hidden.

- **inclusive:** 40,748 → 846,246 tokens/% = **20.77×**; 90% cluster band 16.19–25.92×; 150/3940 intervals.
- **replay_removed:** 40,748 → 666,126 tokens/% = **16.35×**; 90% cluster band 10.80–23.11×; 150/677 intervals.
- **duplicate_removed:** 40,748 → 703,436 tokens/% = **17.26×**; 90% cluster band 13.81–21.95×; 150/3543 intervals.
- **both_removed:** 40,748 → 671,488 tokens/% = **16.48×**; 90% cluster band 11.27–24.05×; 150/671 intervals.

## Interpretation boundary

Removing replay-run exposure drives most of the ladder movement where laptop rows are heavily replay-exposed; removing only exact duplicate events measures a different, narrower signal. The ladder quantifies filter dependence without adopting any filter as truth. It cannot establish that the two roles, windows, plans, or server-side scopes are equivalent, and therefore cannot translate any ratio into a subscription entitlement change.

## Files

- `interval_contamination_classification.csv` — every Pass 4 local interval with neither/replay-only/duplicate-only/both class.
- `strata_sensitivity_ladder.csv` — all observed strata under all four views.
- `comparison_sensitivity_ladder.csv` + `comparison_sensitivity_bands.svg` — old/new comparisons and deterministic 1,000-resample cluster bands.
