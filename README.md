# Project Neuter

<div align="center">

<svg width="720" height="180" viewBox="0 0 720 180" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="neuterGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#667eea;stop-opacity:1" />
      <stop offset="50%" style="stop-color:#764ba2;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#f093fb;stop-opacity:1" />
    </linearGradient>
    <filter id="neuterGlow">
      <feGaussianBlur stdDeviation="3.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect width="720" height="180" fill="#0d1117" rx="14"/>
  <rect x="1" y="1" width="718" height="178" fill="none" stroke="#1e2430" stroke-width="1" rx="14"/>
  <text x="360" y="82" font-family="'Courier New', monospace" font-size="44" fill="url(#neuterGrad)" text-anchor="middle" filter="url(#neuterGlow)" font-weight="bold" letter-spacing="10">PROJECT NEUTER</text>
  <text x="360" y="118" font-family="'Courier New', monospace" font-size="13" fill="#8b949e" text-anchor="middle" letter-spacing="2">OpenAI Codex Usage-Limit Forensics</text>
  <text x="360" y="140" font-family="'Courier New', monospace" font-size="11" fill="#484f58" text-anchor="middle">SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY</text>
  <line x1="220" y1="156" x2="500" y2="156" stroke="#21262d" stroke-width="1"/>
  <text x="360" y="172" font-family="'Courier New', monospace" font-size="9" fill="#2d333b" text-anchor="middle" letter-spacing="6">SOMNUS SOVEREIGN SYSTEMS</text>
</svg>

<p>
  <img src="https://img.shields.io/badge/Status-Active%20Investigation-667eea?style=for-the-badge" alt="Status"/>
  <img src="https://img.shields.io/badge/Laptop-Extraction%20Complete-28c840?style=for-the-badge" alt="Laptop"/>
  <img src="https://img.shields.io/badge/Laptop-Analysis%20Under%20Revision-febc2e?style=for-the-badge" alt="Analysis"/>
  <img src="https://img.shields.io/badge/Desktop-Analyzed-28c840?style=for-the-badge" alt="Desktop"/>
  <img src="https://img.shields.io/badge/Evidence-Local%20Only-ff5f57?style=for-the-badge" alt="Evidence"/>
</p>

> **THIS IS AN ACTIVE INVESTIGATION.**
> **CURRENT RESULTS ARE PROVISIONAL.**
> **THE PROJECT IS NOT CLAIMING THAT A QUOTA CUT HAS OR HAS NOT BEEN PROVEN.**

</div>

---

## What this is

Project Neuter is an evidence-first forensic reconstruction of OpenAI Codex
usage-limit, quota-accounting, reset, and telemetry behavior across retained
historical local evidence from two independent installations (a laptop and a
desktop, ~3 GB of retained rollout JSONL spanning roughly 2025-09 through
2026-08).

The mission is **to measure the system and report what the evidence
supports** — not to prove a quota cut happened, and not to prove it didn't.
Findings are classified as **OBSERVED**, **DERIVED**, or **HYPOTHESIS**, and
contradictory evidence is preserved, never discarded.

## Why this investigation exists

Multiple Codex users reported materially worse effective usage limits over
time. The operator retained unusually deep local telemetry because both Codex
installations were modified early in their lifetimes to keep logs, sessions,
and state instead of rotating them away. That makes a differential forensic
reconstruction possible — one lane holding the historical baseline (desktop),
one holding the modern regime (laptop) — without relying on recollection,
screenshots, or present-day-only measurements.

Suspicion is a starting hypothesis, not evidence. Both outcomes — "the data
supports a material undisclosed change" and "the data does not" — are valid
results of this project.

## Evidence scale

| Lane | Size | Rollout files | Retained period | Role |
|---|---|---|---|---|
| `evidence/artifacts/laptop/` | ~1.2 GB | 453 JSONL | 2026-05 → 2026-08 | modern regime |
| `evidence/artifacts/desktop/` | ~1.7 GB | 311 JSONL | 2025-09 → 2026-08 | historical baseline |

Lane labels are provenance only — analytical regimes come from the data.
Both lanes have completed extraction and consolidated derived-ledger analysis; the current work measures the remaining accounting/topology uncertainties (see findings package).

## What has actually been observed (laptop lane)

