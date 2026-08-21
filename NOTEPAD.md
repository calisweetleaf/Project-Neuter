# NOTEPAD

Persistent external working memory. Active cognition only — never canon,
never polished. When something here becomes durable, move it to the right
surface (STATE / MEMORY / CONTEXT / SPEC / ANTITHESIS).

---

## Working state snapshot

| Field | Value |
|---|---|
| Long goal | Determine what changed in Codex usage-limit/quota accounting over time |
| Phase | Forensic accounting REACTIVATED by operator · casebook v1.1 frozen · both lanes structurally compared · freeze REVOKED |
| Gate | `python3 tools/codex_forensics.py --lane <lane>` (Pass 1 only) |
| Canonical extraction | `outputs/laptop-20260820-221938/` (verifier PASS, substrate valid) |
| Disputed run | `outputs/laptop-final/` (extraction valid; analysis contaminated) |
| Next task | Extend Pass 4 with trajectory-level comparative envelopes and additional sensitivity strata; do not return to public casebook work |

---

## Rolling cognition (2026-08-21, publication-prep session)

### Orientation notes (carried from fresh-instance orientation)

- Handoff hashes verified against CHECKPOINT.json: all match.
- `pass3_finalize_laptop.py` hardcodes: lane path, `PASS1_RUN`,
  `JUL12 = 1783883748.528`, static scope counts (63/26, 35/12, 1695/69),
  static 6-regime chronology, laptop-only interpretation.
- `codex_forensics.py` is lane-generic. Frozen core is NOT.
- filetree.md was stale (missing laptop-final, pass2-final, pass3, handoff/).
- SIC.md was frozen at bootstrap posture (5% confidence) — needs update.

### Audit reproduction pointers (all numbers verified this session)

- Case 1: `019f88fe` L465 (100% / 1785293636) vs `019f88da` L704
  (0% / 1785314763), 608ms apart, same tuple. → reset delta 5h52m.
- Case 2: `019f87de` 03:28:32.18xZ — reset 1785189540 (pct 1→3→10) then
  1785293636 (pct 9). First segment = byte-identical replay of session
  `019f818e` (2026-07-20) values. REPLAY, not dual-live.
- Case 3: `019fdc15` (Aug 9 18:14Z reset, 6882 obs) vs `019fdc10`
  (Aug 14 01:14Z reset, 5534 obs) concurrent 08-07T11:51–57Z, both plain codex.
- Trajectory inventory: codex/prolite/primary/10080 → 28 raw reset epochs /
  11 buckets / up to 4 concurrent. Old-secondary: 23 epochs / 14 buckets.
- Duplicates: 715 sigs / 785 extra / 1500 rows; tokens 186,779,071 all /
  88,781,696 rep / 97,997,375 extra. `is_dup` skips ALL members (both kept-copy
  and extras) — under-counts accumulator.
- Reset jitter subclass: 113 groups / 242 rows / 129 extra differ in reset
  despite same signature (signature omits reset).
- 9 reset pairs ≤2s apart straddle 120s bucket boundaries.
- Bengalfox secondary: 40 obs / 40 epochs folded into published 63.
  scope_semantics bengalfox clusters (69/10–173) stale vs ledger (73/5–161).
- Bridging: 235/570 new-primary intervals span 2+ reset epochs (192
  multi-file); 14/319 old-secondary.
- Harness: near-rank 2.049x vs conventional 1.834x (±7). ±3 conventional
  23.66M → 14.61M (heavier before).

### Open working questions

1. Restart-anchored weekly windows: are reset targets set at client
   observation/restart events? (Case 3 pattern: new trajectory appears at
   01:14Z with pct 0 while old lives on.) Needs: map trajectory start times
   against session_meta/first-token-count times per session.
2. Replay rule: what deterministic signature separates replay/restamp from
   live? Candidates: (a) byte-identical (file, cum_total, last_total, pct,
   reset) tuples across different sessions; (b) last_usage sequence match
   against an earlier session's ledger. Needs: prototype on Case 2 pair.
3. Jitter pairing: ±1–2s reset alternation within a session = one trajectory
   (1785293635/36). Cross-session same-epoch tolerance must NOT merge distinct
   trajectories (bengalfox: 40 epochs in ~1 week, some seconds apart).
