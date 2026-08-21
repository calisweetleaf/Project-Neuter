# SOURCE MATRIX — Admiralty Code Grading

| SOURCE ID | DESCRIPTION | RELIABILITY (A-F) | CREDIBILITY (1-6) | CONFLICT? | NOTES |
|:---|:---|:---|:---|:---|:---|
| SRC-001 | Current Codex installation, kept updated through releases. Preserved local logs, sessions, telemetry/local telemetry records, and local state. Exact path pending operator declaration. | F | 6 | Pending | Declared for intake; not yet ingested or hashed. Grades provisional until read-only collection. |
| SRC-002 | Preserved Codex installation, lineage frozen at the Codex 5.3 era. Historical baseline predating the current limit regime. Preserved local logs, sessions, telemetry/local telemetry records, and local state. Exact path pending operator declaration. | F | 6 | Pending | Declared for intake; not yet ingested or hashed. Grades provisional until read-only collection. |

## Grading policy at initialization

- No source is graded above provisional (F/6) until it is collected into `evidence/`, hashed into `evidence/hashes.sha256`, and its contents observed directly.
- Operator-provided local artifacts are treated as first-class evidence with respect to their contents once ingested; their *provenance claims* (version boundaries, update lineage) still require internal corroboration (version strings, file timestamps, release anchoring).
- Cross-casefile note: SSDS-SIC-20260725-EIDOLON_AI_INDUSTRY_COLLAPSE seed includes usage-limit regression signals. Relationship to this case will be evaluated at intake; no evidence is shared between casefiles without XREF entries in both SICs.
