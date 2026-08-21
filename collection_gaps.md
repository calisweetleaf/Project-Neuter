# Collection Gaps & Open Intelligence Requirements — SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY

## Tool/Capability Limitations

- Bootstrap ingested nothing and built no forensic tooling, per operator scope for this step.
- Read-only intake procedure is not yet designed; no files from either source installation have been copied or observed.
- No live network probing is authorized at OBSERVE (Level 1).

## Open Intelligence Requirements (OIRs)

1. **OIR-1:** Declare and verify both installation paths; anchor each lineage with version strings (current-release vs. 5.3-era) before any file is copied.
2. **OIR-2:** Design and execute a read-only intake procedure — zero writes into either source installation; copy-then-hash into `evidence/`.
3. **OIR-3:** Recover release notes / changelogs covering usage-limit and quota-accounting behavior between the 5.3 era and the current release to establish the disclosure baseline.
4. **OIR-4:** Map local state files encoding usage limits, quota denominators, accounting/reset behavior, and telemetry counters in each installation.
5. **OIR-5:** Evaluate cross-reference relationship with SSDS-SIC-20260725-EIDOLON_AI_INDUSTRY_COLLAPSE (usage-limit regression signals in EIDOLON seed); no evidence copied between casefiles.

## Tooling Prepared (not yet run)

- `codex_forensics_agents.py` — four dense agents (EvidenceGraphAgent, AccountingAgent, HistoricalDiffAgent, VerifierAgent) over a shared-context contract. Intake directories `evidence/artifacts/desktop/` and `evidence/artifacts/laptop/` ready for `history.jsonl`, `session_index.jsonl`, and `rollouts/` JSONL trees.
- Waiting on the actual rollout data. Once ingested, real schemas get inspected and extraction logic finished in one targeted pass (extension points: `JOIN_KEY_CANDIDATES`, `KEY_CONCEPT_MAP`, `_classify_accounting_record`, `_semantic_change_check`).
- Analysis has NOT been run.

## Next Intake Step

- Operator declares exact paths of the two Codex installations (SRC-001 current, SRC-002 5.3-era).
- Analyst designs read-only intake, captures file inventories + hashes, copies into `evidence/artifacts/` under a frozen snapshot, records every hash in `evidence/hashes.sha256`.