4. What does old-secondary's 23-epoch inventory mean? Weekly-ish cadence with
   drift + sub-epochs (06-11T00:40, 07-12T02:21, 07-17T18:43, 07-18T08:28 are
   off-cadence). Same trajectory or extra trajectories? Needs: per-epoch
   observation-window overlap check (done for primary10080, not secondary).
5. Desktop schema risks: `info: null` token_count rows (no usage numbers),
   `resets_in_seconds`. Trajectory-identity revision must handle null-info
   events (they carry pct/reset but no tokens).

### Dead ends (do not revisit)

- Fixed 120s bucket clustering (`int(reset // 120)`): boundary-straddling
  jitter pairs; cannot serve as cycle boundaries.
- Single-linkage tolerance clustering: unsafe for bengalfox/sliding density.
- Nearest-rank `dist()` labeled "median": misstates even-n samples.
- Account-wide-as-proven: oscillation proves concurrency, not unity.
- 8.180M vs 7.846M as a headline: contaminated by bridging.

### Measurements completed after analysis resumed (2026-08-21)

1. **Trajectory-start anchoring** →
   `outputs/laptop-trajectory-identity-20260821/` (manifested): exact
   codex/prolite/primary/10080 has 28 raw reset epochs; 7 first occur at the
   observing session's first ledger event and 14/28 within 60 seconds. The
   remaining first observations range to 9,936.952 seconds after session
   start. This does not establish universal restart anchoring.
2. **Old-secondary exact-epoch overlap** →
   `outputs/laptop-old-secondary-overlap-20260821/` (manifested): 23 epochs,
   10 overlapping epoch pairs, maximum 3 concurrent. A one-trajectory model
   remains falsified for the nominal tuple.
3. **Replay signature / Case 2 prototype** →
   `outputs/laptop-replay-total-8-v2-20260821/` and
   `outputs/laptop-replay-runs-20260821/` (manifested): an ordered run of 8
   identical `last_usage.total_tokens` values catches Case 2; overlapping
   windows condense to its 25-snapshot run. Corpus-wide result: 644
   cross-session structural runs, longest 2,327 snapshots. A full
   `last_usage` signature did *not* catch Case 2, so full snapshot identity is
   too strict for this replay mechanism. Total-only identity is structurally
   strong but does not by itself prove every candidate is non-live.

### Active decision boundary

Do **not** implement a purportedly defensible replay-excluded burn slope by
silently choosing a rule. The next estimator's exclusion policy is material:

- strict: exclude every member of every cross-session >=8 total-token run;
- corroborated: require a second evidence field (the current ledger has no
  candidate that recovers Case 2); or
- abstain: retain the current conclusion that burn slopes are contaminated.

This remains an operator-review boundary for a **numerical** claim. The
operator explicitly authorized desktop execution; its inherited pipeline and
structural cross-lane comparison are now complete. The conventional-median
harness artifact remains orthogonal and cannot be used to bypass trajectory /
replay admissibility.

### Desktop inherited pipeline execution (2026-08-21)

- Base four-agent run: `outputs/desktop-20260821-124639/`, verifier PASS.
- The initial `desktop-final` Pass 3 run failed only the inherited verifier's
  truthiness requirement because early desktop rows legitimately have null
  `limit_id` and `plan_type` fields.
- `desktop-final-v2` preserves those nulls as explicit identity components,
  yielding 4,681 valid intervals, 1,407 explicit rejections, verifier PASS.
- Do not interpret the inherited finalizer's static laptop scope/migration/
  harness prose as a desktop finding. Desktop interpretation must use the
  desktop compact ledger and its direct regime outputs.

### Desktop chronology/regime completion (2026-08-21)

- `desktop-regime-characterization-v3-tuples-workloads` consumes only the desktop compact
  ledger + session accounting + existing replay-run summary. The earliest
  observed regime is null/null with 299/10079-minute limits, observed
  2025-10-02T03:03:54.815Z→2025-10-30T11:19:44.507Z (3,428 rows, 8 sessions).
