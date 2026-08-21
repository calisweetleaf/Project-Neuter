# Project Neuter Memory

> This contains the memory of the project, not agent memories. This is the
> project/codebase's memory.

## Memory Explained

Within this file are the project's raw detailed memories.

This file is not optimized for easy reading and should not be rewritten into a
clean narrative. It exists to preserve details, explanations, decisions,
relationships, discoveries, abandoned directions, implementation history,
investigative developments, and context that would otherwise be lost between
sessions.

`CONTEXT.md` serves as the traversable index into this file and should normally
be queried/read first.

`AGENTS.md` defines how operators navigate `CONTEXT.md`, `MEMORY.md`, and the
rest of the repository.

Memory is organized chronologically by day.

Do not treat this file as current runtime truth:
- `STATE.md` owns current truth.
- `SPEC.md` owns normative project identity.
- `ANTITHESIS.md` owns negative space / rejected directions.
- `CONTEXT.md` owns relational navigation.
- `NOTEPAD.md` owns active working cognition.
- `MEMORY.md` remembers how the project became what it is.

Do not aggressively summarize old memories. Detail that looks redundant today
may explain a contradiction six sessions later.

---

# August 20, 2026: Investigation Begins

## August 20, 2026 — Project Neuter Opened

**Decision:**  
Open a formal SSDS/SIC investigation into possible changes in OpenAI Codex
usage limits, quota accounting, reset behavior, and related telemetry.

The case was initialized as:

`SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY`

Working/project name:

`Project Neuter`

**Rationale:**  
Multiple Codex users were reporting materially worse effective usage limits.
The operator independently observed behavior that appeared inconsistent with
the historical Codex usage regime.

The operator possesses unusually deep historical local evidence because Codex
CLI installations on two separate devices were modified early in their
lifetimes to retain local logs, sessions, telemetry/state, and history rather
than allowing normal cleanup/rotation behavior to remove useful historical
material.

This means the investigation does not need to rely only on screenshots,
recollection, Reddit reports, or present-day measurements. There is potentially
enough retained local state to reconstruct changes over time.

The investigation is not defined as "prove OpenAI reduced the limits."

The actual mission is:

> Determine what changed.

Possible outcomes include quota-denominator changes, accounting changes,
rate-limit regime changes, reset-semantic changes, model-dependent charging,
client/display changes, temporary capacity shaping, telemetry-schema changes,
or evidence that some suspected changes did not occur.

**Alternatives considered:**
- Rely only on current user reports — rejected because historical local evidence exists.
- Compare a handful of screenshots manually — rejected because structured historical records exist.
- Begin with the conclusion that limits were secretly reduced — rejected because it contaminates the investigation.
- Manually read months of rollout JSONL — rejected because the volume requires tooling.

**Consequences:**
- Investigation must preserve source provenance.
- Claims must distinguish OBSERVED, DERIVED, and HYPOTHESIS.
- Contradictory evidence must remain visible.
- Raw evidence becomes more authoritative than narrative recollection.
- Tooling must be capable of reconstructing historical accounting behavior instead of merely searching text.

**Related:**
- `SIC.md`
- `analysis/contradiction_log.md`
- `analysis/scenarios.md`
- `sources/source_matrix.md`
- `collection_gaps.md`

---

## August 20, 2026 — Two-Lane Historical Evidence Model

**Decision:**  
Organize the primary local evidence into two provenance lanes:

`evidence/artifacts/desktop/`

and

`evidence/artifacts/laptop/`

**Rationale:**  
The two devices represent different portions of Codex history.

The desktop installation is the older lineage and is intended to provide access
to the earlier Codex regime, including the period around Codex 5.3 and the
pre-current-limit era.

The laptop contains later/current usage history spanning the period in which
the operator experienced and observed the modern rate-limit regime.

The lane names describe physical provenance, not analytical conclusions.

Do not encode:

`desktop = unlimited`

or

`laptop = neutered`

as axioms.

Exact historical regimes must be reconstructed from timestamps, versions,
rollout metadata, rate-limit events, and other evidence.

The operator specifically considers the 5.3-era installation/history important
because that era represents the last period remembered as genuinely unlimited
Codex usage. This is an investigative hypothesis/anchor, not a substitute for
evidence.

**Primary evidence surfaces per device:**

