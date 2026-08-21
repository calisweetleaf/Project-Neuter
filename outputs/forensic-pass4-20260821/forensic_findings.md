# Project Neuter — Pass 4 Consolidated Forensic Findings

## Scope

This pass measures both Pass 1 ledgers without modifying raw evidence. It is a findings package: numerical inclusive and filtered views, topology, workload, and contamination—not an entitlement conclusion.

## Executive findings

- Parsed **207,741** role observations into **25,820** exact reset epochs and **13,956** locally monotonic exact-reset/session movement intervals.
- Preserved **22** fragment breaks/rejections; no row is silently dropped.
- Found **14** observed lane/configuration strata and **23** nominal counter topologies.
- Every slope below is workload per *observed percentage movement*. `×100` is an extrapolation, not a reconstructed entitlement or capacity.
- FILTERED excludes only sessions named by existing replay-run evidence plus exact duplicate events. It is a sensitivity view, not a claim that all remaining rows are clean; overlap and scope remain reported.

## Observed regime configurations and workload

| lane | limit | plan | primary min | secondary min | first observed | last observed | sessions | primary-event workload |
|---|---|---|---:|---:|---|---|---:|---:|
| desktop | null/missing | null/missing | 299 | 10079 | 2025-10-02T03:03:54Z | 2025-10-30T11:19:44Z | 8 | 430,441,194 |
| desktop | null/missing | null/missing | 300 | 10080 | 2025-10-30T23:03:52Z | 2026-02-13T05:25:41Z | 122 | 3,879,973,414 |
| desktop | codex | null/missing | 300 | 10080 | 2026-02-14T03:32:24Z | 2026-03-14T01:28:42Z | 57 | 1,201,251,906 |
| desktop | codex_bengalfox | null/missing | 300 | 10080 | 2026-02-27T06:05:32Z | 2026-03-01T13:33:23Z | 12 | 242,967,585 |
| desktop | codex | team | 300 | 10080 | 2026-03-06T23:04:42Z | 2026-03-10T00:52:20Z | 14 | 106,976,232 |
| desktop | codex | plus | 300 | 10080 | 2026-03-13T23:43:00Z | 2026-05-23T21:32:57Z | 10 | 105,993,284 |
| desktop | codex | prolite | 300 | 10080 | 2026-06-05T04:45:36Z | 2026-06-05T05:27:28Z | 2 | 816,979 |
| desktop | codex | prolite | 10080 | None | 2026-08-05T02:16:35Z | 2026-08-05T02:23:07Z | 1 | 1,307,417 |
| laptop | codex | prolite | 300 | 10080 | 2026-05-27T04:08:28Z | 2026-07-12T20:32:24Z | 179 | 3,256,086,224 |
| laptop | codex_bengalfox | prolite | 300 | 10080 | 2026-07-03T20:32:04Z | 2026-07-03T21:05:52Z | 1 | 6,577,236 |
| laptop | codex | free | 43200 | None | 2026-07-07T07:40:58Z | 2026-07-07T08:40:31Z | 1 | 3,209,150 |
| laptop | codex | prolite | 10080 | None | 2026-07-12T19:15:48Z | 2026-08-07T12:50:14Z | 193 | 5,060,236,326 |
| laptop | codex_bengalfox | prolite | 10080 | None | 2026-08-05T22:02:09Z | 2026-08-07T12:27:15Z | 13 | 429,701,968 |
| laptop | codex | plus | 10080 | None | 2026-08-10T01:28:33Z | 2026-08-13T05:51:11Z | 26 | 159,272,658 |

## Counter topology