- That candidate is *not* a clean numerical baseline: primary has 310
  integer-normalized reset epochs (3,664 pair overlaps; max concurrent 27),
  secondary has 154 (2,706; max 39); replay context has 31 condensed runs,
  longest 387 matched snapshots. It additionally persists 6,352 exact raw
  limit/reset tuples and individual workload rows for all 8 candidate-regime
  sessions. Counter decreases are explicitly measured as zero rather than
  omitted from the movement schema. No exclusion policy was introduced.
- `desktop-final-v3-context-fixed` supersedes v2 as the desktop Pass 3 run:
  its loader now reaches all 222 desktop rollouts with `turn_context`; verifier
  PASS and all derived JSON/JSONL plus SQLite integrity pass.
- `desktop-pass2-v2-rejections-explicit` completes the inherited Pass 2 stage
  with 3,801 primary and 1,429 secondary intervals. Its 131 rejects are actual
  persisted rows (129 cycle boundaries, 2 zero-token increases); its inherited
  scope/capacity prose remains non-authoritative/superseded.

### Cross-lane structural comparison completion (2026-08-21)

- `cross-lane-structural-v3-complete-desktop` consumes only persisted derived artifacts;
  JSON and SHA/size manifest validation pass. It does not read/mutate raw data,
  calculate a new slope, or filter replay candidates.
- Defensible result: desktop directly demonstrates the older 299/10079
  dual-window configuration before laptop evidence begins. It cannot provide a
  clean numerical pre-change baseline because its historic candidate has severe
  trajectory overlap, absent limit/plan metadata, and replay context. Laptop
  new-trajectory identity remains independently unresolved.
- This is now a real decision surface, not a missing measurement: any numeric
  entitlement comparison needs explicit operator approval of trajectory identity
  and replay admissibility. Otherwise publication/interpretation stops at the
  structural finding.

### Current product direction — public casebook, not a new estimator

- Operator correction: the investigation, its derived outputs, state history,
  methodology, and casebook are public. The only non-public material is the
  actual retained raw installation content beneath
  `evidence/artifacts/laptop/**` and `evidence/artifacts/desktop/**`.
- The next correct unit is a deterministic evidence-to-human layer, not another
  hardening/consolidation pass and not a quota-cut/disproof exercise. It should
  render concrete chronology, regime tuples, reset trajectories/overlap,
  workload rows, replay context, and the unresolved accounting boundary from
  existing outputs with source links.
- Public screenshots of Tibo/OpenAI statements or operator tweets are useful
  dated external context when supplied, but are a separate provenance lane.
  They must never be promoted into proof of local telemetry semantics or used
  to give the casebook a rebuttal/accusation posture.
- Do not wait for screenshots to build the derived-output casebook. When they
  arrive, record them as public external context with date/source/capture
  provenance and connect them to, rather than merge them with, the local
  evidence chain.

### Cross-model transition prepared

- Thick packet: `handoff/2026-08-21-public-casebook-transition/HANDOFF.md`
  (378 lines). It gives a different model the task lock, entry route, public
  boundary, exact active outputs, findings/statuses, tool hazards, required
  casebook views, validation state, and first action.
- Machine checkpoint:
  `handoff/2026-08-21-public-casebook-transition/CHECKPOINT.json`.
- The packet is a transition aid, not a replacement for the live state
  surfaces. A new model still reads `AGENTS → STATUS → STATE → NOTEPAD →
  filetree`, then uses CONTEXT/MEMORY selectively.

### Casebook design decision (2026-08-21, this session)

- Entry verified: all 5 CHECKPOINT.json tool SHA-256 values match live files;
  all named active artifacts present; SPEC casebook contract read.
- **Design:** one deterministic stdlib-Python builder
  (`tools/build_public_casebook.py`) that consumes ONLY the named active
  derived artifacts and emits `outputs/casebook-20260821/` =
  `casebook_data.json` (machine-readable extract) + `index.html`
  (self-contained static human surface, no third-party deps, no external
  fetches) + `manifest.json` (sha256+size of every input consumed and output
  produced). Rerunnable byte-deterministically.