`history.jsonl`
- Raw chronological prompt/history spine.
- Contains session identity sufficient to associate history with deeper records.
- Useful for temporal navigation but does not itself contain the full
  accounting substrate.

`session_index.jsonl`
- Traversal/identity layer.
- Makes session history easier to associate with named/indexed sessions.
- Must be preserved independently from history rather than treated as
  redundant metadata.

`rollout/session JSONL`
- Rich execution record.
- Expected/observed to contain substantially deeper model, event, token,
  rate-limit, session, and runtime information.
- This is the principal forensic substrate for accounting reconstruction.

**Important lesson:**  
Neither `history.jsonl` nor `session_index.jsonl` is enough by itself.

The useful traversal is approximately:

`history -> session identity -> session/index metadata -> rollout/event stream`

**Consequences:**
- Every normalized record must retain its source lane.
- Cross-device comparisons must never erase provenance.
- Session joins are a first-class forensic concern.
- Unresolved joins must be reported rather than silently dropped.

**Related:**
- `evidence/artifacts/desktop/`
- `evidence/artifacts/laptop/`
- `evidence/hashes.sha256`

---

## August 20, 2026 — Moonshine Forensics Pattern Reused

**Decision:**  
Reuse the architectural philosophy of the earlier `distill-the-flow` /
Operation Moonshine token-forensics tooling rather than constructing a large
collection of tiny forensic utilities.

**Rationale:**  
Moonshine worked well because its agents owned complete analytical questions.

The relevant lesson was not its dataset-specific token logic.

The reusable lesson was:

> A capability does not automatically deserve an agent.

Moonshine used a small number of dense agents with:
- substantial internal responsibility,
- shared context,
- deterministic artifacts,
- parallelizable analytical surfaces,
- and a final verifier.

The first proposed Project Neuter tooling design had too many small surfaces:
timeline tool, manifest tool, schema tool, quota tool, version tool, session
graph tool, contradiction tool, etc.

That approach was rejected as software-engineering tax.

**Final Project Neuter forensic agent set:**

`EvidenceGraphAgent`

Owns evidence intake/reconstruction:
- hashing
- JSONL discovery
- schema discovery
- source classification
- session resolution
- provenance
- linkage coverage
- traversable normalized evidence state

`AccountingAgent`

Owns the accounting question:
- token accounting
- cached-input accounting
- output/reasoning usage
- context windows
- quota/rate-limit structures
- percentages
- reset behavior
- credits
- plans/limit IDs
- chronological ledgers
- descriptive burn behavior

`HistoricalDiffAgent`

Owns historical comparison:
- desktop/laptop differences
- schema drift
- regime boundaries
- semantic changes
- candidate change points
- contradictory explanations
- OBSERVED / DERIVED / HYPOTHESIS separation

`VerifierAgent`

Owns the final integrity boundary:
- hashes
- parse accounting
- linkage coverage
- timestamp integrity
- arithmetic
- dropped records
- lane separation
- reproducibility
- claim traceability
- PASS / FAIL

**Alternatives considered:**
- One agent per forensic operation — rejected because it fragments cognition and increases code surface.
- One giant unconstrained investigation agent — rejected because it weakens reproducibility and artifact boundaries.
- Manual forensic analysis — rejected because the evidence volume is too large and would waste operator attention.

**Consequences:**
- Do not create additional agents casually.
- New functionality should normally become a method/capability inside one of the four existing owners.
- Agent proliferation requires evidence that an existing ownership boundary is genuinely wrong.

**Related:**
- `codex_forensics_agents.py`
- historical `token_forensics_agents.py`

---

## August 20, 2026 — Evidence Before Interpretation

**Decision:**  
Project Neuter will preserve an explicit epistemic grammar:

`OBSERVED`

Directly present in source evidence.

`DERIVED`

Computed or reconstructed from observed evidence.

`HYPOTHESIS`

An explanation that may account for observations but has not been established.

**Rationale:**  
The investigation is politically/product-sensitive and began because of a
strong suspicion that Codex limits had materially worsened.

That makes confirmation bias a direct threat to the work.

The correct response is not to weaken hypotheses or avoid pursuing suspicious
patterns. The correct response is to pursue them aggressively while preserving
their evidentiary class.

The project should be capable of saying either:

> The data supports the suspected change.

or

> The data does not support the suspected change.