| lane | limit | plan | role | window min | exact epochs | overlap pairs | max concurrent |
|---|---|---|---|---:|---:|---:|---:|
| desktop | codex | null/missing | primary | 300 | 69 | 21 | 3 |
| desktop | codex | null/missing | secondary | 10080 | 12 | 8 | 3 |
| desktop | codex | plus | primary | 300 | 8 | 1 | 2 |
| desktop | codex | plus | secondary | 10080 | 5 | 1 | 2 |
| desktop | codex | prolite | primary | 300 | 1 | 0 | 1 |
| desktop | codex | prolite | primary | 10080 | 1 | 0 | 1 |
| desktop | codex | prolite | secondary | 10080 | 1 | 0 | 1 |
| desktop | codex | team | primary | 300 | 7 | 1 | 2 |
| desktop | codex | team | secondary | 10080 | 1 | 0 | 1 |
| desktop | codex_bengalfox | null/missing | primary | 300 | 993 | 103 | 2 |
| desktop | codex_bengalfox | null/missing | secondary | 10080 | 993 | 103 | 2 |
| desktop | null/missing | null/missing | primary | 299 | 3271 | 23093 | 26 |
| desktop | null/missing | null/missing | primary | 300 | 8197 | 35900 | 34 |
| desktop | null/missing | null/missing | secondary | 10079 | 3081 | 154665 | 109 |
| desktop | null/missing | null/missing | secondary | 10080 | 7242 | 833952 | 330 |
| laptop | codex | free | primary | 43200 | 2 | 0 | 1 |
| laptop | codex | plus | primary | 10080 | 7 | 2 | 2 |
| laptop | codex | prolite | primary | 300 | 103 | 19 | 3 |
| laptop | codex | prolite | primary | 10080 | 28 | 33 | 4 |
| laptop | codex | prolite | secondary | 10080 | 23 | 10 | 3 |
| laptop | codex_bengalfox | prolite | primary | 300 | 40 | 0 | 1 |
| laptop | codex_bengalfox | prolite | primary | 10080 | 1695 | 574445 | 658 |
| laptop | codex_bengalfox | prolite | secondary | 10080 | 40 | 0 | 1 |

## Workload per observed percentage movement

`inclusive` keeps every locally monotonic exact-reset/session fragment. `filtered` removes only intervals involving sessions in the persisted replay-run inventory or exact duplicate events. Both retain unresolved scope/trajectory problems; the columns make their sensitivity visible.

