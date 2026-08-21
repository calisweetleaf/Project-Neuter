# SPEC — Project Neuter

Normative technical identity. Authority below SIC.md and direct evidence.

## What this is

A forensic investigation of OpenAI Codex usage-limit, quota-accounting, reset,
and telemetry behavior across retained historical local evidence from two
installations (desktop, laptop).

**Mission:** determine WHAT changed — not prove limits were cut, not prove
they were not.

**Operating maxim:** *Stone-cold facts. Evidence before narrative.* This is
neither an accusation nor a defense brief; public rendering follows the
evidence chain rather than an anticipated conclusion.

## Investigative objective (current)

Reconstruct sessions, chronology, versions, models, context windows, token
usage (input/cached/fresh-derived/output/reasoning/total), per-session usage,
rate-limit structures (primary/secondary, window_minutes, used_percent,
resets, limit IDs/names), credits/plan metadata, and changes to all of the
above over time.

The research question deliberately distinguishes five things:

- **Nominal quota** — the server-side entitlement a limit counter represents
  (tokens per window). Not directly observable from client telemetry alone.
- **Effective usable work** — what the operator could actually accomplish
  per window (sessions, tokens, output) under whatever limits applied.
- **Accounting semantics** — how server-side work maps onto client-reported
  counters (scope: account / stream / named stratum; reset anchoring;
  replay/staleness behavior).
- **Telemetry behavior** — the client-visible reporting surface itself:
  quantization, reset jitter, snapshot semantics, replay/restamp artifacts.
- **Harness workload** — how much work the operator's tooling attempted
  (parallel turns, session size, model mix), independent of limits.

Central unresolved question: what server-side accounting semantics map
model/harness work onto reported usage percentages, and did effective or
nominal entitlement materially change?

## Evidence model

- `evidence/artifacts/<lane>/history.jsonl` — chronological prompt spine (`session_id, ts, text`).
- `evidence/artifacts/<lane>/session_index.jsonl` — `id, thread_name, updated_at`.
- `evidence/artifacts/<lane>/sessions/**/rollout-*.jsonl` — rich event stream;
  `token_count` events carry `total_token_usage`, `last_token_usage`,
  `model_context_window`, and `rate_limits` (primary/secondary, credits,
  plan_type, limit_id/name). Schema differs by era.

Raw evidence is immutable. Derived analysis never writes into `evidence/`.

## Architecture

Four dense agents over a streaming pipeline (per lane):

1. **SessionReconstructorAgent** — parses history + session_index + rollout
   session_meta events; emits session records and file manifest.
2. **AccountingAgent** — streams rollout token_count events; emits per-event
   usage rows, per-session aggregates, rate-limit observations, window
   summaries, quota-burn (Δtokens vs Δpercent) where valid.
3. **RegimeAgent** — temporal analysis: accounting-structure change points,
   schema drift, window changes, plan/model/version regimes.
4. **VerifierAgent** — mechanical gate: parse/drop accounting, event/session
   consistency, lane integrity, arithmetic spot checks. PASS/FAIL.

New capability becomes a method inside an existing agent unless evidence
proves the boundary wrong.

### Analytical identity — under revision (2026-08-21)

Pass 3 keyed burn accumulation on the nominal limiter tuple
`(limit_id, plan_type, role, window_minutes)`. The external audit +
independent reproduction showed this tuple does not isolate a single reset
trajectory: multiple concurrent reset epochs exist beneath one tuple, and
intervals bridge them. The normative requirement is now:

- Burn accumulation must be keyed by **reset-trajectory identity**, with
  reset-epoch-exact matching (session-level jitter pairing for ±1–2s jitter)
  until evidence proves the nominal tuple sufficient.
- Estimators must carry a deterministic **replay/restamp exclusion rule** —
  byte-identical usage sequences from earlier sessions are not live movement.
- Reset-boundary detection must derive from the evidence's reset-epoch
  structure, not from fixed bucket constants (`// 120`).

The laptop-hardcoded aspects of `tools/pass3_finalize_laptop.py` (lane path,
PASS1_RUN, JUL12, static scope/chronology stats) are laptop historical
reporting, not analytical semantics, and must be separated before any lane
generalization.