- **Views (single coherent page, in order):** 1 chronology/regime map
  (desktop inventory 2025-10 → laptop July-12 topology transition);
  2 concrete work view (desktop earliest-regime session workloads + boundary
  vs displayed percent); 3 counter topology view (nominal tuple → exact reset
  epoch → trajectories, overlap/concurrency numbers); 4 replay/restamp view
  (laptop 644 runs / desktop 31 runs, structural-only label); 5
  finding-status/boundary view (OBSERVED/DERIVED/UNRESOLVED ledger + why the
  numeric comparison is NOT_PERFORMED).
- **Rendering contract enforced in code:** every card = {finding_status,
  source paths, measurement/tool name, interpretation boundary}. No quota-cut,
  no estimator, no replay exclusion, no raw-evidence reads.

### Casebook build complete (2026-08-21, this session)

- `tools/build_public_casebook.py` (stdlib-only, deterministic) built and run
  twice → byte-identical outputs (`DETERMINISTIC-OK`).
- Product: `outputs/casebook-20260821/` = `index.html` (self-contained public
  page, 5 views, 5 status-labeled cards), `casebook_data.json`
  (machine-readable extract), `manifest.json` (13 consumed-input SHA-256s +
  2 output hashes).
- Validation done: rerun hash equality; JSON parse; 5/5 sections+tables
  balanced; zero `evidence/artifacts` strings in HTML (raw boundary held);
  lane counts match CHECKPOINT.json exactly (69,489 / 4,743 / 58,161 /
  4,681 / 1,407, all PASS); key claims spot-probed in rendered text
  (July-12 transition, overlap 10/3/23, replay 644+31, NOT_PERFORMED,
  superseded-headline warning present).
- Every card carries finding status + source paths + measurement name +
  interpretation boundary, enforced by the shared `card()` renderer.
- **Imperative next action:** operator reviews `outputs/casebook-20260821/
  index.html`; next justified unit is refinement from operator feedback
  (visual polish or an added view), still with no estimator/replay-policy/
  quota-cut content.

### Publication-prep status (this session)

- AGENTS / STATE / STATUS / SPEC / ANTITHESIS / CONTEXT / NOTEPAD /
  README / SIC / filetree / PUBLICATION_MANIFEST — updated or created.
- MEMORY.md appended (audit section) — expand-only preserved.
- Git NOT initialized (operator handles). .gitignore untouched.

### Casebook transition verification (after v1 landing)

- The live state machine now agrees on the phase: `AGENTS.md`, `STATUS.md`,
  `STATE.md`, and this working snapshot all say **casebook v1 built / operator
  review active**. The stale "casebook design ACTIVE" wording was replaced in
  the two live state surfaces that still carried it.
- Verified without rebuilding or changing the casebook: all 6 source hashes in
  `handoff/2026-08-21-public-casebook-transition/CHECKPOINT.json` match live
  tools; its JSON is valid; `tools/build_public_casebook.py` compiles.
- Recomputed the then-current casebook manifest directly: all 13 consumed
  inputs and both produced files matched recorded SHA-256 and size.
  `index.html` contained no `evidence/artifacts/laptop` or
  `evidence/artifacts/desktop` path. Correction: that check did **not** prove
  the absence of estimator language; the page intentionally names the disputed
  laptop estimator as superseded material. What it proved was that no new
  entitlement estimator or replay-exclusion policy was introduced. The footer's
  explicit boundary that it makes *no quota-cut or no-cut claim* is intentional.
- **Imperative next action remains unchanged:** operator review of
  `outputs/casebook-20260821/index.html`; do not redesign, rebuild, or extend
  the methodology before feedback establishes a bounded refinement.

### Operator review accepted — bounded v1.1 correction set (2026-08-21)

- **Task lock:** correct the public casebook's semantic entry framing and the
  five named factual/markup/provenance defects only. This is a presentation and
  provenance repair, not another laptop/desktop measurement loop.
- Required: close Section 2's paragraph before its provenance `<details>`;
  render telemetry absence as `null` / `missing` instead of Python `None`;
  source Case 2 to the direct derived record(s), not just aggregate summaries;
  remove inaccurate review prose about no estimator *language*; replace
  `regime changes` with observed configuration/chronology wording; remove the
  loaded `fake counter identity` phrase.
