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

Do not infer from this memory that any conclusion about OpenAI has been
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

---

# August 21, 2026 — Desktop Inherited Pipeline Executed

Operator direction replaced the desktop gate: execute the established pipeline
against desktop without rerunning or changing laptop outputs. The active base
runner was restored to its frozen laptop SHA-256 before continuation. Desktop
base output `outputs/desktop-20260821-124639/` completed with verifier PASS.
The inherited finalizer was parameterized for lane/source-run selection only.

The first `outputs/desktop-final/` run exposed a real historical-schema
compatibility condition: early records have null `limit_id` and `plan_type`.
They are valid observed schema absences, not malformed intervals. The finalizer
verification was changed to retain null identity components explicitly, and
`outputs/desktop-final-v2/` completed with 4,681 valid intervals, 1,407
rejections carrying reasons, and verifier PASS. Laptop outputs were not
rerun or changed. The inherited finalizer's static laptop prose is not desktop
interpretation; desktop regime conclusions must derive from the desktop ledger.

---

# August 21, 2026 — Laptop Trajectory Measurements: Replay Rule Reaches Review Boundary

**Method:** Deterministic tools consumed only the retained Pass 1 compact
ledger (`outputs/laptop-20260820-221938/accounting_events.jsonl`;
SHA-256 `96547057e80f4aa5cd3f92e2da8a689c6485bffb1f43a554f4147c4eb879da58`).
No raw evidence was modified and desktop was not read or run.

1. **Exact-epoch start anchoring:**
   `laptop-trajectory-identity-20260821` found 28 exact plain
   codex/prolite/primary/10080 reset epochs. Seven first appear at the
   observing session's first ledger event; 14/28 appear within 60 seconds;
   others first appear up to 9,936.952 seconds later. This does not establish
   universal restart-anchored reset creation.
2. **Old-secondary overlap:** `laptop-old-secondary-overlap-20260821` found
   23 exact reset epochs, 10 overlapping observation-window pairs, and up to
   3 concurrent epochs. The nominal tuple cannot represent one trajectory.
3. **Replay prototype:** The total-token signature (8 consecutive identical
   `last_usage.total_tokens` snapshots across sessions) finds the known Case 2
   replay; condensation recovers a 25-snapshot Case 2 run. It produces 644
   corpus-wide cross-session structural runs (longest 2,327 snapshots). A
   full-`last_usage` signature misses Case 2, so it cannot serve as the rule.

**Decision implication:** The total-only structural rule is reproducible but
does not itself prove every matched run is non-live accounting movement.
Automatically excluding all 644 runs would be a material analytical policy,
not a fact established by the retained telemetry. The revised burn estimator
therefore remains unimplemented pending operator choice: strict exclusion,
an as-yet-unavailable corroborator, or abstention from laptop burn slopes.
Desktop remains blocked.

**Preserved WHY for each change:**
- per-stream → account-wide (Pass 3): same-reset oscillation + shared reset
  clusters. Then account-wide → trajectory-identity-insufficient (audit):
  concurrent distinct reset epochs + replay evidence show the nominal tuple
  does not isolate trajectories; oscillation proves concurrency, not unity.
- harmonic mean → aggregate slope (Pass 3): mathematical misnomer.
- envelope estimator accepted → disputed (audit): 235 bridging intervals.
- 63-reset scope stat: combined plain+bengalfox count, misattributed.
- 2.05x harness ratio: nearest-rank artifact; conventional median 1.83x.

# August 21, 2026 — Desktop Pipeline Completion + Historical Regime Constraint

Desktop inherited-pipeline execution is now complete without changing either raw
lane or rerunning laptop artifacts. The base compact ledger is
`outputs/desktop-20260821-124639/`. Pass 3 finalizer v2 was mechanically PASS
but its lane-generalized context loader had an indentation defect that reached
only two files. `outputs/desktop-final-v3-context-fixed/` is the replacement:
it loads all 222 desktop rollouts with `turn_context`, retains 4,681 valid and
1,407 explicitly rejected intervals, and passes its verifier plus JSON/JSONL
and SQLite integrity checks. Static inherited Pass 3 prose remains
non-authoritative for desktop interpretation.