## Invariants

- Stream JSONL one file at a time, one record at a time. Never load a whole
  corpus file into RAM.
- One lane per run (`--lane laptop` | `--lane desktop`).
- Every run writes to `outputs/<run-id>/`. Nothing in repo root, nothing in
  evidence.
- No silent drops: every unparseable line is counted and recorded with reason.
- No assumed semantics: primary/secondary, lane meanings, scope, and plan
  labels are derived from evidence.

## Outputs contract (`outputs/<run-id>/`)

- `run_summary.json` — machine-readable summary (counts, versions, plans,
  windows, regimes, anomalies, verifier status).
- `sessions.jsonl` — reconstructed sessions (queryable, chronological).
- `accounting_events.jsonl` — per-event token/rate-limit rows.
- `session_accounting.json` — per-session usage aggregates.
- `rate_limits.jsonl` — rate-limit observations.
- `windows.json` — window/percent/burn analysis.
- `regimes.json` — regime/change-point results.
- `anomalies.json` — anomalies and contradictions.
- `verification.json` — verifier verdict + checks.
- `sqlite: analysis.db` — compact persistent datastore mirroring the above.

A future visualization tool must be able to work from this directory alone.

## Evidence-to-human casebook contract

The investigation's next product surface is a public, deterministic casebook
and/or visualization layer built from completed **derived** outputs. Its job is
to make the evidence concrete to a human without converting uncertainty into a
quota-cut narrative.

- It may consume `outputs/<run-id>/` artifacts, their manifests, and public
  project state/docs; it must not consume or reproduce raw rollout bodies from
  `evidence/artifacts/laptop/**` or `evidence/artifacts/desktop/**`.
- Every rendered observation must name its source output and artifact path.
- Every rendered statement must retain one of: `OBSERVED`, `DERIVED`,
  `HYPOTHESIS`, `SUPERSEDED`, or `UNRESOLVED`.
- The initial human views should make chronology, concrete regime tuples,
  per-session workload, reset-trajectory overlap, replay context, and the
  comparison boundary inspectable.
- A view is not an estimator. It must not invent replay exclusions, combine
  trajectories, infer unobserved server semantics, or turn an aggregate slope
  into an entitlement claim.
- The output is public under operator direction. The privacy boundary is only
  the raw desktop/laptop installation trees.

### Current implementation (2026-08-21)

`tools/build_public_casebook.py` is the stdlib-only deterministic renderer.
Its active output is `outputs/casebook-20260821/`:

```text
index.html          self-contained five-view public surface
casebook_data.json  machine-readable source-linked card data
manifest.json       SHA-256 + size of 15 consumed inputs and both outputs
```

The builder enforces the shared card contract rather than relying on prose
discipline: every card carries finding status, source path(s), measurement
name, and interpretation boundary. V1.1 also renders an ordinary-English
finding entry and consumes Case 2's existing derived accounting ledger plus
condensed replay-run record to expose its direct provenance without copying
raw rollout content. It reads no raw evidence and fails loudly when a named
active derived input is absent.

## Analytical targets

- tokens per session; usage through time; quota burn (Δpercent → tokens)
- reset cycles and window semantics per limit structure, per reset trajectory
- primary vs secondary semantics established from evidence
- model/version/plan overlays; candidate regime boundaries and change points
- desktop vs laptop comparison and its human-facing chronology/casebook layer

## Consolidated forensic findings pass (active)

`tools/pass4_forensic_findings.py` is the active cross-lane accounting pass.
It consumes only the immutable Pass 1 derived ledgers and persisted replay-run
inventories, then writes `outputs/forensic-pass4-20260821/`.

Its required output contract is both machine and human:

- regime catalogue and chronology; exact reset-epoch inventory; overlap and
  concurrency topology; locally monotonic movement intervals; every rejection;
- inclusive workload-per-displayed-percent measurement and a separately named,
  evidence-backed replay/duplicate-filtered sensitivity measurement;
- full observed 0→100 displayed-percent candidate rows and explicit
  contamination flags;
- cross-regime numerical comparison table with role/window/scope boundaries;
- `forensic_findings.md` plus timeline and sensitivity plots.