These are current defensible observations — the strongest claims this project
is willing to stand behind today:

- **A rate-limit/accounting topology change at `2026-07-12T19:15:48Z`:**
  primary window 300 min + secondary 10080 min became primary 10080 min +
  secondary null (Pro Lite, `limit_id=codex`), propagating across live
  sessions over ~77 minutes. OBSERVED.
- **Broader workload/session amplification** across the laptop period
  (conventional median ~7.2M → ~13.2M tokens/session over ±7 active days).
  It does not temporally coincide cleanly with the July 12 topology change.
- **Integer-quantized reporting:** `used_percent` is strictly integer 0–100
  in every observation — sub-percent precision does not exist in this data.
- **Concurrent stale/racy observations:** same-reset percent oscillation
  (e.g. 74↔75 within one second) from multiple client streams.
- **Replayed/restamped accounting snapshots:** token_count sequences from
  earlier sessions reappear byte-identically inside later rollouts with new
  timestamps.
- **Multiple reset trajectories beneath one nominal limiter tuple:** the
  tuple `(limit_id, plan_type, role, window_minutes)` does not uniquely
  identify a reset trajectory — up to four concurrent trajectories were
  observed under one tuple.
- **`codex_bengalfox` / `GPT-5.3-Codex-Spark` is a distinct named-limit
  stratum** with its own reset inventory, separate from the plain `codex`
  counter.

## Methodology philosophy

- **Streaming, not loading** — evidence is processed one record at a time;
  never the whole corpus in RAM.
- **One lane per run** — `--lane laptop` / `--lane desktop`; laptop first.
- **Four dense agents** — SessionReconstructor, Accounting, Regime, Verifier.
  No agent proliferation without evidence.
- **No silent drops** — every unparseable line and rejected interval is
  recorded with a reason.
- **Epistemic grammar** — OBSERVED / DERIVED / HYPOTHESIS separation.
- **Doctrine:** every quantitative or structural finding must follow
  `raw evidence → deterministic tool → persisted derived artifact →
  verification → interpretation`. Model context is never the analytical
  substrate.

## What is NOT being claimed

- A quota cut has NOT been proven.
- A quota cut has NOT been disproven.
- Client-visible percentages are NOT assumed to equal server-side nominal
  entitlement.
- The July 12 topology change is NOT claimed to be a quota cut — it is an
  observed accounting-structure change whose entitlement meaning is
  unresolved.
- Specific numbers previously circulated internally (e.g. ~8.180M vs ~7.846M
  tokens per 1%) were produced by an estimator now known to bridge distinct
  reset trajectories. **They are contaminated as published and are not
  presented here as findings.**

## Current status

- **Laptop raw extraction:** COMPLETE, integrity-verified (streaming,
  69,489 token_count events, verifier PASS, hashes match freeze manifest).
- **Laptop analysis:** PARTIALLY VALID / SCIENTIFIC FREEZE REVOKED. An
  external audit of the frozen methodology was independently reproduced;
  its identity model, scope statistics, and some harness statistics are
  known-insufficient (see `STATUS.md` / `STATE.md`).
- **Desktop:** inherited pipeline, direct regime characterization, and Pass 4
  consolidated accounting are COMPLETE enough for quantified comparison.
- **Forensic findings:** ACTIVE at `outputs/forensic-pass4-20260821/`.
  It contains the current Markdown findings report, CSV/JSONL audit layer,
  timeline, and inclusive/filtered workload-percentage plots.
- **Pass 6 topology:** the three individual observed laptop 0→100 primary-300
  display spans share exact reset candidates with 2, 4, and 13 additional
  session fragments; parallel local workload is 3.808M, 62.622M, and 45.757M
  tokens. This is direct evidence that a local full display span is not
  automatically an isolated account window.
- **Pass 7 coherence:** 543,748 cross-session pairs under shared exact reset
  candidates show both highly coherent historical desktop snapshots and mixed,
  heavily replay-exposed laptop snapshots. A same reset value therefore does
  not force one client-visible percentage state.
- **Pass 8 filter sensitivity:** the requested old-secondary/new-primary
  workload-per-percent ratio is 20.77× inclusive, 16.35× with replay-run
  exposure removed, 17.26× with exact duplicates removed, and 16.48× with
  both removed. The full four-view bands are persisted; none is misnamed as
  entitlement capacity.
