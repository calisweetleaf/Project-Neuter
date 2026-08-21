# Project Neuter Context

> Current relational index into project memory — not a duplicate of MEMORY.md.
> Short pointers; detail lives behind the links. `STATE.md` owns exact runtime
> truth; this file owns the current relational understanding of it.
>
> Read this to orient. Follow pointers into `MEMORY.md` when detail, rationale,
> or history is required.

---

## Current relations — 2026-08-21

**Where we are:** laptop raw extraction complete and integrity-verified;
laptop ANALYSIS partially valid; the Pass 3 scientific freeze is revoked
after an external audit that this session independently reproduced; desktop
base and inherited-finalizer artifacts now pass their mechanical gates;
forensic accounting active; public casebook frozen.

**Pointer trail (chronological):**
1. Case opened 2026-08-20 → `MEMORY.md` → "Project Neuter Opened"
2. Two-lane evidence model → `MEMORY.md` → "Two-Lane Historical Evidence Model"
3. Dense-agent architecture → `MEMORY.md` → "Moonshine Forensics Pattern Reused"
4. Pass 1 streaming extraction → `MEMORY.md` → "First Laptop Forensic Run Complete"
5. Pass 2 accounting hardening → `MEMORY.md` → "Pass 2: Accounting Semantics Hardening"
6. Pass 3 freeze → `MEMORY.md` → "Pass 3: Laptop Methodology FROZEN"
7. Power-off checkpoint → `MEMORY.md` → "Power-Off Checkpoint / Hard Handoff"
8. External audit + reproduction + freeze revocation → `MEMORY.md` → "August 21, 2026 — External Audit + Independent Reproduction → Freeze Revoked"
9. Public investigation boundary + casebook direction → `MEMORY.md` →
   "August 21, 2026 — Public Investigation Boundary + Casebook Direction"
10. Cross-model casebook transition →
    `handoff/2026-08-21-public-casebook-transition/HANDOFF.md` →
    `CHECKPOINT.json` for machine-readable anchors.
11. Public casebook v1.1 corrected → `outputs/casebook-20260821/` (index.html +
    casebook_data.json + manifest.json), builder
    `tools/build_public_casebook.py` → Case 2 direct derived provenance
    (`outputs/laptop-20260820-221938/accounting_events.jsonl` +
    `outputs/laptop-replay-runs-20260821/replay_runs.jsonl`) → MEMORY →
    "Public Casebook v1.1 Review Corrections".
12. Consolidated forensic findings Pass 4 →
    `outputs/forensic-pass4-20260821/forensic_findings.md` →
    `tools/pass4_forensic_findings.py` → MEMORY →
    "Pass 4 Consolidated Forensic Findings".
13. Trajectory envelopes and clustered bands Pass 5 →
    `outputs/forensic-pass5-trajectory-envelopes-20260821/trajectory_findings.md`
    → `tools/pass5_trajectory_envelopes.py` → MEMORY →
    "Pass 5 Trajectory Envelopes and Clustered Bands".

## Relation map (current)

- **Nominal limiter tuple** `(limit_id, plan_type, role, window_minutes)` —
  was Pass 3's burn-identity key; audit showed it is NOT trajectory identity
  (28 reset epochs / 11 buckets under one tuple). → `SPEC.md` (Analytical
  identity — under revision), `ANTITHESIS.md` (tuple ≠ trajectory).
- **Replay/restamp events** — discovered in Case 2 reproduction (019f818e's
  Jul 20 sequence replayed inside 019f87de Jul 22). Connected to the
  stale/racy-observation question. The resumed measurement now condenses the
  total-token detector to 644 cross-session runs (Case 2 = 25 snapshots), but
  does not prove every structural candidate is non-live. → `STATE.md`
  (operator decision boundary), `ANTITHESIS.md` (replay ≠ live movement).
- **Exact reset-epoch overlap** — old-secondary has 10 overlapping pairs among
  23 raw epochs (up to 3 concurrent); new-primary start observations are only
  partly session-adjacent (14/28 <=60s). → `STATE.md` (disputed identity),
  `outputs/laptop-trajectory-identity-20260821/`,
  `outputs/laptop-old-secondary-overlap-20260821/`.