without restructuring its methodology.

**Consequences:**
- `HistoricalDiffAgent` must not encode the desired conclusion.
- `analysis/contradiction_log.md` is a core investigative surface.
- Alternative explanations stay alive until evidence kills them.
- Public claims should ultimately be traceable to specific source artifacts.
- "Could be this, could be that" is not an endpoint. Competing explanations are
  expected to be progressively eliminated through evidence.

**Related:**
- `analysis/contradiction_log.md`
- `analysis/scenarios.md`
- `codex_forensics_agents.py`

---

## August 20, 2026 — Project Neuter Becomes Its Own Living Workspace

**Decision:**  
Project Neuter should become a dedicated project workspace rather than remain
permanently embedded inside the reusable `somnus-intelligent-workspace` skill.

The reusable workspace/skill remains investigation infrastructure.

Project Neuter is an investigation instance.

**Rationale:**  
A reusable skill should not accumulate every active case, hundreds of
megabytes of evidence, project-specific state, analysis, tooling, and historical
memory.

Each significant investigation should be able to become its own organism with
its own local project skill and persistent state.

Target operational shape:

`project-neuter/`

with a local skill/invocation such as:

`$project-neuter`

The skill should load the project rather than become the project.

**Consequences:**
- Project-local state can grow without contaminating global investigation
  infrastructure.
- Future agents can enter directly through the Project Neuter environment.
- Project-specific doctrine lives with the project.
- Global SIC machinery remains reusable.

**Status:**  
Architectural decision established. Final movement/layout may still be in
progress.

---

## August 20, 2026 — Somnus Accelerate Applied as Execution Philosophy

**Decision:**  
Use the Somnus Accelerate methodology for Project Neuter rather than treating
the investigation as a sequence of isolated agent sessions.

**Rationale:**  
Somnus-C demonstrated that a repository can become easier to operate as work
accumulates if each successful pass reduces ambiguity for the next one.

The important mechanism is not simply "more agents."

Acceleration comes from accumulated constrained state:

- authority
- persistent memory
- current state
- negative space
- topology
- evidence
- generated artifacts
- mechanical validation
- imperative handoff
- structured recurrence

Each completed operation should increase useful repository state faster than it
increases ambiguity.

The agent entering later should not reconstruct what an earlier agent already
proved.

**Project-wide persistent surfaces standardized around:**

`AGENTS.md`
- runtime navigation / state-transition grammar

`SPEC.md`
- normative project identity

`STATE.md`
- runtime truth

`ANTITHESIS.md`
- negative space, rejected directions, accumulated immunity

`MEMORY.md`
- detailed chronological project memory

`CONTEXT.md`
- relational index into project memory and architecture

`NOTEPAD.md`
- active external working memory for the current operator/model

`filetree.md`
- current repository topology

The codebase itself is treated as a living organism.

These files are not primarily written for the human operator.

They exist so the repository can preserve and expose enough of its own state
that future operators do not repeatedly start from zero.

**Important distinction concerning `NOTEPAD.md`:**

`NOTEPAD.md` is not an interpretability mechanism for the operator.

It is not a request to expose hidden chain-of-thought.

It is an editable external cognition surface where an active model/operator can
store working hypotheses, observations, questions, dead ends, pointers,
intermediate reasoning summaries, and next moves so cognition can persist
outside a single transient context window.

When material in `NOTEPAD.md` becomes durable:
- runtime truth migrates to `STATE.md`
- learned knowledge migrates to `MEMORY.md`
- relational understanding migrates to `CONTEXT.md`
- normative identity migrates to `SPEC.md`
- negative-space knowledge migrates to `ANTITHESIS.md`

**Consequences:**
- Project state belongs to the repository, not to one chat/session/model.
- Handoffs should reduce rediscovery.
- Agents should consume persisted state from previous work.
- Every completed pass should make the next pass narrower and more informed.

---

## August 20, 2026 — AGENTS.md Role Clarified

**Decision:**  
Treat `AGENTS.md` as substantially more than an instruction file.

Approximate intended composition:

- 25% project-specific doctrine/rules
- 25% environment/runtime specifics
- 50% navigation/orchestration/state-transition behavior

**Rationale:**  
A project agent does not merely need rules.

