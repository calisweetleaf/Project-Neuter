# NOTEPAD

Persistent external working memory. Active cognition only — never canon,
never polished. When something here becomes durable, move it to the right
surface (STATE / MEMORY / CONTEXT / SPEC / ANTITHESIS).

---

## Working state snapshot

| Field | Value |
|---|---|
| Long goal | Determine what changed in Codex usage-limit/quota accounting over time |
| Phase | Publication prep ACTIVE · desktop NOT STARTED · freeze REVOKED |
| Gate | `python3 tools/codex_forensics.py --lane <lane>` (Pass 1 only) |
| Canonical extraction | `outputs/laptop-20260820-221938/` (verifier PASS, substrate valid) |
| Disputed run | `outputs/laptop-final/` (extraction valid; analysis contaminated) |
| Next task | Methodology revision: trajectory-identity-aware burn estimator |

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

### Next measurements (when analysis resumes)

1. Trajectory-start anchoring test (Q1 above).
2. Replay-signature prototype on Case 2 (Q2).
3. Old-secondary per-epoch observation-window overlap (Q4).
4. Burn recompute keyed on exact reset epoch + session jitter pairing,
   replay-excluded → compare identity distributions to laptop-final.
5. Conventional-median harness recompute (done ad-hoc; needs artifact form).

### Publication-prep status (this session)

- AGENTS / STATE / STATUS / SPEC / ANTITHESIS / CONTEXT / NOTEPAD /
  README / SIC / filetree / PUBLICATION_MANIFEST — updated or created.
- MEMORY.md appended (audit section) — expand-only preserved.
- Git NOT initialized (operator handles). .gitignore untouched.
