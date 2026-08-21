# SPEC — Project Neuter

Normative technical identity. Authority below SIC.md and direct evidence.

## What this is

A forensic investigation of OpenAI Codex usage-limit, quota-accounting, reset,
and telemetry behavior across retained historical local evidence from two
installations (desktop, laptop).

**Mission:** determine WHAT changed — not prove limits were cut, not prove
they were not.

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

## Analytical targets

- tokens per session; usage through time; quota burn (Δpercent → tokens)
- reset cycles and window semantics per limit structure, per reset trajectory
- primary vs secondary semantics established from evidence
- model/version/plan overlays; candidate regime boundaries and change points
- desktop vs laptop comparison comes later, per lane at a time

## Raw vs derived

`evidence/` is raw. `outputs/` is derived. Derived state is regenerable from
raw; never the reverse.