It needs to know:
- where it has entered,
- what currently matters,
- which files have which semantic roles,
- what authority wins,
- how to recover state,
- how to move,
- how to validate,
- how to persist what changed,
- and how to leave the repository navigable for the next operator.

`AGENTS.md` therefore acts partially like a project-local state machine.

It defines legal transitions through the living repository without attempting
to precompute the entire future.

This is tied directly to Golden Path doctrine.

The project does not know the final sequence of work in advance.

It must know how to derive the next justified action from the current validated
state.

**Related:**
- `AGENTS.md`
- `STATE.md`
- `ANTITHESIS.md`
- `NOTEPAD.md`
- `CONTEXT.md`
- `MEMORY.md`
- `filetree.md`

---

# Current Raw Memory Frontier

At the end of this initial memory bootstrap:

- the SIC case exists;
- desktop and laptop evidence lanes are defined;
- the three primary historical evidence surfaces are understood;
- the four-agent forensic architecture exists in code;
- real evidence archives have been assembled for both devices;
- the project is transitioning toward its own dedicated workspace;
- Somnus Accelerate principles are being retrofitted into the investigation;
- `AGENTS.md` is being standardized as the project runtime/navigation surface;
- full forensic execution has not yet produced the final investigative conclusion.

Do not infer from this memory that any allegation against OpenAI has been
established.

The project exists specifically to determine what the retained evidence proves.
---

# August 20, 2026 — First Laptop Forensic Run Complete

## Schema Discovery From Real Evidence

**Decision:** Calibrate tooling to the actual retained schemas instead of
heuristic guessing.

**Observed schemas:**
- `history.jsonl` = `{session_id, ts (epoch), text}` on both lanes.
- `session_index.jsonl` = `{id, thread_name, updated_at}` on both lanes.
- rollout files = `{timestamp (ISO), type, payload}`; `payload.type` is the
  event discriminator (`session_meta`, `token_count`, `response_item`,
  `function_call`, `event_msg`, etc.).
- `token_count` carries `info` (`total_token_usage`, `last_token_usage`,
  `model_context_window`; may be null in the 2025 desktop era) and
  `rate_limits` (primary/secondary with `used_percent`, `window_minutes`,
  `resets_in_seconds` in 2025 or `resets_at` later; `limit_id`, `limit_name`,
  `credits`, `plan_type`, `rate_limit_reached_type`).
- Session UUID is embedded in rollout filenames.

**Consequences:**
- `tools/codex_forensics.py` replaces `codex_forensics_agents.py` as the active
  runner: streaming (one record at a time), stdlib only, one lane per run.
- The four-agent boundary kept per taste: SessionReconstructorAgent,
  AccountingAgent, RegimeAgent, VerifierAgent.

## August 20, 2026 — Laptop Run Results (laptop-20260820-221938)

**Run stats:** 451 rollout files, 375,889 lines, 69,489 token_count events,
446 sessions with accounting, 468 sessions reconstructed, 4,743 distinct
rate-limit observations, 2 dropped lines (both genuinely corrupt: null-byte
padding, invalid control char — persisted in parse_issues.jsonl). Verifier
PASS on all checks. Duration ~18s streaming.

**Key OBSERVED findings:**
- primary=300min/secondary=10080min (prolite, limit_id=codex):
  2026-05-27 → 2026-07-12.
- primary=10080min/secondary=null (prolite, limit_id=codex):
  2026-07-12 → end of lane. Window regime change at 2026-07-12T19:15:48Z.
- plan_type=free with primary=43200min/secondary=null: brief 2026-07-07 window.
- plan_type=plus from 2026-08-10.
- limit_id=codex_bengalfox + limit_name=GPT-5.3-Codex-Spark:
  2026-07-03 → 2026-08-06 (3,184 obs). Same name seen on desktop 2026-02-26+.
- context windows: 258400 dominant; 353400 appears (July), 121600 early.
- 180 anomalies: 133 normal window resets, 47 unexplained mid-window percent
  drops with unchanged resets_at, 1 null-secondary structure observation.

**DERIVED quota burn (tokens per 1% used_percent, from last_token_usage sums):**
- prolite/300min: mean 469k, median 436k.
- prolite/10080min: mean 819k, median 563k.
- plus/10080min: mean 386k, median 421k.
- free/43200min: mean 33k.
Caveat: mid-window percent oscillation (parallel sub-agent interleaving)
pollutes some burn rows; boundary-anchored comparison still pending.

