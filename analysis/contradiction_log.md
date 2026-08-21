# Contradiction Log — SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY

| ID | Claim A | Claim B / Rival Explanation | Current Handling |
|:---|:---|:---|:---|
| C-001 | Usage limits, quota denominators, accounting, reset behavior, or telemetry materially changed over time without clear user disclosure. | Observed differences may be attributable to disclosed release notes, plan/tier differences, feature gating, or incidental drift. | Keep both live; anchor versions and recover disclosure baseline before synthesis. |
| C-002 | Local telemetry and state records are authoritative evidence of accounting behavior. | Client-side telemetry is an echo of server-side accounting and may lag, sample, or misrepresent authoritative state. | Treat local records as evidence of the client-visible accounting surface, not as server-authoritative truth, until corroborated. |
