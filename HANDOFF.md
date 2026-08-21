# Project Neuter — Laptop-Move Handoff

**Created:** 2026-08-21  
**Reason:** operator is moving the laptop; resume without re-orientation.  
**Repository:** `SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY`  
**Git state at handoff:** `main...origin/main`; **no Git action was performed by Codex.**

## Git diagnostic update (2026-08-21)

The GitHub 100 MB rejection was resolved without force push or evidence deletion. The oversized derived audit was removed from the public Git index only, retained locally, and documented with `PUBLISHING_EXCEPTION.md`. The reconstructed public snapshot was pushed successfully:

```text
origin/main and local main are synchronized after the final handoff push
working tree = clean
```

Do not force-pull/rebase/reset. The ignored 243.32 MB local audit remains at the Pass 7 output path and is not an analytical exclusion.

---

## One-minute resume route

Read, in order:

```text
AGENTS.md → STATUS.md → STATE.md → NOTEPAD.md → filetree.md → HANDOFF.md
```

Then go directly to the named current artifact:

```text
outputs/forensic-pass14-field-coverage-20260821/field_coverage_findings.md
```

Do **not** cold-reparse raw evidence. Do **not** reopen the laptop or desktop
extraction pipeline. Do **not** use screenshots, tweets, Tibo statements,
web material, or public HTML yet.

---

## Operator instructions that remain binding

1. **Raw evidence is immutable and private:**
   `evidence/artifacts/laptop/**` and `evidence/artifacts/desktop/**` must
   never be edited, staged, committed, copied into reports, or published.
2. **All analysis remains script-first.** Use deterministic scripts and
   persisted derived outputs. Do not substitute model reasoning for the
   analytical substrate.
3. **Screenshots/public statements are last.** They are contextual evidence,
   not current input to the quota/accounting lane.
4. **No more local entitlement estimator variants.** The existing local
   constructions produce opposite signs. Further partition proliferation is
   methodology churn, not progress.
5. **Internal analytical visuals are now allowed** only when generated
   deterministically from existing derived outputs. This is not public HTML,
   casebook work, or screenshot ingestion.
6. **No Git action has yet been performed.** The operator may commit/push via
   VS Code after reviewing the staged scope.

---

## Current substantive finding — do not distort it

The retained local telemetry establishes structural and workload facts, but it
does **not** establish numerical entitlement direction across the selected
historical/later comparison.

The requested comparison is:

```text
desktop historical secondary 10079-minute regime
                    →
laptop later primary 10080-minute regime
```

Measurement unit throughout: **workload tokens per locally observed displayed
percentage movement**, not entitlement.

| Construction | Ratio (laptop-new / desktop-old) | Interpretation |
|---|---:|---|
| Pass 4 raw-reset keyed, inclusive | 20.77× | laptop-new higher under raw reset partition |
| Pass 4 raw-reset keyed, replay+duplicate sensitivity | 16.48× | laptop-new higher under same partition |
| Pass 11 matched mixed/other reset dynamics, inclusive | 15.37× | laptop-new higher in evidence-matched class |
| Pass 11 matched class, replay+duplicate sensitivity | 14.62× | laptop-new higher in matched class |
| Pass 12 reset-independent session continuity, inclusive | 0.34× | desktop-old higher under continuity construction |
| Pass 12 continuity, replay+duplicate sensitivity | 0.27× | desktop-old higher under continuity construction |

**Correct conclusion:** the sign of the numerical local-accounting comparison
is partition-dependent. It must not be converted into a quota-cut/no-cut or
entitlement-direction claim.

Canonical compact artifact:

```text
outputs/forensic-pass13-consolidated-findings-20260821/
├── consolidated_findings.md
├── findings_sign_matrix.csv
├── findings_sign_matrix.svg
└── manifest.json
```

---

## Established facts that remain valid

- Historical desktop and later laptop rate-limit configurations differ
  structurally.
- The oldest desktop regime includes **430,441,194 measured primary-event
  workload tokens across eight sessions**.
- Replay/restamp exposure exists and materially affects laptop-inclusive views.
- Same-reset observations overlap across sessions and can be either visibly
  coherent or divergent.