The full Pass 2 diagnostic was then run as
`outputs/desktop-pass2-v2-rejections-explicit/`. It has 3,801 primary and
1,429 secondary intervals; its 131 cycle/zero-token rejections are preserved
as explicit reasoned rows (129/2), rather than existing only as counters. Its
pre-existing scope/capacity claims are superseded and are not desktop findings.

`outputs/desktop-regime-characterization-20260821/` derives the actual desktop
chronology from the compact ledger: the earliest observed regime is
`(limit_id=null, plan_type=null, primary_window=299, secondary_window=10079)`,
from 2025-10-02T03:03:54.815Z through 2025-10-30T11:19:44.507Z, 3,428 rows and
8 sessions. It has 310 primary and 154 secondary integer-normalized reset
epochs with 3,664/2,706 overlapping pairs and max 27/39 concurrent epochs.
Existing replay context contains 31 condensed sequences (longest 387 matched
snapshots). Therefore this earliest old desktop regime is historically real but
not a clean counter-identity baseline for numerical entitlement/burn claims.
The justified next task is structural cross-lane chronology comparison only;
no automatic replay exclusion or aggregate-slope entitlement conclusion.

# August 21, 2026 — Structural Cross-Lane Comparison Complete

`outputs/cross-lane-structural-20260821/` compares only persisted desktop and
laptop derived artifacts (validated JSON plus SHA/size manifest). It establishes
that the desktop corpus directly retains an older 299/10079 dual-window regime
before laptop evidence begins. It deliberately performs no raw reread, replay
exclusion, burn recalculation, nominal-equivalence assertion, or entitlement
claim. The earliest desktop candidate is structurally non-clean (heavy reset
trajectory overlap, null limit/plan fields, replay context); laptop trajectory
identity is independently unresolved. The project has reached a genuine
operator decision surface: authorize a trajectory-identity/replay-admissibility
methodology for numerical comparison, or retain the current structural finding
as the defensible stopping point.

# August 21, 2026 — Desktop Historical Measurement Completeness Repair

The first direct desktop regime report summarized reset values and candidate
session workload but did not itself persist the exact raw reset tuples or
per-session workload rows, and Counter serialization omitted zero decreases.
This was repaired without changing methodology or raw evidence.

`outputs/desktop-regime-characterization-v3-tuples-workloads/` is now the
active direct desktop report. It contains 6,352 exact raw limit/reset tuple
rows (3,271 primary and 3,081 secondary) mapped to their integer-normalized
trajectory epochs, plus eight individual session-workload rows. Counter
movement uses an explicit three-way schema: primary 1,462 increases, 0
decreases, 1,656 unchanged; secondary 973 increases, 0 decreases, 2,301
unchanged. Its manifest verifies every derived artifact.

`outputs/cross-lane-structural-v3-complete-desktop/` is the corresponding
active structural comparison, linked to the v3 report. Older intermediate
reports remain retained for provenance and are not overwritten.

# August 21, 2026 — Public Investigation Boundary + Casebook Direction

**Operator correction:** Project Neuter is public-facing. The methods,
derived outputs, state surfaces, chronology, findings, and future human-facing
casebook are intended for public use. The only non-public boundary is the
actual retained raw installation content under
`evidence/artifacts/laptop/**` and `evidence/artifacts/desktop/**`. Do not copy
raw rollout bodies into any public report, visualization, screenshot annotation,
or external release.

**Next product direction:** do not begin another hardening/consolidation pass
and do not optimize toward either a quota-cut or a no-cut conclusion. Build a
deterministic evidence-to-human casebook/visualization layer over completed
derived outputs. It should make concrete chronology, regime tuples,
per-session workload, reset-trajectory overlap, replay/restamp context, and
unresolved accounting semantics visible with direct source-artifact links and
finding-status labels.

**External public context:** screenshots of public Tibo/OpenAI statements or
operator tweets are useful as a separate public context/provenance lane. They
may establish what was publicly stated or observed on a date; they do not
establish client telemetry semantics and must remain separate from the local
empirical proof chain. They are not required to start the derived-output
casebook. The case has no accusation/rebuttal posture: stone-cold facts,
evidence before narrative.

