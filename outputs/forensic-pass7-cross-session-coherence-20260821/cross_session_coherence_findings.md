# Project Neuter — Pass 7 Cross-Session Exact-Reset Coherence

## Question

Pass 6 established that exact reset candidates can be observed in overlapping session fragments. This pass asks a narrower, measurable question: when different sessions report the same exact reset near one another in time, are the client-visible displayed percentages equal, close, or divergent? The measurement is descriptive client telemetry, not a claim that the sessions share a server-side counter.

## Measurement contract

- Every retained role observation from the two Pass 1 derived ledgers is keyed by lane + nominal metadata + role + window + **exact reset**.
- A pair contains observations from different sessions under that key and within 1, 5, 30, or 60 seconds. The complete 5-second pair population is preserved in `coherence_pairs_5s.jsonl`.
- `inclusive` includes all such pairs. `filtered` removes only pairs exposed by an existing replay-run session inventory or an exact duplicate event signature, matching Pass 4's named sensitivity conditions. It does not call the remainder clean.

## Five-second cross-session coherence by observed stratum

| lane | limit | plan | role/window | view | pairs | same % | within 1% | within 5% | median | p10–p90 | replay exposed | duplicate exposed |
|---|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| desktop | codex | null/missing | primary/300m | inclusive | 1,055 | 84.7% | 98.7% | 100.0% | 0.000 | 0.000–1.000 | 0 | 0 |
| desktop | codex | null/missing | primary/300m | filtered | 1,055 | 84.7% | 98.7% | 100.0% | 0.000 | 0.000–1.000 | 0 | 0 |
| desktop | codex | null/missing | secondary/10080m | inclusive | 1,036 | 93.9% | 100.0% | 100.0% | 0.000 | 0.000–0.000 | 0 | 0 |
| desktop | codex | null/missing | secondary/10080m | filtered | 1,036 | 93.9% | 100.0% | 100.0% | 0.000 | 0.000–0.000 | 0 | 0 |
| desktop | codex | plus | primary/300m | inclusive | 342 | 52.3% | 56.4% | 64.3% | 0.000 | 0.000–27.000 | 342 | 4 |
| desktop | codex | plus | primary/300m | filtered | 0 | 0.0% | 0.0% | 0.0% | — | —–— | 342 | 4 |
| desktop | codex | plus | secondary/10080m | inclusive | 410 | 52.7% | 61.2% | 82.2% | 0.000 | 0.000–8.000 | 410 | 9 |
| desktop | codex | plus | secondary/10080m | filtered | 0 | 0.0% | 0.0% | 0.0% | — | —–— | 410 | 9 |
| desktop | codex | team | primary/300m | inclusive | 873 | 91.0% | 92.1% | 93.0% | 0.000 | 0.000–0.000 | 856 | 0 |
| desktop | codex | team | primary/300m | filtered | 17 | 0.0% | 58.8% | 100.0% | 1.000 | 1.000–5.000 | 856 | 0 |
| desktop | codex | team | secondary/10080m | inclusive | 873 | 92.1% | 93.0% | 97.6% | 0.000 | 0.000–0.000 | 856 | 0 |
| desktop | codex | team | secondary/10080m | filtered | 17 | 58.8% | 100.0% | 100.0% | 0.000 | 0.000–1.000 | 856 | 0 |
| desktop | codex_bengalfox | null/missing | primary/300m | inclusive | 4 | 100.0% | 100.0% | 100.0% | 0.000 | 0.000–0.000 | 0 | 0 |
| desktop | codex_bengalfox | null/missing | primary/300m | filtered | 4 | 100.0% | 100.0% | 100.0% | 0.000 | 0.000–0.000 | 0 | 0 |
| desktop | codex_bengalfox | null/missing | secondary/10080m | inclusive | 4 | 100.0% | 100.0% | 100.0% | 0.000 | 0.000–0.000 | 0 | 0 |
| desktop | codex_bengalfox | null/missing | secondary/10080m | filtered | 4 | 100.0% | 100.0% | 100.0% | 0.000 | 0.000–0.000 | 0 | 0 |
| desktop | null/missing | null/missing | primary/300m | inclusive | 2,339 | 88.3% | 98.7% | 100.0% | 0.000 | 0.000–1.000 | 0 | 0 |
| desktop | null/missing | null/missing | primary/300m | filtered | 2,339 | 88.3% | 98.7% | 100.0% | 0.000 | 0.000–1.000 | 0 | 0 |
| desktop | null/missing | null/missing | secondary/10080m | inclusive | 2,273 | 96.2% | 100.0% | 100.0% | 0.000 | 0.000–0.000 | 0 | 0 |
| desktop | null/missing | null/missing | secondary/10080m | filtered | 2,273 | 96.2% | 100.0% | 100.0% | 0.000 | 0.000–0.000 | 0 | 0 |
| laptop | codex | plus | primary/10080m | inclusive | 1,163 | 71.2% | 89.3% | 100.0% | 0.000 | 0.000–2.000 | 983 | 55 |
| laptop | codex | plus | primary/10080m | filtered | 180 | 85.0% | 100.0% | 100.0% | 0.000 | 0.000–1.000 | 983 | 55 |
| laptop | codex | prolite | primary/300m | inclusive | 191,873 | 21.4% | 24.7% | 32.9% | 9.000 | 0.000–32.000 | 188,962 | 8,298 |
| laptop | codex | prolite | primary/300m | filtered | 2,911 | 55.0% | 77.6% | 87.3% | 0.000 | 0.000–7.000 | 188,962 | 8,298 |
| laptop | codex | prolite | primary/10080m | inclusive | 70,844 | 31.2% | 46.8% | 66.1% | 2.000 | 0.000–21.000 | 68,160 | 3,470 |
| laptop | codex | prolite | primary/10080m | filtered | 2,638 | 87.2% | 99.5% | 99.9% | 0.000 | 0.000–1.000 | 68,160 | 3,470 |
| laptop | codex | prolite | secondary/10080m | inclusive | 270,565 | 19.8% | 36.4% | 70.0% | 3.000 | 0.000–12.000 | 267,595 | 8,308 |
| laptop | codex | prolite | secondary/10080m | filtered | 2,970 | 79.0% | 88.6% | 96.6% | 0.000 | 0.000–2.000 | 267,595 | 8,308 |
| laptop | codex_bengalfox | prolite | primary/10080m | inclusive | 94 | 100.0% | 100.0% | 100.0% | 0.000 | 0.000–0.000 | 94 | 0 |
| laptop | codex_bengalfox | prolite | primary/10080m | filtered | 0 | 0.0% | 0.0% | 0.0% | — | —–— | 94 | 0 |

## Reading the result

The audit contains **543,748** five-second cross-session observation pairs across **1,794** exact-reset candidates with two or more sessions. Exact displayed-percent agreement is positive evidence that multiple sessions can expose the same visible snapshot. Divergence is positive evidence that sharing an exact reset value does not force client-visible percentage equality. Neither pattern, alone or together, identifies server accounting scope, request execution, or subscription capacity.

The inclusive/filtered difference measures only the contribution of the two named contamination signals. It must be read beside Pass 6 fragment overlap and Pass 5 envelope bands; no automatic replay exclusion is adopted here.

## Files

- `coherence_summary.csv` — four time tolerances × inclusive/filtered distributions per observed stratum.
- `coherence_pairs_5s.jsonl` — complete audit population for the principal five-second calculation.
- `exact_reset_multisession_topology.csv` — every exact-reset candidate with multiple retained sessions.
- `coherence_abs_difference_5s.svg` — inclusive and filtered percent-difference histograms.