The filtered view is not an entitlement estimator or a claim that remaining
rows are clean. It must state the filter, preserve excluded rows in the audit
layer, and retain unresolved trajectory overlap and server-scope variables.

`tools/pass5_trajectory_envelopes.py` extends this package without rereading
raw evidence. It groups Pass 4 local intervals by exact reset into candidate
envelopes and resamples session/reset clusters 1,000 times for percentile ratio
bands. These are clustered sensitivity bands, not proof of scope equivalence or
entitlement confidence intervals.

`tools/pass6_full_span_fragment_topology.py` traces every locally measured
session fragment sharing the exact reset of each individual Pass 4 full 0→100
fragment. It publishes core-fragment work, parallel-fragment work, temporal
overlap pairs, and maximum observed client concurrency. The test answers
whether a local full span is isolated in retained observations; it does not
convert same-reset co-observation into server-side scope, execution parallelism,
or entitlement. Its follow-on coherence measurement separately quantifies
whether time-near displayed percentages agree or diverge across sessions.

`tools/pass7_cross_session_coherence.py` calculates that coherence for all
same-exact-reset cross-session observation pairs within 1/5/30/60 seconds,
with a complete five-second audit population and the same named replay/duplicate
sensitivity flags as Pass 4. It measures visible snapshot agreement/divergence;
it neither declares a filtered remainder clean nor identifies server scope. Its
successor must decompose workload/% results across the four filter states
(none, replay only, duplicate only, both) rather than treating filtered as a
single privileged answer.

`tools/pass8_contamination_sensitivity.py``tools/pass9_topology_sensitivity.py` adds observed isolated/overlapped topology sensitivity without interpreting isolation as server identity.

 implements that four-view ladder and
cluster bands over every existing comparison. The next distinct sensitivity is
topology exposure: an interval that has no overlapping same-reset session
fragment is only an *isolated retained observation*, never proof of a unique
server trajectory or account scope.

## Raw vs derived / publication boundary## Reset-field interpretation update (Pass 10)

Raw reported reset epoch is an observed client serialization field, not a default trajectory identity. Any later grouping must be measured against remaining-time dynamics and exposed as sensitivity.



`evidence/artifacts/laptop/**` and `evidence/artifacts/desktop/**` are the
immutable raw installation corpora and never become public. `outputs/` is
derived, public under operator direction, and regenerable from raw; never the
reverse. Public screenshots or statements, if introduced later, are a separate
external-context provenance lane—not a substitute for or extension of the raw
telemetry proof chain.

### Pass 11 matched-dynamics rule
Numeric comparisons stratified by reset behavior must emit undefined rows when either side has no matched evidence class; never encode absence as zero.

### Pass 12 partition-sensitivity boundary
When raw-reset-keyed and raw-reset-independent session-continuity constructions yield opposite signs, neither can support an entitlement-direction conclusion absent independently validated trajectory/server scope semantics.

### Pass 13 local-telemetry stopping boundary
Opposite signs under raw-reset and session-continuity partitions forbid an entitlement-direction claim. Local analysis can report the signed matrix; resolution requires external/server evidence or a controlled known-boundary experiment. Operator has deferred that external lane until script-only local coverage is complete.

### Continuity verification
Pass-output presence and state-surface consistency are operational checks only; they never promote a disputed entitlement conclusion.

### Pass 14 visualization gate
After field/tool coverage, deterministic visual synthesis from derived outputs is permitted. It must preserve signed sensitivity and boundaries; it must not ingest screenshots or become a public entitlement claim.

### Handoff continuity
`HANDOFF.md` is the active laptop-move continuity packet. It must preserve the raw boundary and the Pass 13 signed result rather than simplify it into an entitlement claim.

### Git checkpoint rule
A VS Code sync/pull prompt does not establish remote divergence. Check live ancestry; current state is local-ahead only. Commit the public checkpoint then push, never force/rebase/reset.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.

### GitHub transport exception
The complete 243.32 MB Pass 7 pair audit is locally retained but absent from GitHub due its hard 100 MB per-file limit; summary, tool, manifest, and public exception note preserve provenance.