**Status:** These are OBSERVED/DERIVED findings, not conclusions. Desktop lane
run and cross-lane comparison are the next pass.

## August 20, 2026 — Tooling Pitfalls Fixed

- mktime-based ISO parsing was off by an hour (local DST); switched to
  calendar.timegm (UTC interpretation).
- Out-of-order cross-file interleaving created false percent-drop anomalies and
  polluted burn cycles; guard restarts tracking on backwards timestamps.
- Rate-limit dedup fingerprint initially dropped resets_in_seconds-era
  observations; normalized both reset representations to resets_at.
- sqlite session_accounting column mismatch (17 vs 18) fixed.
- parse_issues.jsonl added: every dropped line persists its reason.

---

# August 20, 2026 — Pass 2: Accounting Semantics Hardening (laptop)

## Oscillation resolved: interleaved parallel-turn streams

- token_count payloads carry NO identity field. Scope carrier is
  `thread_goal_updated.turnId` (and `task_started.turn_id` / `turn_context.turn_id`).
- 24 laptop files contain multiple turn streams; within-turn pct/total streams
  are near-monotonic. Residual in-turn regressions: 13 in the heaviest file.
- Root cause: parallel agent turns writing cumulative snapshots into one file.
  NOT evidence of accounting manipulation.
- turn_context shows multi_agent_version v1/v2 with mixed models per file
  (e.g. spark + 5.5 + 5.4 concurrently).

## Duplicate/stale inventory (pass-2)

- exact duplicate signatures: 715 (785 extra rows), clustered in Aug 7 / Jul 14-15
  / Aug 5 files.
- repeated cumulative states (consecutive, same file): 2,608.
- counter regressions: 13; percent regressions: 115.
- All excluded from burn; each rejection recorded with reason.

## Usage semantics (empirical)

- total_token_usage: cumulative snapshot per accounting stream (sum(last) ≈
  max(total) per session, ratio 1.00).
- last_token_usage: per-request increment.
- 3 sessions show cumulative regressions = the interleaved multi-turn files.
- Scope: total is scoped BELOW the whole visible session in multi-turn files.

## used_percent quantization

- Strictly integer 0-100 in 100% of observations. dpct=1 intervals carry large
  relative error; report distributions, not point estimates.

## Burn validity (pass-2)

- Per-stream estimator (turn-scoped): 6,994 valid primary / 797 valid secondary
  intervals; 102 cycle-boundary rejections.
- Envelope estimator reported separately (not evidence-backed).

## July 12 transition

- First 10080-primary: 2026-07-12T19:15:48.528Z; last 300-primary:
  2026-07-12T20:32:24.953Z (+76.6 min). 7 files straddle; flips at identical
  wall-clock moments → corpus-wide server-side change, not session artifact.
- Evidence gap 2026-07-15..07-20 (operator idle).

## Reset semantics (structural, OBSERVED)

- OLD primary 300: 143 resets, 41 reused >100x — account-level 5h rolling.
- OLD secondary 10080: 63 resets, thousands of uses each — account-level weekly.
- NEW primary 10080: 1730 raw resets → ~81 clusters (120s tolerance); shared
  weekly boundaries with jitter; Aug 5-6 shows per-stream resets ~2min apart.
  Scope is below whole account (per-stream).
- Implication: old weekly secondary and new weekly primary are NOT scope-
  equivalent. Same-duration comparison is workload-composition evidence, not
  entitlement evidence.

## Same-duration burn (per-stream, prolite, no-spark)

- OLD 10080 secondary: median 1.95M tokens/pct (n=717).
- NEW 10080 primary: median 0.82M tokens/pct (n=3155).
- Envelope estimator: old median 7.3M (n=68), new median 7.6M (n=98) — similar,
  but low-n and not evidence-backed.

## Capacity (DERIVED, if-defensible)

- old weekly secondary: ~173M effective 100% window.
- new weekly primary: ~119M effective 100% window.
- Both heavily distribution-dependent; treat as ballpark only.

## Plan chronology vs operator anchors

- prolite: 2026-05-27 → 2026-08-07 (~2.4 months; anchor said ~2 months — close).
- free: 1 hour on 2026-07-07.
- plus: 2026-08-10 → end. Consistent with anchor (Plus typical).
- Spark/Bengalfox: 3,184 events, kept as separate stratum, excluded from
  general burn.