- Add the operator-approved ordinary-English opening finding box. It must say
  the telemetry is not safely readable as one simple counter, identify the
  observed structural complexity, say the numerical old-vs-new comparison is
  unsupported/withdrawn, and state the structural finding. It must not claim a
  quota-cut/no-cut result.
- Direct source inspection found the Case 2 aggregate summary upstream points
  to `outputs/laptop-replay-total-8-v2-20260821/replay_sequence_candidates.jsonl`;
  its retained derived rows identify the Jul 20 source sequence and Jul 22
  reappearances. The condensed run record is
  `outputs/laptop-replay-runs-20260821/replay_runs.jsonl`. The builder will
  consume and validate these derived records, then emit a sanitized public
  Case 2 provenance extract rather than exposing raw-lane files.

### V1.1 correction run complete (2026-08-21)

- Updated `tools/build_public_casebook.py`, then regenerated only
  `outputs/casebook-20260821/`; no raw artifact and no forensic lane output was
  changed. The public page now begins with the ordinary-English evidence
  statement before the five detailed sections.
- Case 2 now consumes **existing derived** `accounting_events.jsonl` and
  `replay_runs.jsonl` directly. The sanitized casebook extract verifies 25
  matching `last_usage.total_tokens` values: source session
  `019f818e…` observed from 2026-07-20T22:05:22.430Z through
  2026-07-22T03:28:32.218Z reappears in `019f87de…` during 4 ms at
  2026-07-22T03:28:37.635–.639Z; the condensed record preserves the same
  25-snapshot pair. The page names both direct source artifacts and still
  distinguishes Case 2 from the broad candidate inventory.
- V1.1 validation: `py_compile` PASS; two consecutive builds byte-identical
  across `casebook_data.json`, `index.html`, and `manifest.json`; manual strict
  HTML nesting PASS; 5 cards / 5 provenance blocks; all 15 input hashes and
  both output hashes/sizes PASS; no raw laptop/desktop artifact paths in HTML.
- **Imperative next action:** operator reviews the corrected
  `outputs/casebook-20260821/index.html`. Do not reopen lanes, invent an
  entitlement calculation, or extend the page absent another bounded review.

### Forensic mode reactivated — Pass 4 complete (2026-08-21)

- Operator replaced the public-casebook lock. Casebook v1.1 is frozen; active
  work is a forensic findings package with calculations, tables, plots, and
  written conclusions. Contamination requires inclusive **and** filtered
  sensitivity numbers, never refusal or silent exclusion.
- Built and ran `tools/pass4_forensic_findings.py` →
  `outputs/forensic-pass4-20260821/`, consuming only both Pass 1 ledgers and
  existing replay-run inventories. Baseline: 207,741 role observations; 25,820
  exact reset epochs; 13,956 local movement intervals; 22 explicit fragment
  breaks; 14 observed configurations; 3 monotonic non-replay/non-duplicate
  observed 0→100 laptop primary-300 spans: 106.542M, 53.877M, 57.659M tokens.
- Old desktop secondary 10079 → laptop new primary 10080: 40,748 → 846,246
  tokens/% inclusive (20.768×), 40,748 → 671,488 filtered (16.479×). The row
  explicitly retains role/scope mismatch. Report, CSV tables, JSONL audit,
  timeline SVG, and inclusive/filtered workload-percent SVGs validate against
  input source hashes.
- **Next:** trajectory-level envelopes / additional comparison strata from
  Pass 4; do not return to public HTML.

### Pass 5 complete — exact-reset envelopes and clustered bands

- `tools/pass5_trajectory_envelopes.py` →
  `outputs/forensic-pass5-trajectory-envelopes-20260821/`: 1,015 exact-reset
  candidate envelopes from 13,956 Pass 4 intervals; 3 full observed 0→100
  envelopes; 8 old/new inclusive/filtered clustered 90% bands.
- Requested desktop-old secondary 10079 → laptop-new primary 10080 is:
  inclusive 20.77×, 90% cluster band **17.24–25.08×** (135/295 old/new
  clusters); filtered 16.48×, band **12.40–21.72×** (135/91 clusters).
  This quantifies heterogeneity without pretending role/scope equivalence.