# August 21, 2026 — Thick Cross-Model Casebook Transition Prepared

A wholly different model can now take the public casebook phase without relying
on conversational context. The transition packet is
`handoff/2026-08-21-public-casebook-transition/HANDOFF.md`; its adjacent
`CHECKPOINT.json` contains machine-readable active output paths, raw-boundary
paths, verifier anchors, structural-comparison status, and active-tool SHA-256
values.

The packet locks the next deliverable to a source-linked public
evidence-to-human casebook and explicitly prevents task substitution into a new
estimator, replay policy, laptop rerun, raw-evidence operation, or quota-cut
claim. It contains the exact desktop-old and laptop-new structural findings,
output topology, tool hazards, validation state, public/context policy, and
required initial human views. It supplements the repository state machine; it
does not replace AGENTS/STATUS/STATE/NOTEPAD/filetree/CONTEXT/MEMORY.

# August 21, 2026 — Public Casebook v1 Built

The locked casebook deliverable was built and validated in one pass.

- Builder: `tools/build_public_casebook.py` — stdlib-only, deterministic,
  fails loud. It consumes exactly the 13 named active artifacts from
  CHECKPOINT.json (verified by hash before entry) plus public state surfaces,
  and reads no raw evidence.
- Product: `outputs/casebook-20260821/` with `index.html` (self-contained
  static page, no JS/third-party deps), `casebook_data.json` (machine-
  readable extract backing every rendered card), `manifest.json` (SHA-256 +
  size of all inputs consumed and outputs produced).
- Views: 1 chronology/regime map (8 desktop regimes chronological + July-12
  laptop topology transition card); 2 concrete work view (8 earliest-regime
  session workload rows, workload ≠ entitlement boundary stated);
  3 counter topology view (nominal tuple → exact reset epoch → trajectory
  chain; old-secondary overlap 10 pairs / max 3 concurrent / 23 epochs;
  codex nominal anchoring table; desktop candidate 310/154 epochs with
  3,664/2,706 overlap pairs); 4 replay/restamp view (laptop 644 runs /
  longest 2,327; desktop 31 / 387; Case 2 provenance named; structural-only
  label enforced); 5 finding-status/boundary view (NOT_PERFORMED /
  NOT_ESTABLISHED, why-list, verification anchors, superseded-material
  warning including the contaminated 8.180M vs 7.846M headline).
- Rendering contract is code-enforced: every card = finding status + source
  paths + measurement/tool name + interpretation boundary via one shared
  `card()` renderer.
- Validation: rerun determinism (byte-identical), JSON parse of both JSON
  outputs, balanced section/table markup, zero `evidence/artifacts` strings
  in HTML (raw boundary held), lane counts equal CHECKPOINT.json values
  (69,489 / 4,743 / 58,161 / 4,681 valid / 1,407 rejected, PASS), key claim
  probes found in rendered text.
- One defect found and fixed during build: laptop token_count initially fell
  back to `rollout_files_with_token_count` (446) because parse_stats nests
  under `parse_stats.rollout`; corrected to `accounting.token_count_events`
  (69,489) after checking run_summary structure.

# August 21, 2026 — Casebook v1 Transition Verified

After landing, the live state-machine phase was reconciled to **PUBLIC CASEBOOK
V1 BUILT / OPERATOR REVIEW ACTIVE** in AGENTS, STATUS, STATE, and NOTEPAD.
No casebook rendering or source measurement was changed during this check.

Independent direct checks passed: all six checkpointed tool SHA-256 values
match the live files; the checkpoint parses; the builder compiles; and every
one of the then-current 13 `manifest.json` input hashes and both
generated-output hashes and sizes matches disk. The static public page has no
raw laptop/desktop artifact paths. Correction: it intentionally contains a
reference to the disputed historical laptop estimator; the check established
only that no new estimator or replay-exclusion policy was introduced. It
retains the intentional boundary sentence that it makes neither a quota-cut nor
a no-cut claim. The next action is operator review of `index.html`, not a
rebuild or further methodology work.

# August 21, 2026 — Public Casebook v1.1 Review Corrections