| lane | limit | plan | role/window | view | intervals | tokens | Δ% | weighted tokens/% | ×100 extrapolation | p10–p90 | replay exposed | dup exposed | overlap pairs / max concurrent |
|---|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|
| desktop | codex | null/missing | primary/300m | inclusive | 781 | 1,082,013,661 | 1,174 | 921,647 | 92,164,707 | 108,404–3,003,804 | 22 | 10 | 21 / 3 |
| desktop | codex | null/missing | primary/300m | filtered | 759 | 1,030,507,339 | 1,150 | 896,093 | 89,609,334 | 104,406–2,806,831 | 22 | 10 | 21 / 3 |
| desktop | codex | null/missing | secondary/10080m | inclusive | 347 | 1,046,971,175 | 439 | 2,384,900 | 238,490,017 | 178,784–7,354,841 | 10 | 4 | 8 / 3 |
| desktop | codex | null/missing | secondary/10080m | filtered | 337 | 997,295,385 | 429 | 2,324,698 | 232,469,787 | 166,729–7,180,109 | 10 | 4 | 8 / 3 |
| desktop | codex | plus | primary/300m | inclusive | 42 | 82,671,418 | 168 | 492,092 | 49,209,177 | 153,148–1,916,493 | 37 | 2 | 1 / 2 |
| desktop | codex | plus | primary/300m | filtered | 5 | 4,690,884 | 9 | 521,209 | 52,120,933 | 301,972–887,430 | 37 | 2 | 1 / 2 |
| desktop | codex | plus | secondary/10080m | inclusive | 21 | 79,061,573 | 40 | 1,976,539 | 197,653,932 | 689,166–5,100,146 | 19 | 2 | 1 / 2 |
| desktop | codex | plus | secondary/10080m | filtered | 2 | 4,813,535 | 2 | 2,406,768 | 240,676,750 | 1,028,567–3,784,968 | 19 | 2 | 1 / 2 |
| desktop | codex | team | primary/300m | inclusive | 31 | 67,896,038 | 220 | 308,618 | 30,861,835 | 107,624–1,146,250 | 9 | 0 | 1 / 2 |
| desktop | codex | team | primary/300m | filtered | 22 | 47,654,598 | 102 | 467,202 | 46,720,194 | 107,624–1,254,062 | 9 | 0 | 1 / 2 |
| desktop | codex | team | secondary/10080m | inclusive | 31 | 79,377,027 | 80 | 992,213 | 99,221,284 | 386,040–2,452,047 | 10 | 0 | 0 / 1 |
| desktop | codex | team | secondary/10080m | filtered | 21 | 52,449,512 | 38 | 1,380,250 | 138,025,032 | 467,468–2,850,403 | 10 | 0 | 0 / 1 |
| desktop | null/missing | null/missing | primary/299m | inclusive | 127 | 28,967,126 | 2,019 | 14,347 | 1,434,726 | 6,089–87,814 | 0 | 0 | 23,093 / 26 |
| desktop | null/missing | null/missing | primary/299m | filtered | 127 | 28,967,126 | 2,019 | 14,347 | 1,434,726 | 6,089–87,814 | 0 | 0 | 23,093 / 26 |
| desktop | null/missing | null/missing | primary/300m | inclusive | 2,587 | 2,945,482,454 | 5,934 | 496,374 | 49,637,385 | 36,311–2,725,486 | 92 | 10 | 35,900 / 34 |
| desktop | null/missing | null/missing | primary/300m | filtered | 2,495 | 2,846,231,007 | 5,807 | 490,138 | 49,013,794 | 34,138–2,701,298 | 92 | 10 | 35,900 / 34 |
| desktop | null/missing | null/missing | secondary/10079m | inclusive | 150 | 35,817,295 | 879 | 40,748 | 4,074,778 | 17,076–148,037 | 0 | 0 | 154,665 / 109 |
| desktop | null/missing | null/missing | secondary/10079m | filtered | 150 | 35,817,295 | 879 | 40,748 | 4,074,778 | 17,076–148,037 | 0 | 0 | 154,665 / 109 |
| desktop | null/missing | null/missing | secondary/10080m | inclusive | 1,228 | 2,851,601,538 | 2,442 | 1,167,732 | 116,773,200 | 32,508–6,258,682 | 26 | 4 | 833,952 / 330 |
| desktop | null/missing | null/missing | secondary/10080m | filtered | 1,202 | 2,762,389,790 | 2,416 | 1,143,373 | 114,337,326 | 32,470–6,192,566 | 26 | 4 | 833,952 / 330 |
| laptop | codex | free | primary/43200m | inclusive | 33 | 3,034,072 | 91 | 33,341 | 3,334,145 | 19,663–72,894 | 0 | 0 | 0 / 1 |
| laptop | codex | free | primary/43200m | filtered | 33 | 3,034,072 | 91 | 33,341 | 3,334,145 | 19,663–72,894 | 0 | 0 | 0 / 1 |
| laptop | codex | plus | primary/10080m | inclusive | 250 | 148,602,134 | 353 | 420,969 | 42,096,922 | 85,387–1,283,664 | 164 | 6 | 2 / 2 |
| laptop | codex | plus | primary/10080m | filtered | 86 | 68,083,998 | 136 | 500,618 | 50,061,763 | 68,897–1,709,231 | 164 | 6 | 2 / 2 |
| laptop | codex | prolite | primary/300m | inclusive | 3,627 | 2,737,712,822 | 5,660 | 483,695 | 48,369,484 | 101,241–1,346,650 | 1,590 | 73 | 19 / 3 |
| laptop | codex | prolite | primary/300m | filtered | 2,037 | 1,700,892,100 | 3,236 | 525,616 | 52,561,561 | 84,814–1,356,763 | 1,590 | 73 | 19 / 3 |
| laptop | codex | prolite | primary/10080m | inclusive | 3,940 | 4,848,987,164 | 5,730 | 846,246 | 84,624,558 | 91,851–3,286,440 | 3,263 | 397 | 33 / 4 |
| laptop | codex | prolite | primary/10080m | filtered | 671 | 689,618,193 | 1,027 | 671,488 | 67,148,802 | 88,016–2,751,441 | 3,263 | 397 | 33 / 4 |
| laptop | codex | prolite | secondary/10080m | inclusive | 761 | 2,686,202,805 | 957 | 2,806,899 | 280,689,948 | 464,318–7,413,029 | 345 | 49 | 10 / 3 |
| laptop | codex | prolite | secondary/10080m | filtered | 416 | 1,568,014,146 | 540 | 2,903,730 | 290,372,990 | 261,766–7,627,302 | 345 | 49 | 10 / 3 |