- **Envelope bridging** — 235/570 new-primary intervals span 2+ reset epochs;
  this is WHY the 8.180M/7.846M comparison is contaminated. → `STATE.md`
  (Disputed), `STATUS.md` (DERIVED).
- **Bengalfox stratum** — separate named-limit; its 40 secondary resets were
  folded into the published 63-reset scope statistic. Burn identities are NOT
  contaminated; the scope narrative number IS. → `STATE.md` (Disputed).
- **Harness medians** — nearest-rank vs conventional median (2.05x vs 1.83x);
  qualitative conclusion (amplification exists, no clean July-12 coincidence)
  survives. → `STATUS.md` (DERIVED).
- **Freeze** — revoked as analytical authority; pipeline virtues retained.
  → `STATE.md` (Superseded), `handoff/2026-08-20-laptop-freeze/`.
- **Desktop inherited pipeline + direct regime output** — base compact ledger
  at `outputs/desktop-20260821-124639/`; Pass 2 at
  `outputs/desktop-pass2-v2-rejections-explicit/`; context-fixed Pass 3 at
  `outputs/desktop-final-v3-context-fixed/`; direct chronology/regime report at
  `outputs/desktop-regime-characterization-v3-tuples-workloads/`. It retains
  exact raw reset tuples and per-session workload rows. Early desktop records
  omit `limit_id` and `plan_type`, retained as explicit null components. The
  earliest observed null/null + 299/10079 regime has severe reset-epoch
  overlap, so it is not a clean numeric baseline. → `STATE.md`, `NOTEPAD.md`.
- **Public casebook boundary** — derived outputs, state history, methodology,
  and public external-context material are publishable under explicit operator
  direction. Only raw installation trees `evidence/artifacts/laptop/**` and
  `evidence/artifacts/desktop/**` remain private. A casebook must link its
  human claims to output artifacts and must not copy raw rollout bodies. →
  `SPEC.md` (Evidence-to-human casebook contract),
  `PUBLICATION_MANIFEST.md` (hard boundary).

## Hazard map (live)

| Hazard | Where recorded |
|---|---|
| Confirmation bias (either direction) | `ANTITHESIS.md` |
| Verifier PASS ≠ semantic validity | `ANTITHESIS.md` |
| Model context as analytical substrate | `ANTITHESIS.md` (doctrine) |
| Provenance collapse between lanes | `SPEC.md` (invariants) |
| Telemetry authority assumption | `analysis/contradiction_log.md` C-002 |
| Schema drift desktop vs laptop | `SPEC.md` (evidence model) |
| Rediscovery waste | `SPEC.md` (no repeated reparsing) |
| Frozen-tool lane hardcoding | `SPEC.md` (analytical identity) |

## What is authoritative where (one-liners)

- Why the investigation exists: `SIC.md`
- What is technically normative: `SPEC.md`
- What is true right now: `STATE.md`
- What a human should see first: `STATUS.md`
- What must never become: `ANTITHESIS.md`
- What happened, in order: `MEMORY.md`
- How it fits together: this file
- What is being actively thought: `NOTEPAD.md`
- Where everything lives: `filetree.md`
- What may become public: `PUBLICATION_MANIFEST.md`

## Next relation to build

Pass 4 is the live analytical spine. Follow `forensic_findings.md` to the
cross-regime comparison table, full-span rows, exact epoch inventory, and both
inclusive/filtered plots. Next relation: trajectory-level comparative envelopes
from those persisted rows; do not reopen public-casebook work. Screenshots of
public statements or public tweets remain a separate external-context lane.

Pass 5 is the active precision layer over Pass 4: it maps local intervals to
exact-reset candidate envelopes and attaches clustered 90% ratio bands. Follow
its Markdown report before creating another analytical method.

## Cross-model handoff relation

`handoff/2026-08-21-public-casebook-transition/HANDOFF.md` is the thick packet
for a wholly different model. It preserves task lock, public/raw boundary,
active artifacts, exact findings, invalid interpretations, tool hazards,
validation anchors, and the required first product views. It supplements—does
not replace—the live `AGENTS → STATUS → STATE → NOTEPAD → filetree → CONTEXT`
state machine.