Operator review identified bounded presentation and provenance defects, not a
reason to reopen the investigation. V1.1 corrects only that set:

- Section 2 now closes its workload paragraph before provenance details.
- All absent telemetry identifiers render as `null / missing`, with an
  explanation that this is absent retained-field data, not a literal `None`.
- Chronology wording now says **observed rate-limit configurations**; it does
  not promote first/last observations into regime-change instants.
- The public framing has an ordinary-English `What this investigation found`
  entry before forensic measurements: not a single clean counter; multiple
  observed configurations, overlapping trajectories, and replay/restamp;
  numerical old-vs-new entitlement comparison unsupported and previous
  numerical estimate withdrawn; structural complexity established.
- Case 2 now names its direct existing derived sources:
  `outputs/laptop-20260820-221938/accounting_events.jsonl` and
  `outputs/laptop-replay-runs-20260821/replay_runs.jsonl`. The builder validates
  25 matching `last_usage.total_tokens` values from the Jul 20 source sequence
  to the Jul 22 replayed session and emits only the sanitized session/time/
  total facts in `casebook_data.json`; no raw rollout file is read or exposed.
  The direct records support Case 2's replay/restamp classification, while the
  broad 644/31 inventories remain structural candidates with no exclusion rule.

The renderer now has 15 derived inputs, up from the original 13. It was rerun
twice byte-identically after these corrections; markup nesting, five-card
provenance coverage, 15-input/2-output manifest hashes and sizes, and the raw
path boundary all passed. The current state is **PUBLIC CASEBOOK V1.1
CORRECTED / OPERATOR REVIEW ACTIVE**. Next action remains operator review, not
methodology, lane analysis, or numerical entitlement work.

# August 21, 2026 — Pass 4 Consolidated Forensic Findings

Operator explicitly replaced the public-casebook task lock: public presentation
is frozen at v1.1 and the investigation is back in forensic mode. The required
deliverable is a findings package with numbers, tables, plots, written
conclusions, and inclusive/filtered sensitivity—not a methodology document and
not a refusal to calculate because contamination exists.

`tools/pass4_forensic_findings.py` was built and executed against only the two
immutable Pass 1 accounting ledgers plus the persisted laptop/desktop replay-run
inventories. It writes `outputs/forensic-pass4-20260821/`: Markdown report,
CSV tables, JSONL audit rows, regime timeline, inclusive and filtered workload
per displayed-percent SVGs, and a source SHA/size manifest.

Measured baseline: 207,741 role observations, 25,820 exact raw reset epochs,
13,956 locally monotonic same-session/exact-reset movement intervals, 22
explicit decrease/zero-work fragment breaks, 14 observed configurations, and
3 observed monotonic non-replay/non-duplicate 0→100 displayed-percent spans.
The oldest desktop 299/10079 configuration contains 430,441,194 primary-event
workload tokens across eight sessions.

Pass 4 reports all locally monotonic intervals inclusively, then a named
filtered sensitivity view removing only sessions in existing replay-run
inventories and exact duplicate events. It does not silently discard either
class and does not call remaining rows clean. The requested desktop-old
secondary 10079 → laptop-new primary 10080 comparison is 40,748 → 846,246
tokens per displayed percentage inclusive (20.768×), and 40,748 → 671,488
filtered (16.479×). The report attaches the exact role/scope-equivalence
boundary rather than withholding the numbers.

The three strongest observed full displayed-percent spans are laptop
codex/prolite primary-300, with 106,541,768, 53,877,488, and 57,658,564
workload tokens respectively. They are non-replay/non-duplicate and monotonic,
but their nominal stratum has 19 overlap pairs and maximum concurrency three;
they remain full observed display spans, not a silently promoted account
entitlement. Next is trajectory-level comparative envelope work from Pass 4,
not a return to casebook work.

# August 21, 2026 — Pass 5 Trajectory Envelopes and Clustered Bands

Pass 5 is `tools/pass5_trajectory_envelopes.py`, which reads only persisted
Pass 4 outputs. It groups local movement intervals by lane, label, plan, role,
window, and **exact reset** into candidate trajectory envelopes. Exact reset is
still not promoted into server scope or account identity: each envelope retains
its overlap, concurrency, replay, and duplicate exposure state.