## Harness amplification before/after

- tokens/session: median 3.75M → 11.6M (3.1x); fresh input: 286k → 490k (1.7x);
  cached: 5.3M → 11.0M (2.1x); events/session: 37 → 94 (2.5x); duration median
  similar. Workload materially increased after the boundary.
- Caveat: plan changed prolite→plus on Aug 10 confounds the after-window.

## Tooling

- `tools/pass2_harden_accounting.py` — consumes Pass 1 outputs; emits
  `outputs/pass2-final/` (hardening_report.json, valid_primary_intervals.jsonl,
  valid_secondary_intervals.jsonl, rejected_intervals.jsonl,
  oscillation_analysis.json).
- Pass 1 run `laptop-20260820-221938` untouched.

---

# August 20, 2026 — Pass 3: Laptop Methodology FROZEN

## Scope-semantics correction (supersedes Pass 2 claim)

- Pass 2 said new 10080-primary was "per-stream weekly". That was WRONG.
- Pass 3 evidence: new-primary resets are shared across files, models, and
  multi_agent modes. The Aug 5-6 "per-stream resets ~2min apart" were the
  bengalfox named-limit stratum (1695 resets, uses 10-173 each), not the
  codex weekly counter. codex-only new-primary has just 35 raw resets /
  12 clusters.
- Correct scope: BOTH weekly counters are account-wide; the client observes
  them concurrently from multiple streams. Same-second pct oscillation
  (74<->75) at a fixed reset = concurrent multi-stream reads, not independent
  entitlements.
- Burn estimator: envelope (running max per identity). 300-min sliding window
  envelope is upper-bound-biased (aging absorbed as stale) — flagged in
  limitations; weekly fixed-boundary windows are defensible.

## Final counts (outputs/laptop-final/)

- events 69,489; valid burn intervals 2,649; rejected 819 (every row has
  file/session/span/window-identity/reason); duplicates: 715 signatures /
  785 rows / 2,608 repeated cumulative / 13 counter regressions / 115 pct
  regressions.
- Burn identities (n / aggregate slope):
  - prolite primary 300: 1,617 / 1.087M tok/pct (sliding; biased)
  - prolite primary 10080: 570 / 7.846M
  - prolite secondary 10080 (old weekly): 319 / 8.180M
  - plus primary 10080: 109 / 1.325M
  - free primary 43200: 34 / 31.9k
- Capacity term = aggregate (weighted) slope = sum(tokens)/sum(dpct).
  NOT a harmonic mean. Pass 2 terminology corrected everywhere.

## Harness (Pro Lite only, no Spark, active-day windows)

- +/-7 active days: before 59 sessions (tokens/session median 6.45M, fresh
  291k, cached 6.15M, events 59, duration 2127s, cache_ratio 1.0), after 129
  sessions (tokens 13.2M, fresh 562k, cached 12.4M, events 98, duration 900s,
  cache_ratio 1.0). Workload ~2x per session after the boundary within the
  same plan period.
- +/-3 active days: before 33 sessions (tokens 25.6M median) vs after 43
  (tokens 14.6M) — the immediate pre-boundary days were themselves heavy.
- Interpretation: harness amplification is SUPPORTED at the +/-7 scale and
  ambiguous at +/-3; the effective-limit change cannot be attributed purely
  to workload, nor purely to accounting, from laptop evidence alone.

## Migration finalization

- first new 10080-primary: 2026-07-12T19:15:48Z; last old 300-primary:
  2026-07-12T20:32:24Z; overlap ~77 min across 7 straddling files.
  172 files old-only, 212 new-only. NOT instantaneous.

## Frozen-state declaration

- Canonical laptop run: outputs/laptop-final/ (14 artifacts + analysis.db).
- Verifier PASS. Methodology is FROZEN and approved to apply unchanged to
  desktop, with the bengalfox/named-limit stratum handling and the envelope
  estimator as-is.
- Known limitations recorded in run_summary.limitations.

---

# August 20, 2026 — Power-Off Checkpoint / Hard Handoff

**Decision:** Create an internal restart packet before physical power-off.

