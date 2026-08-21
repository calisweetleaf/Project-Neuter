# Project Neuter — Consolidated Local-Accounting Findings

## Executive result

The local telemetry supports many structural and workload findings. It does **not** support a numerical old-vs-new entitlement direction: two direct, deterministic local accounting partitions produce opposite signs for the requested desktop-old-secondary → laptop-new-primary workload-per-displayed-percent relation.

## Signed sensitivity matrix

| family | partition | contamination view | ratio | direction | band | retained observations | exact blocker |
|---|---|---|---:|---|---|---|---|
| Pass 4 raw-reset keyed | raw reported reset field | inclusive | 20.77× | laptop-new higher | Pass 5: 17.24–25.08× | 150 / 3,940 intervals | raw reset field can restamp |
| Pass 4 raw-reset keyed | raw reported reset field | replay+duplicate removed | 16.48× | laptop-new higher | Pass 5: 12.40–21.72× | 150 / 671 intervals | raw reset field can restamp |
| Pass 11 matched reset dynamics | mixed/other transitions only | inclusive | 15.37× | laptop-new higher | 10.67–21.50× | 150 / 1044 intervals | does not establish server scope |
| Pass 11 matched reset dynamics | mixed/other transitions only | replay+duplicate removed | 14.62× | laptop-new higher | 8.72–22.72× | 150 / 313 intervals | does not establish server scope |
| Pass 12 session continuity | no raw reset partition | inclusive | 0.34× | desktop-old higher | 0.20–0.70× | 102 / 3155 intervals | can bridge unobserved reset |
| Pass 12 session continuity | no raw reset partition | replay+duplicate removed | 0.27× | desktop-old higher | 0.14–0.61× | 102 / 523 intervals | can bridge unobserved reset |

## What is established

1. Historical desktop and later laptop rate-limit configurations differ structurally.
2. Old desktop contains substantial measured work; that fact does not depend on an entitlement estimator.
3. Replay/restamp exposure and cross-session overlap are real, measured, and materially affect local calculations.
4. The reported reset timestamp is a mixed fixed/restamped client field, not a default server trajectory ID.
5. The local numerical sign is partition-dependent: raw-reset-keyed rows place laptop-new above desktop-old; reset-independent session continuity places desktop-old above laptop-new.

## Exact resolution requirements

A numerical entitlement conclusion requires evidence that resolves at least one missing mapping, rather than another local rekeying:
- authoritative server/account scope for primary vs secondary counters and historical/later plans;
- authoritative semantics for reported reset timestamp and remaining-time field;
- controlled same-account workload experiment with known counter/reset boundary; or
- a server-side usage/quota record that joins displayed percent to the charged work.

## Files

- `findings_sign_matrix.csv` and `.svg` — compact machine/human view of the contradiction.