The pass creates 1,015 candidate envelopes from 13,956 Pass 4 intervals and
uses 1,000 deterministic cluster resamples at the session/reset-fragment level
for each old/new comparison. This is a stronger uncertainty treatment than
resampling individual adjacent interval rows. Results are in
`outputs/forensic-pass5-trajectory-envelopes-20260821/trajectory_findings.md`,
`trajectory_envelopes.csv`, `comparison_bootstrap_bands.csv`, and
`comparison_ratio_bands.svg`; source hashes and repeated-build determinism
passed.

The requested desktop-old secondary 10079 → laptop-new primary 10080 ratio is
20.77× inclusive with a 90% clustered band of **17.24–25.08×**, and 16.48×
filtered with a band of **12.40–21.72×**. The bands quantify fragment
heterogeneity; they do not erase the role/scope-equivalence boundary. Pass 5
also confirms three exact-reset candidate envelopes containing full observed
0→100 primary-300 fragments. Their multi-session envelope workload must be
kept distinct from the individual full-fragment workload, so the report now
shows both actual local-interval workload and separate slope ×100 rather than
misnaming either as subscription capacity.

# August 21, 2026 — Pass 6 Full-Span Fragment Topology

`tools/pass6_full_span_fragment_topology.py` traced the only three Pass 4
individual monotonic 0→100 displayed-percent fragments across every locally
measured session fragment that shared their *exact* reset epoch. The pass reads
only Pass 4/5 derived artifacts; it does not change a replay rule or reread raw
evidence. It writes
`outputs/forensic-pass6-full-span-fragment-topology-20260821/` with a Markdown
finding, auditable CSV traces and topology summary, Gantt-like SVG, and source
manifest.

All three core spans are non-replay/non-duplicate under the existing named
sensitivity flags, yet each shares its exact reset with concurrent work in
other sessions: respectively 2, 4, and 13 measured session fragments;
1, 4, and 52 temporal overlap pairs; and maximum concurrent fragments of 2, 3,
and 8. The associated additional (parallel) local workload is 3,807,632
(0.04× core), 62,621,945 (1.16× core), and 45,757,161 (0.79× core) tokens.
This establishes a bounded numerical distinction: an individual observed 0→100
span is real local workload, but neither it nor the sum of same-reset fragments
is automatically a unique account-wide capacity. The result does **not** prove
simultaneous server execution or settle server counter scope; it proves only
that retained client observations overlap in time under the same exact reset.

Pass 6 compiled, rebuilt byte-identically, and validated all three source
hashes and named output presence. Its successor question is direct
cross-session observational coherence: when same-reset fragments overlap, do
their time-near displayed percentages behave as a shared snapshot or as
divergent streams? That measurement must remain in derived ledgers and report
both agreement and divergence rather than assume either semantics.

# August 21, 2026 — Pass 7 Cross-Session Exact-Reset Coherence

`tools/pass7_cross_session_coherence.py` consumes both persisted Pass 1
accounting ledgers plus the two existing replay-run inventories. It measures
cross-session pairs that share lane, nominal metadata, role, window, and an
**exact reset** within 1/5/30/60 seconds. Its full five-second audit population
is preserved as 543,748 derived JSONL rows; summary distributions, multi-session
reset topology, a Markdown report, SVG histogram, and manifest live in
`outputs/forensic-pass7-cross-session-coherence-20260821/`.

The result is mixed, not binary. In the earliest desktop null/null regime,
five-second pairs are strongly coherent without replay/duplicate exposure:
primary 299/300 shows 84.7% exact displayed-percent agreement and 98.7% within
one point (1,055 pairs); secondary 10079/10080 shows 93.9% exact agreement and
100% within one point (1,036 pairs). Laptop Pro Lite inclusive observations
are much more divergent and overwhelmingly replay-run exposed: primary 300m
has a median absolute difference of 9 points (191,873 pairs; 188,962 replay
exposed); primary 10080m median 2 (70,844; 68,160); secondary 10080m median 3
(270,565; 267,595). The named replay/duplicate-filtered sensitivity leaves
2,911 / 2,638 / 2,970 pairs and shifts their medians to zero, with 77.6% /
99.5% / 88.6% within one displayed percentage point.

