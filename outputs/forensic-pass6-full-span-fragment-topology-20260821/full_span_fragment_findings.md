# Project Neuter — Pass 6 Full-Span Fragment Topology

## Question

Pass 4 found three individual monotonic 0→100 displayed-percent fragments. Pass 5 showed that each exact reset envelope may include other session fragments. This pass traces those fragments directly to quantify the parallelism rather than treating an envelope aggregate as a subscription capacity.

## Exact-reset fragment summaries

| reset | fragments | overlap pairs | max concurrent | core 0→100 workload | parallel fragment workload | parallel/core | all non-replay/non-duplicate |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1781224672 | 2 | 1 | 2 | 106,541,768 | 3,807,632 | 0.04× | True |
| 1783219990 | 4 | 4 | 3 | 53,877,488 | 62,621,945 | 1.16× | True |
| 1783227801 | 13 | 52 | 8 | 57,658,564 | 45,757,161 | 0.79× | True |

## What this establishes

Each core 0→100 observation is a real measured local fragment. It is not enough to identify a unique global capacity: the same exact reset is concurrently observed across additional sessions, with substantial additional measured workload. This is direct topology evidence for why core-fragment workload, exact-reset envelope workload, and account entitlement must remain distinct columns. No replay/duplicate filter triggered on these fragments; the remaining issue is parallel observation/scope, not an absence of numerical work.

## Files

- `fragment_traces.csv` — every same-reset session fragment.
- `full_span_topology_summary.csv` — concurrency and parallel-workload measurements.
- `full_span_fragments.svg` — Gantt-like temporal trace.
