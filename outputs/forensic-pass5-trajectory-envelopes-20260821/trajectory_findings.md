# Project Neuter — Pass 5 Trajectory Envelopes and Comparison Bands

## What this pass adds

Pass 4 measured all local exact-reset/session movement. Pass 5 groups those intervals into **exact-reset candidate trajectory envelopes** and resamples at the session/reset fragment level. This avoids pretending thousands of adjacent interval rows are independent observations. Exact reset is still not assumed to establish account scope or unique server-side identity; overlap remains on every row.

- Exact-reset candidate envelopes: **1,015**
- Full observed 0→100 envelopes: **3**
- Bootstrap: 1,000 deterministic cluster resamples per comparison/view; 5th–95th percentile ratio band.

## Exact-reset envelope inventory

| lane | limit | plan | role/window | envelopes | full 0→100 | replay-exposed envelopes | overlap-free envelopes |
|---|---|---|---|---:|---:|---:|---:|
| desktop | codex | null/missing | primary/300m | 40 | 0 | 2 | 0 |
| desktop | codex | null/missing | secondary/10080m | 8 | 0 | 1 | 0 |
| desktop | codex | plus | primary/300m | 4 | 0 | 3 | 0 |
| desktop | codex | plus | secondary/10080m | 3 | 0 | 2 | 0 |
| desktop | codex | team | primary/300m | 6 | 0 | 3 | 0 |
| desktop | codex | team | secondary/10080m | 1 | 0 | 1 | 1 |
| desktop | null/missing | null/missing | primary/299m | 117 | 0 | 0 | 0 |
| desktop | null/missing | null/missing | primary/300m | 350 | 0 | 5 | 0 |
| desktop | null/missing | null/missing | secondary/10079m | 134 | 0 | 0 | 0 |
| desktop | null/missing | null/missing | secondary/10080m | 265 | 0 | 3 | 0 |
| laptop | codex | free | primary/43200m | 1 | 0 | 0 | 1 |
| laptop | codex | plus | primary/10080m | 5 | 0 | 1 | 0 |
| laptop | codex | prolite | primary/300m | 54 | 3 | 12 | 0 |
| laptop | codex | prolite | primary/10080m | 16 | 0 | 15 | 0 |
| laptop | codex | prolite | secondary/10080m | 11 | 0 | 4 | 0 |

## Cross-regime cluster-resampled ratios

| comparison | view | old tpp | new tpp | point ratio | 90% cluster band | old/new clusters | boundary |
|---|---|---:|---:|---:|---:|---:|---|
| desktop primary 299 → laptop old primary 300 | inclusive | 14,347 | 483,695 | 33.71× | 28.28–40.09× | 117/176 | near-window; identifiers/scope differ |
| desktop primary 299 → laptop old primary 300 | filtered | 14,347 | 525,616 | 36.64× | 29.91–44.51× | 117/128 | near-window; identifiers/scope differ |
| desktop secondary 10079 → laptop old secondary 10080 | inclusive | 40,748 | 2,806,899 | 68.88× | 57.73–81.85× | 135/141 | near-week; identifiers/scope differ |
| desktop secondary 10079 → laptop old secondary 10080 | filtered | 40,748 | 2,903,730 | 71.26× | 53.60–91.07× | 135/103 | near-week; identifiers/scope differ |
| desktop primary 299 → laptop new primary 10080 | inclusive | 14,347 | 846,246 | 58.98× | 47.84–71.52× | 117/295 | pre/post topology; windows and identifiers differ |
| desktop primary 299 → laptop new primary 10080 | filtered | 14,347 | 671,488 | 46.80× | 35.05–63.91× | 117/91 | pre/post topology; windows and identifiers differ |
| desktop secondary 10079 → laptop new primary 10080 | inclusive | 40,748 | 846,246 | 20.77× | 17.24–25.08× | 135/295 | role/scope equivalence not established |
| desktop secondary 10079 → laptop new primary 10080 | filtered | 40,748 | 671,488 | 16.48× | 12.40–21.72× | 135/91 | role/scope equivalence not established |

## Full observed spans

Pass 4 found three full observed 0→100 laptop primary-300 fragments. Pass 5 maps their exact reset epochs into candidate envelopes, all with no replay/duplicate flag but with 19 nominal overlap pairs / max concurrency 3. `local interval workload` is the actual sum inside the exact-reset envelope; `slope ×100` is separately shown because multi-session envelope Δ% can exceed 100. Neither is silently renamed subscription capacity.

| reset epoch | tokens per displayed % | local interval workload | slope ×100 | sessions | overlap / concurrency |
|---:|---:|---:|---:|---:|---|
| 1781224672 | 1,031,303 | 110,349,400 | 103,130,280 | 2 | 19 / 3 |
| 1783219990 | 524,772 | 116,499,433 | 52,477,222 | 4 | 19 / 3 |
| 1783227801 | 241,626 | 103,415,725 | 24,162,553 | 13 | 19 / 3 |

## Current defensible numerical statement

Across requested desktop-old/laptop-new comparisons, the inclusive and replay/duplicate-filtered ratios remain large after cluster resampling. The band quantifies sampling/fragment heterogeneity; it does not remove the recorded role, window, label, overlap, or server-scope differences. The numerical evidence supports materially different **workload per displayed percentage movement**. It does not by itself identify nominal subscription entitlement.

## Files

- `trajectory_envelopes.csv` — every exact-reset candidate envelope.
- `comparison_bootstrap_bands.csv` — point estimates and 90% clustered bands.
- `comparison_ratio_bands.svg` — visual band plot.