This is a direct client-observation result only. Same percent near in time
shows snapshots can be coherent across sessions; divergent percent under the
same exact reset shows that exact reset equality does not force one visible
counter state. Neither outcome establishes server scope, concurrency, or
capacity. The large sensitivity swing quantifies why a replay policy must be
reported rather than silently assumed. Pass 7 compiled, rebuilt byte-identically,
and passed source hashes/output-presence validation.

# August 21, 2026 — Pass 8 Four-View Contamination Sensitivity Ladder

`tools/pass8_contamination_sensitivity.py` decomposed every Pass 4 local
interval into neither / replay-only / duplicate-only / both exposure and ran
four explicit workload-per-displayed-percent views: inclusive, replay-run
sessions removed only, exact duplicates removed only, and both removed. It
also attached 1,000 deterministic session/reset cluster bootstrap 90% bands to
all four desktop-old/laptop-old/new comparisons. Outputs are in
`outputs/forensic-pass8-contamination-sensitivity-20260821/`; every one of the
13,956 intervals remains auditable in `interval_contamination_classification.csv`.

For the requested desktop old-secondary 10079 → laptop new-primary 10080
relation, old is 40,748 tokens/% in every view because the selected desktop
rows have no named exposure. Laptop new is 846,246 inclusive (20.77×,
90% 16.19–25.92×); 666,126 replay-removed (16.35×, 10.80–23.11×); 703,436
duplicate-removed (17.26×, 13.81–21.95×); and 671,488 both removed (16.48×,
11.27–24.05×). Removing replay-run exposure is the dominant movement; exact
duplicate removal is a narrower, distinct influence. These are sensitivity
measurements, not a selected entitlement conclusion. Pass 8 compiled, rebuilt
byte-identically, and passed all source-manifest checks.

# August 21, 2026 — Pass 9 Observed Topology Sensitivity

Pass 9 classified every Pass 4 local interval by whether another session's
same-exact-reset local interval overlapped its retained time span. Of 13,956
intervals, 4,933 are observed-isolated and 9,023 observed-overlapped. The
requested desktop old-secondary rows are all observed-isolated; laptop-new
splits into 146 isolated and 3,794 overlapped inclusive rows. The isolated-only
old-secondary → new-primary comparison is 60.86× (90% cluster band
24.11–127.53×) inclusive and 60.51× (29.04–134.24×) both contamination
conditions removed. There is no old observed-overlapped comparator, so no
ratio is fabricated for that row. This is a topology sensitivity, not proof
that isolation means a unique server counter. Pass 9 deterministic rebuild and
source-manifest verification passed.

# August 21, 2026 — Pass 10 Reported Reset Restamping

Pass 10 measured the reset serialization field itself between consecutive
same-session derived-ledger observations. Old desktop null/null primary-299 and
secondary-10079 each have 3,420 transitions: 48.7% advance reset by the same
amount as observation time while remaining seconds stay stable, only 0.1% keep
the reset fixed, and the median absolute remaining-time change is 3s. Laptop
Pro Lite is mixed: primary-300 is 18.6% restamped / 79.7% fixed; primary-10080
42.7% restamped / 48.4% fixed; secondary-10080 18.7% restamped / 80.9% fixed.

This directly invalidates treating raw exact reset-field equality/inequality as
unqualified trajectory identity, particularly for old desktop. It does not
invalidate observed local workload intervals or the reported numerical
sensitivity ladders; it changes the meaning of their reset partition. Further
identity/scope work must use measured reset dynamics rather than a raw reset
epoch key. Tool, audit, report, and source manifest are at
`outputs/forensic-pass10-reset-restamping-20260821/`; deterministic rebuild
passed.

# August 21, 2026 — Pass 11 Interval Reset-Dynamics Sensitivity

