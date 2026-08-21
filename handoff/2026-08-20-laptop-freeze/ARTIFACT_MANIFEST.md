# ARTIFACT MANIFEST — Canonical Laptop Run (outputs/laptop-final/)

Generated 2026-08-20 at freeze. All paths relative to casefile root.
SHA-256 computed at freeze time.

| Path | Size (B) | SHA-256 | Purpose | Status |
|---|---|---|---|---|
| outputs/laptop-final/run_summary.json | 23,588 | 73dce8f14fc37df68f19e87122a888e7fafe47d889fa6d47e2cb9e34f5645562 | Machine-readable run summary: spans, counts, conclusions, limitations | canonical |
| outputs/laptop-final/verification.json | 1,437 | 117a3a1363671ebc9b3bf79ce915dfd0757fbe18d5a757dc8c6816e9c50656bc | Verifier gate: PASS + all checks | canonical |
| outputs/laptop-final/burn_intervals.jsonl | 1,531,832 | 3be2b4fc387ea58bed98d0a87c67d04cf2949517cdde70a5513caef61db86533 | 2,649 valid burn intervals (identity, span, tokens, tpp) | canonical |
| outputs/laptop-final/rejected_intervals.jsonl | 336,983 | 9692139ed6b7e33cb83161de43bc18db987f30bd22c12eeada34e9d6d38dec29 | 819 rejected intervals, each with file/session/span/window/reason | canonical |
| outputs/laptop-final/burn_by_identity.json | 2,067 | 0f22087d639628fdb99b58d4572d76b9570f448b8d438dafd17812977d020fb2 | Per-identity distributions + aggregate slopes | canonical |
| outputs/laptop-final/scope_semantics.json | 1,297 | 195c146af40b3fe148903da1794866a92f0c049eb1b3cf1ef1de9e6c41fd951d | Accounting-scope semantics (account-wide, corrected) | canonical |
| outputs/laptop-final/oscillation.json | 808 | b3860e85819dc768d8388ee49d57a3f9c9bc6da10bcb9cfb8863175a4e2cc9fe | OBSERVED vs INFERRED oscillation mechanism | canonical |
| outputs/laptop-final/migration.json | 2,160 | ec73e4a6110d8f394720fd7a7da5822b764b50ffbddf1e890149ba60379bd76e | July 12 migration: epochs, overlap, straddling files | canonical |
| outputs/laptop-final/harness.json | 10,228 | b4032c82fe1871180fe189fb04257df034e26e21d5ab9b5ecc8d02ef23c5204f | Pro Lite-only ±3/±7 active-day workload comparisons | canonical |
| outputs/laptop-final/capacity.json | 3,038 | 8e465c6b205a9a073fd61fdade3fe904c0f143de1d924867be8c1c9baf0d6a0b | Aggregate-slope capacity estimates (DERIVED) | canonical |
| outputs/laptop-final/chronology.json | 2,495 | f87522a0006c3e635a5f3d87137186df3df53294bd554ded2872b0a90dd8157e | 6-regime historical chronology (desktop handoff substrate) | canonical |
| outputs/laptop-final/duplicates.json | 411 | d6af2ac6778b4ed7212cfe09c49dc173084b92d838c62a2bf42357cd3d1875fc | Duplicate/stale/regression inventory + quantization | canonical |
| outputs/laptop-final/anomalies.json | 449 | 9e96a051053caa729ec4efc18d0fcbc3e362ca7e6b3b4ead48daf214706569e7 | Anomaly inventory (oscillation, activity gap) | canonical |
| outputs/laptop-final/analysis.db | 847,872 | d580ec7827adaa1e68351bc3bde1704489021b8e1430288430daafb1e3e6ac80 | SQLite: burn_intervals, rejected_intervals, anomalies, run_meta | canonical |

Supporting (not canonical, preserved for provenance):

| Path | Purpose | Status |
|---|---|---|
| outputs/laptop-20260820-221938/ | Pass 1 streaming extraction (source of events) | supporting |
| outputs/pass2-final/ | Pass 2 hardening exploration (some conclusions superseded) | supporting |
| tools/codex_forensics.py | Pass 1 streaming four-agent runner | supporting (frozen input) |
| tools/pass2_harden_accounting.py | Pass 2 script (superseded conclusions) | diagnostic |
| tools/pass3_finalize_laptop.py | Frozen methodology script v1.0.0 | canonical tool |

Integrity notes:
- SQLite `PRAGMA integrity_check` = ok; no journal/WAL/SHM files present.
- All .json parse cleanly; all .jsonl lines parse cleanly.
- No Project Neuter processes writing at freeze time.