## 14. Pass 6 full-span fragment topology (2026-08-21)

**Question:** do the three strongest individual Pass 4 0→100 displayed-percent
fragments remain isolated when their exact reset epoch is held fixed?

**Route:** `outputs/forensic-pass4-20260821/full_span_candidates.csv` +
`local_intervals.jsonl` → `tools/pass6_full_span_fragment_topology.py` →
`outputs/forensic-pass6-full-span-fragment-topology-20260821/` →
`full_span_fragment_findings.md`, `fragment_traces.csv`,
`full_span_topology_summary.csv`, `full_span_fragments.svg`.

**Result:** the 106.542M, 53.877M, and 57.659M core local spans share their
exact reset candidates with 2, 4, and 13 session fragments (maximum concurrent
2, 3, and 8). Parallel local work is 3.808M, 62.622M, and 45.757M tokens.
None is in the named replay/duplicate flags. This directly separates an
individual observed full display span from an exact-reset aggregate; it does
not decide server scope. **Next relation:** derive time-near cross-session
percentage agreement/divergence under shared exact resets from the persisted
accounting ledger, so the topology is measured rather than narrated.

## 15. Pass 7 cross-session exact-reset coherence (2026-08-21)

**Question:** after Pass 6 found overlapping same-reset fragments, how coherent
are their *displayed percentages* when different sessions report them near in
time?

**Route:** Pass 1 `accounting_events.jsonl` ledgers + replay-run inventories →
`tools/pass7_cross_session_coherence.py` →
`outputs/forensic-pass7-cross-session-coherence-20260821/` →
`cross_session_coherence_findings.md`, `coherence_summary.csv`, complete
five-second `coherence_pairs_5s.jsonl`, reset topology CSV, SVG.

**Result:** 543,748 five-second cross-session pairs across 1,794 multi-session
exact resets. Old desktop null/null primary/secondary values are highly
coherent (84.7%/93.9% exact agreement; 98.7%/100% within 1 point), while
laptop Pro Lite inclusive values are mixed/divergent and almost entirely
replay-run exposed. Filtered sensitivity is substantially more coherent but is
not declared clean. This proves a mixed client telemetry behavior, not server
scope. **Next relation:** decompose the workload/% comparison across the
replay-only, duplicate-only, both, and neither strata so the existing binary
inclusive/filtered ratio bands can be interpreted as a full contamination
sensitivity ladder.

## 16. Pass 8 four-view contamination sensitivity (2026-08-21)

**Question:** how much of every workload/% and old/new ratio is carried by the
separate named replay-run and duplicate-event signals, instead of concealing
both in one filtered column?

**Route:** Pass 4 local intervals/comparisons + Pass 5 envelope inventory →
`tools/pass8_contamination_sensitivity.py` →
`outputs/forensic-pass8-contamination-sensitivity-20260821/` → Markdown,
interval classification, stratum ladder, comparison ladder, band SVG.

**Result:** requested old-secondary → new-primary is 20.77× inclusive,
16.35× with replay only removed, 17.26× with duplicates only removed, and
16.48× with both removed (all with persisted cluster bands). Replay exposure
carries most of the observed sensitivity. **Next relation:** quantify a
separate topology sensitivity: intervals whose observation windows have no
cross-session same-exact-reset overlap versus intervals that do. Do not turn
that split into an identity claim; make it another visible measurement.

## 17. Pass 9 observed topology sensitivity (2026-08-21)

**Route:** Pass 4 local intervals + Pass 8 comparison ladder →
`tools/pass9_topology_sensitivity.py` →
`outputs/forensic-pass9-topology-sensitivity-20260821/`.

**Result:** 4,933 observed-isolated / 9,023 observed-overlapped intervals.
Old desktop secondary comparison rows are all isolated; laptop new has 146
isolated versus 3,794 overlapped inclusive rows. Isolated-only requested ratio
is 60.86× inclusive, but the overlapped ratio is absent—not zero—because there
is no old overlapped comparator. **Next:** quantify reset-time proximity/jitter
clusters before treating exact reset values as completely separate trajectories.

## 18. Pass 10 reset restamping dynamics (2026-08-21)

