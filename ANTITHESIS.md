# ANTITHESIS — Project Neuter

What this project must NOT become. Negative space / accumulated immunity.
Failures below are things this project has already learned to refuse or has
proven it must refuse.

## No predetermined conclusion (either direction)

Do not begin from "Codex limits were secretly cut." **Equally, do not begin
from "Codex limits were fine."** The mission is to measure the system and
report what the evidence supports. A result that supports the suspicion and a
result that kills it are both valid outcomes. Absence of proof of a cut is not
proof of no cut — and absence of proof of no cut is not proof of a cut.

## Investigation doctrine (binding)

```
RAW EVIDENCE → deterministic tool → persisted derived artifact → verification → interpretation
```

No quantitative or structural finding may originate solely from model context.
Model context proposes hypotheses, requests measurements, interprets persisted
reports, flags missing measurements — it is never the canonical analytical
substrate. Generated prose never outranks implementation or evidence.

## Verifier self-consistency ≠ semantic validity

A verifier PASS means the mechanical gate held: counts reconcile, hashes match,
rows are well-formed, arithmetic recomputes. It does NOT mean the estimator's
analytical assumptions were correct. Pass 3's verifier passed while its
identity model bridged distinct reset trajectories. Mechanical checks inherit
the assumptions they are built on; assumptions must be tested separately.

## Nominal limiter tuple ≠ proven trajectory identity

`(limit_id, plan_type, role, window_minutes)` is a nominal accounting identity,
not a proven trajectory. The laptop evidence contains up to four concurrent
reset trajectories under one such tuple. Any estimator that accumulates tokens
keyed only on the nominal tuple can bridge trajectory A's tokens onto
trajectory B's percent movement. Reset-epoch identity must be part of the
analytical identity until evidence proves otherwise.

## Replayed/restamped telemetry ≠ live accounting movement

Some token_count sequences in the corpus are byte-identical replays of earlier
sessions' events with new timestamps. Summing them as live usage double-counts
and corrupts burn math. Every estimator must have a deterministic replay/stale
handling rule, and every exclusion must persist a reason.

## Raw tokens/% ≠ nominal entitlement by default

Tokens consumed per percent-point of a client-reported counter measures what
the client observed. It does not, by itself, measure the server-side nominal
quota denominator. Same-duration comparisons across scope-inequivalent
counters are workload evidence, not entitlement evidence.

## Same-reset racing ≠ universal account-scope proof

Concurrent observation of one reset trajectory (same-reset 74↔75 oscillation)
proves concurrent observation. It does not prove all snapshots sharing the
nominal tuple belong to that one trajectory. Scope claims need trajectory
inventory evidence, not oscillation anecdotes.

## Fixed bucket bucketing ≠ tolerance clustering

`int(reset // 120)` is two-minute Unix-time bucketing. Reset values seconds
apart fall into different buckets across epoch boundaries, and dense or
sliding trajectories (bengalfox; the 300-min window) make naive single-linkage
clustering merge genuinely distinct trajectories. Reset semantics must be
derived from the evidence's actual reset-epoch structure, not assumed from a
convenient constant.

## No full-corpus-in-RAM

Never load a whole JSONL file or the corpus into memory. Stream one file at a
time, one record at a time. Evidence is ~3 GB / ~630k lines.

## No agent proliferation

Four dense agents is the boundary: SessionReconstructor, Accounting, Regime,
Verifier. New capability becomes a method, not an agent, unless evidence
proves the boundary wrong.

## No repeated reparsing

Once `outputs/<run-id>/` holds compact derived state, later analysis and
visualization must use it instead of rereading raw evidence.

## No assumed semantics

Do not decide what "primary"/"secondary", "account-wide"/"per-stream", or
desktop/laptop regime labels mean before the data speaks. Reset epochs,
windows, percents, and observation structure establish meaning.

## No summing cumulative token snapshots incorrectly

`total_token_usage` is a cumulative-per-session snapshot in most records;
summing snapshots double-counts. Per-event deltas must use `last_token_usage`
or snapshot differencing where valid, and burn calculations must pair percent
deltas with usage deltas explicitly.

## No silent drops/fallbacks

Every unparseable line, failed join, replay exclusion, and skipped record is
counted and reported with a reason. Never silently skip data.

## No statistics that misstate their own definition

Quantile helpers must implement the statistic their label claims. A
nearest-rank value labeled "median" misstates the sample. Distributions must
carry n and their definition; point claims must carry their quantization
error.

## No visualization before the analytical substrate works

Build the trustworthy machine-readable outputs first. Visuals come after the
derived state is verifiable.

## No infrastructure work replacing investigation

Docs, frameworks, and harness polish must not delay actual evidence analysis.
The repo is a living codebase, but the investigation is the mission.

## No publication that hides uncertainty

Public-facing surfaces must carry provisional status, unresolved questions,
and superseded-finding history. Never present unresolved findings as
established. Never sanitize a document into claiming more than the evidence
supports.