- The reported reset field is mixed fixed/restamped client telemetry. On old
  desktop null/null primary-299 and secondary-10079, **48.7%** of consecutive
  same-session transitions are restamped/remaining-stable and only **0.1%**
  are fixed-reset.
- Therefore raw reset timestamp is an observation field, not a default
  server trajectory identity.

---

## Completed forensic chain

| Pass | Tool | Core output / result |
|---:|---|---|
| 4 | `tools/pass4_forensic_findings.py` | Cross-lane ledger, inclusive/filtered workload-% comparisons, chronology, topology, audit layer. |
| 5 | `tools/pass5_trajectory_envelopes.py` | Exact-reset envelope sensitivity and clustered ratio bands. |
| 6 | `tools/pass6_full_span_fragment_topology.py` | Full observed display spans have concurrent same-reset fragments. |
| 7 | `tools/pass7_cross_session_coherence.py` | 543,748 five-second cross-session pairs; mixed coherence/divergence. |
| 8 | `tools/pass8_contamination_sensitivity.py` | Four-view replay/duplicate sensitivity ladder. |
| 9 | `tools/pass9_topology_sensitivity.py` | Observed isolated vs overlapped interval sensitivity. |
| 10 | `tools/pass10_reset_restamping.py` | Reported reset is mixed fixed/restamped field. |
| 11 | `tools/pass11_interval_reset_dynamics.py` | Matched reset-dynamics numerical subset. |
| 12 | `tools/pass12_session_continuity.py` | Raw-reset-independent continuity sensitivity; reverses comparison sign. |
| 13 | `tools/pass13_consolidate_findings.py` | Signed local-accounting matrix and local-evidence stopping boundary. |
| 14 | `tools/pass14_field_coverage.py` | 27 derived-ledger fields per lane; no active-script lexical field gaps. |

Each package was compiled/rebuilt deterministically and source-manifest checked
when landed. The Pass 4–13 package/declaration/tool/state-surface continuity
audit passed; Pass 14 independently passed deterministic/source validation.

---

## Exact current next action

The next permitted work is an **internal deterministic analytical visual
synthesis** from existing derived outputs—not a presentation page.

It should use scripts to show:

1. chronology and observed regime configurations;
2. concrete desktop historical workload and session evidence;
3. replay/duplicate contamination ladder;
4. same-reset topology/coherence and fixed/restamped reset dynamics;
5. the Pass 13 signed contradiction matrix;
6. the evidence boundary: structural findings established, numerical
   entitlement direction unresolved from local telemetry alone.

It must not add a new estimator, hide the opposing-sign Pass 12 result, ingest
screenshots, or claim entitlement/capacity.

---

## VS Code push checkpoint — operator procedure

Yes, this is a good checkpoint to commit/push **through VS Code**. The remote
already exists:

```text
origin = git@github.com:calisweetleaf/Project-Neuter.git
branch = main tracking origin/main
```

The raw trees are confirmed ignored by `.gitignore`:

```text
/evidence/artifacts/desktop/
/evidence/artifacts/laptop/
```

Before committing in Source Control:

1. Review the staged list. It should include the public docs, `tools/`,
   `outputs/`, and this `HANDOFF.md` as intended.
2. Confirm it contains **no** `evidence/artifacts/desktop/**` or
   `evidence/artifacts/laptop/**` paths.
3. Prefer one coherent checkpoint commit, e.g.:

   ```text
   Project Neuter: consolidated script-only forensic analysis through Pass 14
   ```

4. Push `main` to `origin`.

Do not let the size of the derived-output set cause omission of the manifests,
Markdown reports, CSVs, JSONL audit layers, or SVGs; those are the public
forensic record. The only hard exclusion is raw installation evidence.

---

## Required continuity surfaces

These are synchronized at handoff:

```text
README.md
AGENTS.md
MEMORY.md
CONTEXT.md
STATE.md
SPEC.md
STATUS.md
NOTEPAD.md
PUBLICATION_MANIFEST.md
filetree.md
HANDOFF.md  ← this packet
```

Do not treat this packet as newer authority than a subsequent explicit operator
correction. Current code, persisted artifacts, and direct evidence remain
higher authority.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.