**Route:** both Pass 1 accounting ledgers → `tools/pass10_reset_restamping.py`
→ `outputs/forensic-pass10-reset-restamping-20260821/`.

**Result:** raw reported reset values are not uniformly fixed epochs. Old
desktop is ~48.7% restamped-remaining-stable and ~0.1% fixed-reset; laptop
strata are mixed. **Consequence:** exact-reset partition is an observation key,
not server trajectory identity. Next work must rebuild sensitivity against
remaining-time dynamics, not merge raw reset times by an arbitrary jitter rule.

## 19. Pass 11 interval reset-dynamics sensitivity (2026-08-21)

**Route:** Pass 4 local intervals + Pass 10 transition audit →
`tools/pass11_interval_reset_dynamics.py` →
`outputs/forensic-pass11-interval-reset-dynamics-20260821/`.

**Result:** old-secondary intervals have mixed/other reset dynamics evidence;
in that matched class the requested ratio is 15.37× inclusive / 14.62× both
removed, with cluster bands. Other classes lack an old comparator and correctly
remain ratio-undefined. **Next:** inspect remaining-time-level/offset
trajectories only where matched evidence exists; do not merge reset values.

## 20. Pass 12 raw-reset-independent session continuity (2026-08-21)

**Route:** two Pass 1 ledgers + replay inventories →
`tools/pass12_session_continuity.py` →
`outputs/forensic-pass12-session-continuity-20260821/`.

**Result:** continuity sensitivity reverses the requested relation to 0.34×
inclusive / 0.27× both removed because old desktop session sequences span much
more work between visible percentage changes. It has 289 explicit decrease
breaks but can bridge unseen resets. **Consequence:** neither raw-reset
partition nor reset-independent continuity can be privileged; the numerical
entitlement conclusion is now genuinely unsupported pending a server-scope or
validated trajectory model.

## 21. Pass 13 consolidated signed findings (2026-08-21)

**Route:** Pass 4 comparison + Pass 11 matched dynamics + Pass 12 continuity
→ `tools/pass13_consolidate_findings.py` →
`outputs/forensic-pass13-consolidated-findings-20260821/`.

**Result:** direct local constructions produce opposite signs; numerical
entitlement direction is unsupported, while structural/workload/replay/reset
field findings remain. This is the local-telemetry stopping surface. Further
progress requires a new external/server evidence lane or explicit controlled
experiment authority, not another local rekeying.

## 22. Pass 4–13 continuity audit

All forensic output package manifests/declarations, active tools, and all ten required state surfaces passed structural presence/parse checks. → local continuity is intact; Pass 13 remains the substantive stopping surface.

## 23. Operator correction — script-only local completion before external context

**Authority:** current operator instruction supersedes the Pass 13 suggested
external branch. Do not ingest screenshots/public statements yet; they are last
context, not primary quota evidence. Continue deterministic script/cross-
reference analysis of retained derived data. The next gap is a script-generated
coverage map of every retained ledger field, analytical use, and unresolved
measurement surface; only then decide whether internal analytical visuals are
the next productive layer.

## 24. Pass 14 scripted ledger coverage inventory (2026-08-21)

**Route:** both derived Pass 1 ledgers + active tool sources →
`tools/pass14_field_coverage.py` →
`outputs/forensic-pass14-field-coverage-20260821/`.

**Result:** 27 flattened field paths per lane, all lexically touched by active
scripts; no candidate lexical field gap. This does not prove semantic closure,
but supports a next **script-generated analytical visual/cross-reference**
layer. No screenshots/public context yet.

## 25. Current laptop-move handoff

`HANDOFF.md` is the resume packet: Pass 13 signed matrix, Pass 14 coverage, script-only rule, raw boundary, visual next action, and VS Code checkpoint procedure.

## 26. Git remote diagnostic

Live remote is 0 ahead; local `main` is 1 ahead (`91c743e`) with later work uncommitted. → use normal VS Code commit/push; no force pull/rebase/reset. `HANDOFF.md` contains exact detail.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.

## 27. GitHub checkpoint pushed

`main` and `origin/main` are synchronized after the final handoff push. Pass 7 complete 243.32 MB audit remains local/ignored due GitHub hard limit and has a public publishing exception note. → no pull/force/rebase needed.