- Pass 5 full envelope aggregate workload differs from Pass 4's individual
  0→100 fragment workload when the same exact reset is observed in multiple
  session fragments. Report now labels both local interval workload and slope
  ×100, preventing that aggregation difference from being misreported as a
  full subscription window.
- Validation: compile PASS; Pass 4 source manifest PASS; two repeated Pass 5
  builds byte-identical; trajectory report, CSV tables, SVG band plot present.
- **Next:** trace high-information exact-reset envelopes across sessions and
  their temporal shapes, retaining Pass 5 as the current numerical baseline.

### Pass 6 active measurement — full-span fragment topology

- Target only the three Pass 4 individual 0→100 observed fragments and every
  locally measured session fragment sharing their exact reset candidate. The
  question is concrete: did an apparent full span have parallel same-reset
  fragments, how much work/% did each carry, and what concurrency topology
  makes the envelope aggregate differ from the original full-fragment value?
- Input: existing Pass 4 interval/full-span outputs plus Pass 5 envelope
  inventory. No raw read, no newly invented filter. Write a Markdown trace,
  fragment table, overlap/concurrency measurement, and a Gantt-like SVG.

### Pass 5 active measurement — trajectory envelopes + clustered bands

- Input boundary: `outputs/forensic-pass4-20260821/local_intervals.jsonl`,
  `trajectory_topology.csv`, `full_span_candidates.csv`, and
  `cross_regime_comparisons.csv`. No raw evidence or new replay policy.
- Unit: an **exact-reset candidate trajectory envelope** groups locally
  measured intervals only when lane + label + plan + role + window + exact
  reset match. It remains a candidate, not presumed account-wide identity.
- Quantify both inclusive and replay/duplicate-filtered workload/% for each
  envelope. Bootstrap at the session/reset fragment level so the interval rows
  are not incorrectly treated as independent. Compare desktop-old to laptop
  old/new with percentile bands. The result must preserve overlap and scope
  flags rather than using them as a reason not to calculate.

### Pass 6 complete — full-span fragment topology (2026-08-21)

- Built and ran `tools/pass6_full_span_fragment_topology.py` →
  `outputs/forensic-pass6-full-span-fragment-topology-20260821/`.
  It used persisted Pass 4/5 derived files only, selected the three individual
  observed 0→100 primary-300 fragments, and wrote a Markdown report, all
  same-exact-reset session-fragment rows, an explicit topology summary, SVG,
  and source manifest.
- Exact reset `1781224672`: 2 fragments, 1 overlap pair, max concurrent 2;
  core 106.542M tokens plus 3.808M parallel (0.04×). `1783219990`: 4 / 4 / 3;
  core 53.877M plus 62.622M (1.16×). `1783227801`: 13 / 52 / 8; core 57.659M
  plus 45.757M (0.79×). All 19 measured fragments are outside the named
  replay/duplicate flags.
- Interpretation discipline: this is client-observation topology. It shows
  same exact reset can have overlapping session fragments with substantial
  local workload; it does not prove scope, server-side parallel execution, or
  a capacity. Core local span and aggregate envelope must remain separate.
- Validation: `py_compile` PASS; two complete rebuilds byte-identical;
  all 3 source SHA-256s and all named outputs PASS.
- **Imperative next action:** build the derived-ledger cross-session coherence
  measurement. Quantify time-near percent agreement/divergence within the
  same exact reset, including all values and named replay/duplicate-filtered
  sensitivity. This tells whether overlapping fragment topology looks like
  shared snapshots, divergent streams, or a mixture. Do not return to public
  casebook work and do not infer entitlement from either outcome.

### Pass 7 complete — cross-session exact-reset coherence (2026-08-21)

- Built and ran `tools/pass7_cross_session_coherence.py` →
  `outputs/forensic-pass7-cross-session-coherence-20260821/`. It consumes
  derived Pass 1 ledgers + existing replay inventories only. Outputs include
  543,748 complete 5-second audit pairs, tolerance summaries (1/5/30/60s),
  exact-reset multi-session topology, Markdown findings, SVG, manifest.