Pass 11 joins measured Pass 10 same-session reset-transition behavior to every
existing Pass 4 local interval without replacing the Pass 4 partition. Of
13,956 intervals: 7,585 are fixed-only, 35 restamped-only, 3,104 mixed/other,
and 3,232 have no contained transition. The selected old desktop-secondary
intervals all fall in mixed/other, where the old-secondary → laptop-new-primary
relation is 15.37× inclusive (90% 10.67–21.50×) and 14.62× both-removal
(8.72–22.72×). There is no old comparator in fixed-only/restamped-only/no-
internal-transition classes, so no ratio is fabricated. This preserves numeric
comparison where evidence classes overlap while preventing unqualified raw-reset
identity claims. Pass 11 deterministic rebuild/source validation passed.

# August 21, 2026 — Pass 12 Raw-Reset-Independent Session Continuity

Pass 12 reconstructed local monotonic percentage intervals within a session and
nominal stratum without using raw reset epoch as a partition. It preserves 289
visible percentage-decrease breaks. The requested old-secondary → new-primary
relation reverses under this raw-reset-independent sensitivity: old 3,531,252
versus new 1,214,818 tokens/% = 0.34× inclusive (90% session band 0.20–0.70)
and 0.27× both replay/duplicate removed (0.14–0.61). This does not establish
that the old counter had greater entitlement: session continuity can bridge an
unobserved reset. Together with Pass 10, it proves raw reset partition choice
materially determines the numerical result and must not be silently privileged.

# August 21, 2026 — Pass 13 Consolidated Local-Accounting Finding

Pass 13 consolidates the signed result rather than adding another estimator.
The six-row matrix makes the central result explicit: raw-reset-keyed and
matched-dynamics views produce laptop-new higher ratios (14.62×–20.77×), while
raw-reset-independent session continuity produces desktop-old higher values
(0.27×–0.34×). Thus local telemetry does not support the direction of an
entitlement comparison. It does support structural change, high historical
workload, replay/overlap, and reset-field restamping. The exact resolution
requirements are authoritative server scope/reset semantics, controlled known-
boundary experiment, or joined server usage/quota records.

# August 21, 2026 — Pass 4–13 Continuity Audit

All ten forensic output packages, their declared output artifacts, active pass tools, and the ten mandated state surfaces were mechanically checked after Pass 13. This validates repository continuity, not the superseded numerical entitlement claim.

# August 21, 2026 — Operator Correction: Local Script-Only Completion Before Any Ingestion

Operator corrected the proposed next branch. Do **not** ingest screenshots,
tweets, Tibo statements, official documentation, or any other external/public
material yet. Screenshots are a last contextual layer and are weaker for the
quota-accounting question than the retained telemetry. Continue entirely inside
the existing casefile using deterministic scripts and cross-reference outputs
until the local corpus has been fully analyzed. Visuals are allowed only as
script-generated analytical outputs from derived data—not public casebook work,
not screenshot ingestion, and not a substitute for remaining measurement.

# August 21, 2026 — Pass 14 Scripted Derived-Ledger Coverage Inventory

Pass 14 inventories both derived Pass 1 accounting ledgers and cross-references
all flattened field tokens against active forensic scripts. It finds 69,489
laptop events / 58,161 desktop events, 27 flattened field paths per lane, and
no field path without an active-script lexical touchpoint. This is a coverage
check, not proof each field's semantics are resolved. It establishes that the
next internal product may be an analytical visual/cross-reference layer rather
than screenshot/public work; screenshots remain deferred.

# August 21, 2026 — Laptop-Move Handoff Written

Root `HANDOFF.md` now captures current Pass 13/14 state, operator evidence order, raw boundary, next internal visual action, and VS Code push preflight.

# August 21, 2026 — Git Remote Diagnostic

Read-only live check: `origin/main` remains `da22af1`; local HEAD is `91c743e`, one commit ahead and zero behind. The local commit contains Pass 8/9; later work remains uncommitted. A VS Code pull prompt is not evidence of remote work; commit current public scope then push normally.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.

# August 21, 2026 — Public Checkpoint Push Succeeded

GitHub rejected the 243.32 MB Pass 7 pair audit. It was retained locally, removed from the Git index only, and documented with a publishing exception; no raw evidence or analysis was deleted. Rewritten public snapshot pushed normally; later documentation/handoff commits are also synchronized with origin.