- **Pass 9 topology sensitivity:**- **Pass 10 reset dynamics:** raw reset timestamps are mixed fixed/restamped client fields; old desktop is 48.7% restamped-remaining-stable, so raw reset equality is not server trajectory identity.
 4,933 local intervals have no retained
  cross-session same-reset overlap; 9,023 do. The historical desktop-secondary
  comparator is entirely in the former category, while laptop-new is dominated
  by the latter, so these remain visibly separate measurements.
- **Public casebook:** FROZEN at v1.1 pending stable forensic conclusions.

## Current quantified findings

Pass 4 measures both immutable Pass 1 ledgers without pretending that every
nominal label is one global counter. It reports an inclusive view and an
evidence-backed filtered sensitivity view (known replay-run sessions plus exact
duplicate events removed), with topology contamination still visible.

- **207,741** role observations; **25,820** exact reset epochs; **13,956**
  local movement intervals; **22** explicit fragment breaks; **14** observed
  configurations.
- Oldest desktop 299/10079 configuration: **430,441,194** measured
  primary-event workload tokens across 8 sessions.
- Requested desktop-old secondary 10079 → laptop-new primary 10080 comparison:
  **40,748 → 846,246 tokens per displayed percent** inclusive (**20.768×**),
  and **40,748 → 671,488** filtered (**16.479×**). This is a measured
  workload/display relationship, not an entitlement claim; role and scope
  equivalence remain explicitly unresolved.
- Three monotonic, non-replay/non-duplicate observed laptop primary-300
  0→100 displayed-percent spans carry **106.542M**, **53.877M**, and
  **57.659M** tokens. Their nominal topology still has 19 overlap pairs and
  maximum concurrency 3, so they are full observed spans—not silently renamed
  account capacity.
- **Pass 5 trajectory bands:** clustered 1,000-resample comparison bands keep
  the requested desktop-old secondary 10079 → laptop-new primary 10080 ratio
  at **17.24–25.08× inclusive** and **12.40–21.72× filtered** (90% bands).
  These quantify fragment heterogeneity while retaining role/scope boundaries.

## The central unresolved question

> **What server-side accounting semantics map model/harness work onto
> reported Codex usage percentages, and did effective or nominal entitlement
> materially change?**

Secondary unresolved items: whether the old weekly-secondary and new
weekly-primary counters are scope-equivalent; what the bengalfox/Spark
stratum meters; and the correct deterministic treatment of replayed
snapshots in burn estimation.

## Findings superseded, and why

- **"Per-stream weekly" scope (Pass 2):** superseded when same-reset
  oscillation and shared reset clusters showed concurrent observation of a
  shared counter. The replacement "account-wide" reading was itself then
  shown insufficient — concurrent distinct reset trajectories and replayed
  snapshots mean the nominal tuple does not prove trajectory identity.
- **"Harmonic mean" terminology:** sum(tokens)/sum(delta_pct) is an
  aggregate (weighted) slope, not a harmonic mean.
- **The frozen-methodology authority (Pass 3 freeze):** revoked after the
  audit. The pipeline virtues (streaming, artifact discipline, no silent
  drops, mechanical verifier) remain; the analytical content does not.

## Repository map

| File | Purpose |
|---|---|
| `README.md` | This public-facing presentation |
| `STATUS.md` | Fastest human answer to "where is Project Neuter right now" |
| `SIC.md` | Sovereign Intelligence Casefile — the authority root |
| `SPEC.md` | Normative technical identity: evidence model, architecture, invariants |
| `AGENTS.md` | Runtime navigation and state-transition grammar for operators |
| `ANTITHESIS.md` | Negative space / failure grammar |
| `filetree.md` | Repository topology (consult before wandering) |
| `PUBLICATION_MANIFEST.md` | Publication classification of every artifact |
| `analysis/` | Contradiction log, scenarios, actor/incentive frames |
| `sources/` | Source matrix and evidence grading |
| `tools/codex_forensics.py` | Streaming four-agent forensic runner (one lane per run) |
| `tools/pass3_finalize_laptop.py` | Canonical-run finalizer (analysis under revision) |
| `tools/pass2_harden_accounting.py` | Pass 2 hardening (conclusions superseded) |
| `tools/codex_forensics_agents.py` | Earlier skeleton — reference only |
| `archive/` | Original intake archives — local only, not pushed |