**Packet:** `handoff/2026-08-20-laptop-freeze/`
- HANDOFF.md — operational context, accepted/superseded findings, corrections
- ARTIFACT_MANIFEST.md — canonical laptop artifacts with SHA-256 + sizes
- METHODOLOGY_FREEZE.md — frozen estimator/interval rules + script hashes
- RESUME.md — fresh-instance read order + desktop command + change conditions
- CHECKPOINT.json — machine-readable checkpoint

**Recorded corrections (navigation-level, operator-directed):**
- Harness amplification exists broadly but does NOT temporally coincide with
  the identified limit-cut window. The ±3 active-day comparison does not
  support claiming harness amplification caused the limit-cut event.
- Limit-cut mechanism remains UNRESOLVED; must not be explained away by the
  broad harness trend.
- (Already established in Pass 3, re-recorded here): Pass 2 per-stream
  superseded; weekly counter account-wide with concurrent observation;
  Bengalfox separate stratum; July 12 = migration not instantaneous flip;
  Pro Lite slopes ~8.180M/~7.846M do not establish large quota reduction.

**Integrity at freeze:** SQLite integrity_check ok; all JSON/JSONL parse
clean; no journal/WAL/SHM; no active Project Neuter writes; two Dolphin
windows only. AGENTS.md/STATE.md/NOTEPAD.md updated consistently.

**Next after resume:** operator review → parameterize frozen tool with
`--lane` → `python tools/codex_forensics.py --lane desktop` →
`python tools/pass3_finalize_laptop.py --lane desktop --run-id desktop-final`.

---

# August 21, 2026 — External Audit + Independent Reproduction → Freeze Revoked

## August 21, 2026 — Orientation of a Fresh Instance

**Decision:** A fresh agent instance oriented from the living codebase before
any analysis, per the resume protocol. Orientation verified: handoff packet
present and internally coherent; frozen script hashes matched CHECKPOINT.json;
canonical artifacts present with matching SHA-256; desktop evidence present
but no desktop outputs; filetree.md stale (missing laptop-final, pass2-final,
pass3 tool, handoff/); SIC.md frozen at bootstrap posture.

**Observation (then not yet decisive):** `tools/pass3_finalize_laptop.py`
hardcodes the laptop lane (`load_turn_timelines` path), `PASS1_RUN`, `JUL12`,
and static scope/chronology statistics. The Pass 1 tool is lane-generic; the
frozen Pass 3 tool is not.

## August 21, 2026 — External Audit Received (operator-directed)

**External review claims (summary):**
1. Reset trajectories differ beneath the same nominal limiter identity —
   three concrete cases cited (Case 1: 100%→0% reset change 608 ms apart;
   Case 2: two reset targets inside one rollout at the same millisecond
   window; Case 3: concurrent plain-codex trajectories around 2026-08-07).
2. Duplicate handling: is_dup skips ALL members of a duplicate group
   (~97,997,375 last_usage tokens excluded, not just extra copies).
3. Reset "clusters" are fixed 120s Unix-time buckets, not tolerance clusters;
   boundary-straddling jitter pairs exist.
4. `raw_reset_values=63` for old-secondary is the combined plain+bengalfox
   count — scope statistic contaminated.
5. Envelope estimator keyed only on the nominal tuple can bridge distinct
   reset trajectories.
6. Harness medians use nearest-rank, not conventional median; 2.05x (±7)
   recomputes to ~1.83x.

## August 21, 2026 — Independent Reproduction (this session)

**Method:** read-only; derived ledger
(`outputs/laptop-20260820-221938/accounting_events.jsonl`),
canonical outputs, and targeted raw rollout reads. No tool modified, no run
executed, no artifact written.

**Case 1 — REPRODUCED EXACTLY.** `019f88fe` line 465:
2026-07-22T08:46:24.190Z used=100 reset=1785293636 (Jul 29 02:53:56Z);
`019f88da` line 704: 2026-07-22T08:46:24.798Z used=0 reset=1785314763
(Jul 29 08:46:03Z). Same tuple, reset delta ~5h52m.

**Case 2 — REPRODUCED, WITH THE MECHANISM.** `019f87de` rollout at
03:28:32.181–.185Z carries reset 1785189540 (Jul 27 21:59) at pct 1→3→10,
then reset 1785293636 at pct 9 — same file, same millisecond window. The
decisive detail: the first segment's token_count values (29936, 40250, 42918,
...) are byte-identical to session `019f818e`'s 2026-07-20 events at real
timestamps — a replayed/restamped sequence, not live dual-counter observation.
This makes DELAYED_OR_REPLAYED_SNAPSHOT the strongest classification for
Case 2, and weakens the account-wide-concurrency reading generally.

