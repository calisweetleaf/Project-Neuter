# PUBLICATION MANIFEST — Project Neuter

Classification of repository artifacts for publication. Generated 2026-08-21
during publication-prep checkpoint. Raw evidence remains PRIVATE under all
circumstances; this manifest is not an authorization to change that.

**Legend:**

- `PUBLIC` — safe to publish as-is.
- `PRIVATE` — never published; contains raw evidence, derived forensics, or
  private working state.
- `REDACTED_PUBLIC` — publishable after sanitization of operator-private
  material.
- `NOT_YET_PUBLIC` — not currently sensitive, but premature: unstable,
  pre-review, or tied to unresolved analysis. Publish later, deliberately.

## Root documentation

| Artifact | Class | Reason |
|---|---|---|
| `README.md` | PUBLIC | Public-facing presentation; provisional status stated; no raw data. |
| `STATUS.md` | PUBLIC | Condensed scientific state; uncertainty explicit. |
| `AGENTS.md` | PUBLIC | Navigation/doctrine; contains no evidence content. |
| `SPEC.md` | PUBLIC | Normative identity and invariants. |
| `ANTITHESIS.md` | PUBLIC | Failure grammar; no evidence content. |
| `SIC.md` | REDACTED_PUBLIC | Contains SSDS framing and TIM entries; check for operator-identifying detail before publishing. |
| `filetree.md` | PUBLIC | Topology + public/private boundary. |
| `PUBLICATION_MANIFEST.md` | PUBLIC | This file. |
| `collection_gaps.md` | NOT_YET_PUBLIC | Bootstrap-era OIR list; now mirrored in SIC.md §XIII. Superseded in place; publish only after pruning or replacing. |
| `project-neuter.zip` | PRIVATE | Local snapshot archive; contains unknown mixed content. |

## Living-codebase state (private by design)

| Artifact | Class | Reason |
|---|---|---|
| `STATE.md` | PRIVATE | Exact runtime truth; contains internal disputed-findings detail and evidence pointers. |
| `MEMORY.md` | PRIVATE | Chronological decisions/discoveries, including operator context. |
| `CONTEXT.md` | PRIVATE | Relational index over private memory. |
| `NOTEPAD.md` | PRIVATE | Active working cognition; never public. |

## Analysis frames

| Artifact | Class | Reason |
|---|---|---|
| `analysis/actor_profile.md` | NOT_YET_PUBLIC | Bootstrap-era; needs review for framing quality. |
| `analysis/contradiction_log.md` | PUBLIC | Rival-hypothesis ledger; already evidence-disciplined. |
| `analysis/incentive_matrix.md` | NOT_YET_PUBLIC | Speculative frames; publish only after alignment with current findings. |
| `analysis/scenarios.md` | NOT_YET_PUBLIC | Bootstrap scenarios; superseded by updated SIC.md §XII. |
| `analysis/tim.md` | NOT_YET_PUBLIC | Bootstrap TIM; superseded by SIC.md §III. |
| `analysis/topology.md` | NOT_YET_PUBLIC | Seed topology; stale (SRC statuses outdated). |
| `sources/source_matrix.md` | NOT_YET_PUBLIC | Bootstrap grading; superseded by SIC.md §X. |

## Tooling

| Artifact | Class | Reason |
|---|---|---|
| `tools/codex_forensics.py` | PUBLIC | Active runner; stdlib-only; contains no paths or secrets (verified). |
| `tools/pass3_finalize_laptop.py` | NOT_YET_PUBLIC | Analysis under revision (disputed estimator, laptop-hardcoded constants). |
| `tools/pass2_harden_accounting.py` | NOT_YET_PUBLIC | Superseded conclusions. |
| `tools/codex_forensics_agents.py` | NOT_YET_PUBLIC | Superseded skeleton; reference only. |

## Evidence and outputs (hard boundary)

| Artifact | Class | Reason |
|---|---|---|
| `evidence/` (all lanes, all subdirs) | PRIVATE | Operator's real Codex session data: prompts, session IDs, filesystem paths, usage records. Never public, never committed. |
| `evidence/hashes.sha256` | PRIVATE | Evidence hash manifest (bootstrap-empty; per-run hashes in outputs). |
| `outputs/` (all runs incl. `laptop-final/`, `pass2-final/`, Pass 1) | PRIVATE | Derived forensics contain session IDs, usage values, and identifiers. |
| `archive/` (zip + reference script) | PRIVATE | Original intake material; unknown mixed content. |
| `handoff/` (all packets) | PRIVATE | Internal restart packets. |
| `.commandcode/` | PRIVATE | Local agent state (taste). Not publication material. |
| `data/code_analysis/` | PRIVATE | Empty reserved dir; ignore. |

## Privacy review findings (2026-08-21)

- **Tools:** no absolute `/home/...` paths, no secrets, no API-key patterns
  (grep-verified).
- **Public-candidate docs:** no session IDs, prompts, or usage values
  embedded; the only identifiers in public candidates are the case ID and
  generic descriptions.
- **`.gitignore`:** existing rules already exclude `evidence/`, `outputs/`,
  `archive/`, `*.zip`, and private state files. No safety defect found; no
  change required at this time.
- **Residual risk:** `SIC.md` and `analysis/` frames contain SSDS case
  framing; review wording before any public push (REDACTED_PUBLIC /
  NOT_YET_PUBLIC accordingly).

## Publication gate (when the time comes)

1. Operator review of all PUBLIC / REDACTED_PUBLIC surfaces.
2. Sanitize `SIC.md` if SSDS framing is to remain internal.
3. Confirm `.gitignore` intact at repository initialization time.
4. Publish docs + tools only. Nothing under `evidence/`, `outputs/`,
   `archive/`, `handoff/`, or private state surfaces.