## Raw evidence privacy policy

`evidence/artifacts/desktop/` and `evidence/artifacts/laptop/` contain the
operator's real retained Codex session data — prompts, session contents,
filesystem paths, and identifiers. **They are never committed and never
public.** The repository as published contains tooling, documentation,
analysis, and methodology only. Derived outputs (`outputs/`) are also
local-only. `PUBLICATION_MANIFEST.md` classifies every artifact.

## Roadmap

1. **Methodology revision (current):** design a trajectory-identity-aware
   burn estimator — reset-epoch-exact keying with session-level jitter
   pairing and a deterministic replay-exclusion rule — then operator review.
2. **Desktop lane:** apply the revised methodology to the historical
   baseline.
3. **Cross-lane comparison:** regime and accounting differential between the
   two eras, against a recovered disclosure baseline.
4. **Publication:** present whatever the evidence supports — in either
   direction.

## Reproducibility philosophy

Every quantitative claim must be regenerable: a deterministic stdlib-only
tool over immutable raw evidence writes a persisted derived artifact; a
mechanical verifier checks the run; interpretation is written against the
artifact, not against model memory. `outputs/<run-id>/` is self-contained —
a later visualization or audit must be able to work from it alone without
reparsing raw evidence.

---

<div align="center">

<svg width="400" height="48" viewBox="0 0 400 48" xmlns="http://www.w3.org/2000/svg">
  <rect width="400" height="48" fill="#0d1117" rx="6"/>
  <line x1="60" y1="24" x2="170" y2="24" stroke="#21262d" stroke-width="1"/>
  <line x1="230" y1="24" x2="340" y2="24" stroke="#21262d" stroke-width="1"/>
  <text x="200" y="28" font-family="'Courier New', monospace" font-size="10" fill="#484f58" text-anchor="middle" letter-spacing="3">SOMNUS SOVEREIGN SYSTEMS</text>
</svg>

</div>

- **Pass 11 reset-dynamics sensitivity:** the matched mixed/other reset-behavior class still yields 15.37× inclusive and 14.62× both-filtered old-secondary/new-primary workload-per-% ratios; unmatched classes are shown as absent, never fabricated.

- **Pass 12 continuity sensitivity:** removing raw-reset partition reverses the old-secondary/new-primary workload/% relation to 0.34× inclusive and 0.27× filtered. Neither partition is privileged; a numerical entitlement sign is not stable.

- **Pass 13 consolidated finding:** local-accounting partitions yield opposite signs, so no numerical entitlement direction is established. The signed matrix and exact resolution requirements are persisted separately from the still-valid structural findings.
- **Evidence-order rule:** retained telemetry is analyzed by deterministic scripts first. Screenshots, tweets, and public statements are deferred contextual evidence, not input to the current accounting lane.

- **Continuity audit:** Pass 4–13 output packages, declared artifacts, active tools, and all ten state surfaces passed a final local structural audit.

- **Pass 14 coverage:** all 27 flattened derived-ledger field paths in each lane have active-script touchpoints. This supports internal script-generated analytical visuals next; it does not reopen public/screenshot work.

- **Laptop-move handoff:** `HANDOFF.md` is the current thick resume packet and VS Code push checkpoint; it preserves the Pass 13/14 state and raw-evidence boundary.

- **Git diagnostic:** live `origin/main` is not ahead; local `main` is one commit ahead (`91c743e`) and later forensic work is uncommitted. VS Code should commit the current public snapshot, then push—never force-pull/rebase/reset.

**GitHub-size publishing exception:** the complete Pass 7 five-second pair audit (`coherence_pairs_5s.jsonl`, 243.32 MB) remains locally retained but is intentionally excluded from GitHub because of the 100 MB hard limit. It is documented by `outputs/forensic-pass7-cross-session-coherence-20260821/PUBLISHING_EXCEPTION.md`; this is transport-only, never analytical exclusion.

- **Git checkpoint pushed:** public script-only forensic snapshot was first pushed at `f2b2a84` and is now followed by synchronized documentation/handoff commits. The only omitted GitHub artifact is the retained local 243.32 MB Pass 7 pair audit, documented as a transport exception.