**Case 3 — REPRODUCED.** Plain codex trajectories with reset Aug 9 18:14Z
(6,882+ obs, file 019fdc15) and Aug 14 01:14Z (5,534+434+1 obs, file
019fdc10) concurrent at 2026-08-07T11:51–11:57Z, both prolite/primary/10080.
New trajectory first appears at 08-07T01:14Z with pct 0 — consistent with
restart-anchored weekly windows.

**Trajectory inventory (new, corpus-wide):** plain codex/prolite/primary/10080
= 28 distinct raw reset epochs in 11 120s-buckets, up to 4 concurrent
trajectories at one wall-clock moment. Old-secondary = 23 epochs / 14 buckets.

**Duplicate audit — REPRODUCED EXACTLY.** 715 signatures, 785 extra rows,
1,500 total rows; last_usage sums 186,779,071 all / 88,781,696 one-rep /
97,997,375 extra. Reset-jitter subclass: 113 groups / 242 rows / 129 extra.

**Reset-cluster audit — CONFIRMED.** 9 adjacent reset pairs ≤2s apart
straddle 120s bucket boundaries. Fixed bucketing ≠ tolerance clustering; and
single-linkage tolerance would itself be unsafe for dense bengalfox/sliding
trajectories. Evidence requires exact reset-epoch identity with session-level
jitter pairing.

**Bengalfox contamination — CONFIRMED.** Pro Lite secondary/10080: plain
24,684 obs / 23 epochs; bengalfox 40 obs / 40 epochs; combined 24,724 / 63.
`raw_reset_values=63` is the combined count. Burn identities themselves are
not contaminated (limit_id in tuple), but the scope narrative statistic is.
Also: scope_semantics bengalfox clusters (69, 10–173 uses) do not recompute
from the ledger (73, 5–161) — stale stat from an earlier counting rule.

**Envelope bridging — CONFIRMED QUANTITATIVELY.** 235/570 new-primary valid
intervals accumulate tokens from 2+ distinct reset epochs (192 multi-file);
14/319 old-secondary intervals likewise. Example: span
2026-07-12T19:25:32→19:28:28Z accumulates 17,226,181 tokens at reset
1784487920 and 39,468 at 1784487921, closing against one pct movement.

**Harness median — REPRODUCED.** `dist()` uses nearest-rank
(`round(0.5*(n-1))`). ±7: 6,452,557→13,218,893 (near-rank) vs
7,206,803.5→13,218,893 (conventional) = 1.834x vs 2.049x. ±3 conventional:
23,659,113.5 → 14,613,005. Qualitative conclusion survives: amplification
exists, does not coincide with July 12.

## August 21, 2026 — Freeze Revoked (operator decision)

**Decision:** The Pass 3 scientific freeze no longer governs analysis. The
freeze's PIPELINE virtues (streaming, artifact discipline, no silent drops,
mechanical verifier) remain respected. The freeze's ANALYTICAL content
(account-wide scope narrative, envelope estimator on the nominal tuple,
63-reset inventory, 8.180M/7.846M headline, nearest-rank harness medians) is
superseded as published.

**Classification of the headline comparison:** CONTAMINATED as published.
Neither value is certifiable as a clean single-trajectory aggregate slope.
No quota-cut and no no-cut conclusion is warranted from laptop alone.

**Desktop gate:** desktop must NOT begin until the methodology revision
(trajectory-identity-aware burn) is designed and operator-reviewed.

**Preserved WHY for each change:**
- per-stream → account-wide (Pass 3): same-reset oscillation + shared reset
  clusters. Then account-wide → trajectory-identity-insufficient (audit):
  concurrent distinct reset epochs + replay evidence show the nominal tuple
  does not isolate trajectories; oscillation proves concurrency, not unity.
- harmonic mean → aggregate slope (Pass 3): mathematical misnomer.
- envelope estimator accepted → disputed (audit): 235 bridging intervals.
- 63-reset scope stat: combined plain+bengalfox count, misattributed.
- 2.05x harness ratio: nearest-rank artifact; conventional median 1.83x.