- Desktop old null/null: primary 300m (1,055 pairs) 84.7% equal, 98.7% within
  1pt; secondary 10080m (1,036) 93.9% equal, 100% within 1pt—no named replay
  or duplicate exposure. Laptop Pro Lite inclusive: 191,873 primary-300m
  pairs median abs diff 9; 70,844 primary-10080m median 2; 270,565
  secondary-10080m median 3. Their replay exposure is 188,962 / 68,160 /
  267,595 pairs. Existing filtered sensitivity leaves 2,911 / 2,638 / 2,970
  pairs, medians 0 and 77.6% / 99.5% / 88.6% within 1pt.
- Meaning: the telemetry is empirically a mixture of coherent shared-looking
  snapshots and divergent same-reset observation. No server scope / capacity
  inference is licensed. The inclusive-versus-filtered swing is an observed
  contamination sensitivity, not an excuse to omit either view.
- Validation: compile PASS, two full builds byte-identical, four source hashes
  and named output presence PASS.
- **Imperative next action:** build a contamination-sensitivity ladder on the
  existing Pass 4 local intervals and Pass 5 comparisons: inclusive, replay
  only removed, duplicate only removed, and both removed. Quantify each
  stratum's workload/%, old/new ratios, and 90% cluster bands. It must retain
  all four measurements rather than select a preferred filter.

### Pass 8 complete — four-view contamination sensitivity ladder (2026-08-21)

- Built/reran `tools/pass8_contamination_sensitivity.py` →
  `outputs/forensic-pass8-contamination-sensitivity-20260821/`: 13,956
  auditable interval classifications, 60 strata/view rows, 16 comparison/view
  rows, Markdown report, and ratio-band SVG. No raw reads and no new replay
  exclusion policy; this is a sensitivity ladder.
- Requested desktop old-secondary 10079 → laptop new-primary 10080:
  **inclusive 20.77× [16.19–25.92]**, replay removed **16.35× [10.80–23.11]**,
  duplicate removed **17.26× [13.81–21.95]**, both removed
  **16.48× [11.27–24.05]**. Old 40,748 tokens/% survives every view; laptop
  new is 846,246 / 666,126 / 703,436 / 671,488. Replay exposure dominates the
  sensitivity; duplicate event removal is separately quantified.
- Validation: compile PASS; two deterministic outputs byte-identical; all
  three declared source hashes + every named output PASS.
- **Imperative next action:** topology sensitivity. Mark each local interval
  by whether another session's same-exact-reset fragment overlaps its observed
  time span, calculate isolated/overlapped workload/% and old/new ratio bands,
  and preserve the original inclusive/four-filter views. It is a measurement,
  never a claim that nonoverlap proves unique scope.

### Pass 9 complete — observed topology sensitivity (2026-08-21)

- `tools/pass9_topology_sensitivity.py` produced derived-only topology split:
  13,956 intervals → 4,933 observed-isolated / 9,023 observed-overlapped;
  120 stratum rows + 32 comparison rows, SVG, Markdown, audit CSV, manifest.
- Old-secondary/new-primary: isolated-only = 60.86× [24.11–127.53] inclusive,
  60.51× [29.04–134.24] both removed. Old secondary has **zero observed
  overlapped intervals**, so the counterpart is correctly reported absent—not
  represented as a zero ratio. Isolation remains observation-local only.
- Validation: compile + byte-identical rebuild + source hashes PASS.
- **Next:** measure reset epoch proximity/jitter clusters per nominal stratum;
  quantify seconds-scale versus minutes/days-scale gaps and compare slopes
  within/between clusters. Do not assume either exact-reset separation or
  jitter-merging as identity without the numbers.

### Pass 10 complete — reset restamping dynamics (2026-08-21)

- `tools/pass10_reset_restamping.py` measures 206,697 consecutive same-session
  transitions over 207,741 role observations. It writes full transition audit,
  all-stratum dynamics summary, Markdown, manifest.
- Old desktop primary-299/secondary-10079: each 48.7% restamped/remaining
  stable, ~0.1% fixed reset; laptop primary-300 18.6%/79.7%, new primary
  42.7%/48.4%, old secondary 18.7%/80.9%. Raw exact reset must no longer be
  treated as unqualified trajectory identity.
