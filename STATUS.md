# STATUS — Project Neuter

> Fastest human answer to "where is Project Neuter right now?"
> This is a condensed scientific state, not exact runtime truth — that lives in `STATE.md`.
> Provisional. Active investigation. No quota-cut claim is established in either direction.

**Phase (2026-08-21):** laptop raw extraction COMPLETE · laptop analysis
PARTIALLY VALID (freeze revoked) · desktop NOT STARTED · publication prep ACTIVE.

---

## OBSERVED

- Rate-limit topology change at `2026-07-12T19:15:48Z`: primary 300 min +
  secondary 10080 min → primary 10080 min + secondary null (prolite,
  `limit_id=codex`). Propagation ~77 min across 7 straddling files.
- Plan chronology matches operator anchors: prolite 2026-05-27 → 2026-08-07;
  brief free blip 2026-07-07; plus from 2026-08-10.
- `used_percent` is strictly integer 0–100 in all observations.
- `codex_bengalfox` / `GPT-5.3-Codex-Spark` is a distinct named-limit stratum
  with its own reset inventory.
- Replayed/restamped accounting snapshots exist: identical token_count
  sequences from earlier sessions reappear with new timestamps.
- Multiple reset trajectories coexist beneath the same nominal limiter tuple:
  28 distinct raw reset epochs under plain codex/prolite/primary/10080; up to
  4 concurrent at one wall-clock moment.
- Same-reset percent oscillation (e.g. 74↔75 within one second) — concurrent
  observation, not accounting manipulation.

## DERIVED

- Broader workload/session amplification exists across the laptop period:
  conventional median ~7.21M → ~13.22M tokens/session (±7 active days,
  ~1.83x). Does NOT coincide cleanly with the July 12 topology change.
- Pass 3 envelope estimator is invalid in its current form: 235/570
  new-primary burn intervals accumulate tokens from 2+ distinct reset epochs.
- The published 8.180M vs 7.846M tokens/1% comparison is contaminated by
  trajectory bridging and must not be cited.

## HYPOTHESES

- Restart-anchored weekly windows: reset targets appear anchored to client
  restart/observation events, which would explain concurrent distinct reset
  epochs under one nominal tuple.
- Replay/restamp events reflect session-resume/rollout-merge behavior on the
  client side (Case 2 shows a whole earlier session's sequence replayed).
- ±1–2s reset jitter = server-side boundary re-anchoring of a single
  trajectory; distinct trajectories differ by minutes-to-days, not seconds.

## SUPERSEDED

- Pass 2 "per-stream weekly" scope interpretation.
- "Harmonic mean" terminology → aggregate (weighted) slope.
- Frozen-methodology authority (Pass 3 freeze) — revoked 2026-08-21.

## UNRESOLVED

- **Central:** what server-side accounting semantics map model/harness work
  onto reported usage percentages, and did effective or nominal entitlement
  materially change?
- Are old-secondary (10080) and new-primary (10080) scope-equivalent?
- What does the bengalfox/Spark stratum meter?
- What is the deterministic rule for filtering replay/restamp events?
- What reset-trajectory identity isolates burn intervals correctly?

## NEXT

1. Methodology revision: trajectory-identity-aware burn estimator
   (reset-epoch-exact + session jitter pairing + replay exclusion).
2. Operator review of the revision.
3. Desktop lane, then cross-lane comparison.

Raw evidence remains private. Git operations are the operator's.