## Cross-regime numerical comparisons

These ratios answer the requested old/new question numerically. They are workload-per-observed-percent ratios, with inclusive and replay/duplicate-filtered sensitivity views. They do **not** assert scope, role, plan, or server-side entitlement equivalence.

| comparison | view | old tokens/% | new tokens/% | new/old | old/new intervals | old/new overlap pairs | boundary |
|---|---|---:|---:|---:|---:|---:|---|
| desktop oldest primary 299 → laptop old primary 300 | inclusive | 14,347 | 483,695 | 33.713× | 127/3,627 | 23,093/19 | near-window comparison; identifiers/scope differ |
| desktop oldest primary 299 → laptop old primary 300 | filtered | 14,347 | 525,616 | 36.635× | 127/2,037 | 23,093/19 | near-window comparison; identifiers/scope differ |
| desktop oldest secondary 10079 → laptop old secondary 10080 | inclusive | 40,748 | 2,806,899 | 68.885× | 150/761 | 154,665/10 | near-week comparison; identifiers/scope differ |
| desktop oldest secondary 10079 → laptop old secondary 10080 | filtered | 40,748 | 2,903,730 | 71.261× | 150/416 | 154,665/10 | near-week comparison; identifiers/scope differ |
| desktop oldest primary 299 → laptop new primary 10080 | inclusive | 14,347 | 846,246 | 58.983× | 127/3,940 | 23,093/33 | pre/post topology comparison; windows and identifiers differ |
| desktop oldest primary 299 → laptop new primary 10080 | filtered | 14,347 | 671,488 | 46.803× | 127/671 | 23,093/33 | pre/post topology comparison; windows and identifiers differ |
| desktop oldest secondary 10079 → laptop new primary 10080 | inclusive | 40,748 | 846,246 | 20.768× | 150/3,940 | 154,665/33 | requested old-secondary/new-primary comparison; role/scope equivalence not established |
| desktop oldest secondary 10079 → laptop new primary 10080 | filtered | 40,748 | 671,488 | 16.479× | 150/671 | 154,665/33 | requested old-secondary/new-primary comparison; role/scope equivalence not established |

## Full observed 0→100 candidates

Found **3** session/exact-reset fragments that observed both 0% and 100%. They are full *displayed-percent spans*, not automatically full account windows. Rows tagged replay/duplicate/overlap remain numerically present and visibly contaminated.

| lane | limit | plan | role/window | session | monotonic | replay | duplicate | workload | 100%-span extrapolation | overlap / concurrency |
|---|---|---|---|---|---|---|---|---:|---:|---|
| laptop | codex | prolite | primary/300m | 019eb82b | True | False | False | 106,541,768 | 106,541,768 | 19 / 3 |
| laptop | codex | prolite | primary/300m | 019f2ea5 | True | False | False | 53,877,488 | 53,877,488 | 19 / 3 |
| laptop | codex | prolite | primary/300m | 019f2ea5 | True | False | False | 57,658,564 | 57,658,564 | 19 / 3 |

## Interpretation and exact remaining gaps

1. The inclusive/filtered spread is the first hard sensitivity band for replay/duplicate exposure. It does **not** solve server scope, nor does it prove a remaining interval belongs to one global counter.
2. A nominal label with overlapping exact reset observation windows cannot be used as a unique counter identity. The topology table quantifies this per stratum rather than stopping the calculation.
3. Full observed 0→100 candidates above are quantified but remain labelled by replay/duplicate exposure and nominal overlap. Only a 0→100 row with no unresolved identity/scope ambiguity could support a true effective-window reconstruction.
4. The cross-regime ratios quantify the comparison now; their stated role/window/scope boundaries are the exact gaps preventing conversion into a subscription-entitlement claim.

## Figures

- `regime_timeline.svg` — first/last retained observation, not inferred change instants.
- `workload_per_pct_inclusive.svg`
- `workload_per_pct_filtered.svg`
- `regime_catalog.csv`, `epoch_inventory.csv`, `trajectory_topology.csv`, `strata_comparison.csv`, `cross_regime_comparisons.csv`, `full_span_candidates.csv`, `local_intervals.jsonl`, and `rejected_fragments.jsonl` are the machine/audit layer.