- Validation: compile, deterministic rebuild, source hashes PASS.
- **Next:** build a remaining-time-dynamics sensitivity partition; retain raw
  reset-key outputs as historical observation analyses, but do not base the
  next capacity comparison on raw reset equality/inequality.

### Pass 11 complete — interval reset-dynamics sensitivity

- Pass 11 attaches Pass 10 evidence to all 13,956 existing Pass 4 intervals:
  7,585 fixed-only; 35 restamped-only; 3,104 mixed/other; 3,232 no internal
  transition. It does not replace raw-reset partition or invent trajectory merge.
- Old-secondary exists only in mixed/other: requested relation **15.37×**
  inclusive [10.67–21.50], **14.62×** both removed [8.72–22.72]. Absent
  comparator classes are explicitly no-ratio.
- Validation: deterministic rebuild + source manifest PASS.
- **Next:** remaining-time offset trajectory measurement on matched mixed/other
  class; separate fixed client field behavior from restamped behavior without
  claiming server identity.

### Pass 12 complete — raw-reset-independent session continuity

- Pass 12 creates 13,213 session-nominal intervals without reset key and
  preserves 289 percent-decrease breaks. Requested old/new relation reverses:
  0.34× inclusive [0.20–0.70], 0.27× both removed [0.14–0.61].
- This is a serious methodology result, not a quota conclusion: continuity can
  bridge unobserved resets; raw-reset partition restamps. Both are sensitivity
  views, neither privileged. The direct comparison has no stable sign under
  currently defensible local partitions.
- Validation: deterministic rebuild and source manifest PASS.
- **Next:** stop adding partition variants. Consolidate all contradictory
  sensitivity results into a signed findings matrix and identify exact
  external/server evidence required to resolve trajectory/scope semantics.

### Pass 13 complete — consolidated local-telemetry stopping surface

- Matrix persisted: P4 reset-keyed 20.77× / 16.48×; P11 matched dynamics
  15.37× / 14.62×; P12 session continuity 0.34× / 0.27×.
- Therefore numerical entitlement direction is not defensible from retained
  local telemetry alone. Stop partition proliferation. Structural and workload
  findings remain valid.
- **Next:** only operator-authorized external evidence or controlled experiment
  can resolve account scope/reset semantics; otherwise maintain Pass 13 as the
  forensic finding and begin no public packaging without a separate request.

### Continuity audit complete

Pass 4–13 packages/declared outputs, active pass tools, and all ten mandated state surfaces verified. No additional local estimator is justified.

### Operator correction — no external ingestion; script-only local completion

- Screenshots/Tibo/public statements are **last**, separate contextual evidence.
  Do not ingest them now. No web/public/release lane.
- Continue only deterministic scripts and cross-reference analysis over the
  retained casefile. Existing SVGs are analysis outputs; final/public visual
  work remains premature until coverage confirms the local corpus/fields have
  been fully interrogated.
- **Immediate next script:** map source-ledger fields to actual analysis use,
  output coverage/gaps and cross-reference every active forensic pass before
  deciding whether an internal analytical visualization pass is justified.

### Pass 14 complete — scripted ledger coverage

- Deterministic field/tool cross-reference: 69,489 laptop + 58,161 desktop
  derived-ledger events; 27 flattened fields each; 0 active-script lexical
  field gaps. Semantic adequacy remains separate from lexical coverage.
- **Next:** yes to internal analytical visuals generated by scripts from
  existing derived outputs; no to public HTML/screenshots/external ingestion.
  First visual should show the signed-partition matrix plus chronology,
  topology, and contamination paths without turning it into an entitlement claim.

### Laptop move

`HANDOFF.md` written and synchronized. Resume via its one-minute route; next work remains script-generated internal analysis visuals, screenshots last.

### Git diagnostic

Live remote is not ahead; local `91c743e` is one commit ahead and later work is uncommitted. VS Code “pull” is not a remote-work signal. Current action: stage public scope, inspect raw exclusion, commit, normal push.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.

### Git checkpoint complete

Public snapshot and final handoff were pushed successfully; no pull is required. Pass 7 243.32 MB pair audit remains local/ignored by GitHub limit, with transparent exception note.
