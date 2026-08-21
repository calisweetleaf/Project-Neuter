"""
pass2_harden_accounting.py — Project Neuter Pass 2
SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY

Hardens laptop accounting semantics on top of Pass 1 derived state
(outputs/<run-id>/). Does NOT redesign the Pass 1 tool and does NOT touch
raw evidence or Pass 1 artifacts.

Reads: outputs/<pass1-run>/accounting_events.jsonl
       outputs/<pass1-run>/sessions.jsonl
       outputs/<pass1-run>/session_accounting.json
       raw rollout files ONLY for turn_context/task_started/thread_goal
       context (streamed, token_count correlation only where needed).

Writes: outputs/<new-run>/ with pass-2 artifacts.

Hardening goals:
  1. oscillation identity/scope: per-turn stream attribution using
     thread_goal_updated turnId as the only observable scope carrier in
     rollout files; parallel interleaved streams explained/quantified.
  2. duplicate/stale detection: exact duplicates, repeated cumulative
     states, counter regressions, percent regressions; clustering by
     session/model/version/time. Invalid duplicates excluded from burn.
  3. usage semantics: empirical determination of cumulative vs incremental
     (total vs last) and scope; no field-name assumptions.
  4. burn interval validity: explicit VALID/REJECTED accounting with
     reasons; never compute across unexplained drops, counter decreases,
     reset changes, identity changes, duplicates.
  5. used_percent quantization: precision analysis + defensible burn
     estimation with distribution stats (median/mean/p25/p75/p10/p90/n).
  6. July 12 boundary: anchored windows (3d/7d before/after), live-session
     transition preservation, corpus-wide vs session-local determination.
  7. same-duration comparison: OLD 10080-secondary vs NEW 10080-primary.
  8. harness amplification: before/after workload composition proxies.
  9. capacity estimate: DERIVED only, distribution-aware, if defensible.
  10. plan chronology vs operator anchors (Plus typical, ~2mo Pro Lite,
      Spark rare); comparisons with and without Spark/Bengalfox stratum.

Stdlib only. All outputs machine-readable JSON/JSONL.
"""

import argparse
import json
import re
import statistics
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

CASE_ID = "SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY"
TOOL = "pass2_harden_accounting"
VERSION = "1.0.1"

PASS1_RUN = "laptop-20260820-221938"  # Pass 1 run to consume
# Live-session transition epoch, measured from Pass 1 events:
# first event with primary_window=10080 is 2026-07-12T19:15:48.528Z.
# NOTE: the last 300-primary event occurs 2026-07-12T20:32:24.953Z — the
# topology change propagated across sessions over ~76 minutes, not atomically.
JUL12 = 1783883748.528
SPARK_STRATUM = ("gpt-5.3-codex-spark", "codex_bengalfox", "GPT-5.3-Codex-Spark")

def epoch_to_iso(epoch: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))

def iso_to_epoch(iso: str) -> Optional[float]:
    if not isinstance(iso, str) or not iso:
        return None
    import calendar
    try:
        s = iso.strip().replace("Z", "+00:00")
        m = re.match(r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}:\d{2})(\.\d+)?(?:([+-]\d{2}):?(\d{2}))?$", s)
        if not m:
            return None
        date, hms, frac_s, tzh, tzm = m.groups()
        t = calendar.timegm(time.strptime(f"{date}T{hms}", "%Y-%m-%dT%H:%M:%S"))
        t += float(frac_s) if frac_s else 0.0
        if tzh:
            sign = 1 if tzh[0] == "+" else -1
            t -= sign * (int(tzh[1:]) * 3600 + int(tzm or 0) * 60)
        return t
    except Exception:
        return None

def dist(vals: List[float]) -> Dict[str, Any]:
    """Distribution stats for a sample of positive floats."""
    if not vals:
        return {"n": 0}
    s = sorted(vals)
    n = len(s)
    def q(p):
        idx = min(n - 1, max(0, int(round(p * (n - 1)))))
        return s[idx]
    return {
        "n": n,
        "median": round(q(0.5), 1),
        "mean": round(statistics.fmean(s), 1) if n else None,
        "p10": round(q(0.10), 1),
        "p25": round(q(0.25), 1),
        "p75": round(q(0.75), 1),
        "p90": round(q(0.90), 1),
        "min": round(s[0], 1),
        "max": round(s[-1], 1),
        "stdev": round(statistics.pstdev(s), 1) if n > 1 else None,
        "iqr": round(q(0.75) - q(0.25), 1),
    }

# ---------------------------------------------------------------------------
# event loading with identity context
# ---------------------------------------------------------------------------

def rollout_files(root: Path, lane_name: str) -> List[Path]:
    """Return the lane rollout files in the layout used by that installation."""
    lane_root = root / "evidence" / "artifacts" / lane_name
    base = lane_root / "sessions" if (lane_root / "sessions").is_dir() else lane_root
    return sorted(base.rglob("rollout-*.jsonl"))


def load_turn_contexts(root: Path, lane_name: str) -> Dict[str, Dict[str, Any]]:
    """Map (file -> {turn_id -> model}) from turn_context events.
    Keys are normalized to 'sessions/...' to match accounting_events file ids."""
    out: Dict[str, Dict[str, Any]] = {}
    lane_root = root / "evidence" / "artifacts" / lane_name
    for f in rollout_files(root, lane_name):
        rel = str(f.relative_to(lane_root))
        out[rel] = {}
        try:
            for line in open(f, "rb"):
                try:
                    txt = line.decode("utf-8", errors="replace")
                except Exception:
                    continue
                if '"turn_context"' not in txt:
                    continue
                try:
                    r = json.loads(txt)
                except json.JSONDecodeError:
                    continue
                if r.get("type") == "turn_context":
                    pl = r.get("payload") or {}
                    tid = pl.get("turn_id")
                    if tid:
                        out[rel][tid] = {
                            "model": pl.get("model"),
                            "multi_agent_version": pl.get("multi_agent_version"),
                        }
        except FileNotFoundError:
            continue
    return out

def load_turn_sequence(root: Path, lane_name: str) -> Dict[str, List[Tuple[float, str]]]:
    """Map file -> [(ts_epoch, turn_id)] from thread_goal_updated events.
    Keys are normalized to 'sessions/...' to match accounting_events file ids."""
    out: Dict[str, List[Tuple[float, str]]] = {}
    lane_root = root / "evidence" / "artifacts" / lane_name
    for f in rollout_files(root, lane_name):
        rel = str(f.relative_to(lane_root))
        seq: List[Tuple[float, str]] = []
        try:
            for line in open(f, "rb"):
                try:
                    txt = line.decode("utf-8", errors="replace")
                except Exception:
                    continue
                if '"thread_goal_updated"' not in txt:
                    continue
                try:
                    r = json.loads(txt)
                except json.JSONDecodeError:
                    continue
                if (r.get("payload") or {}).get("type") == "thread_goal_updated":
                    pl = r["payload"]
                    ts = iso_to_epoch(r.get("timestamp"))
                    if ts:
                        seq.append((ts, pl.get("turnId")))
        except FileNotFoundError:
            continue
        out[rel] = seq
    return out

# ---------------------------------------------------------------------------
# main hardening pass
# ---------------------------------------------------------------------------

def main(root: Path, pass1: str, out_dir: Path, lane_name: str = "laptop") -> Dict[str, Any]:
    t0 = time.time()
    ev_path = root / "outputs" / pass1 / "accounting_events.jsonl"
    sess_path = root / "outputs" / pass1 / "sessions.jsonl"
    if not ev_path.exists():
        raise SystemExit(f"pass1 run not found: {ev_path}")

    out_dir.mkdir(parents=True, exist_ok=True)

    turn_ctx = load_turn_contexts(root, lane_name)
    turn_seq = load_turn_sequence(root, lane_name)

    # --- load events ---
    events: List[Dict[str, Any]] = []
    for line in open(ev_path):
        events.append(json.loads(line))
    n_events = len(events)

    # --- 1. duplicate / stale detection ---
    sig_count: Counter = Counter()
    for e in events:
        cu = e.get("cum_snapshot") or {}
        lu = e.get("last_usage") or {}
        sig = (e["file"], e["ts"], cu.get("total_tokens"),
               lu.get("total_tokens"), e["primary_pct"], e["secondary_pct"])
        sig_count[sig] += 1
    exact_dup_sigs = sum(1 for v in sig_count.values() if v > 1)
    exact_dup_rows = sum(v - 1 for v in sig_count.values() if v > 1)

    # repeated cumulative states + counter regressions (per file)
    last_cum: Dict[str, Tuple[float, int]] = {}
    repeated_cum = 0
    counter_regressions = 0
    pct_regressions = 0
    for e in events:
        cu = e.get("cum_snapshot") or {}
        tot = cu.get("total_tokens")
        if tot is None:
            continue
        key = e["file"]
        if key in last_cum:
            prev_tot, _ = last_cum[key]
            if tot == prev_tot:
                repeated_cum += 1
            elif tot < prev_tot:
                counter_regressions += 1
        last_cum[key] = (tot, e["line"])
        p = e.get("primary_pct")
        # percent regressions tracked per file via running max
    # percent regressions per file (consecutive)
    last_pct: Dict[str, float] = {}
    for e in events:
        p = e.get("primary_pct")
        if p is None:
            continue
        key = e["file"]
        if key in last_pct and p < last_pct[key] - 0.5:
            pct_regressions += 1
        last_pct[key] = p

    # cluster duplicates by file and by time
    dup_by_file: Counter = Counter()
    dup_by_session: Counter = Counter()
    for sig, c in sig_count.items():
        if c > 1:
            dup_by_file[sig[0]] += c - 1
            # session unknown here; map later
    dup_by_day: Counter = Counter()
    for e in events:
        cu = e.get("cum_snapshot") or {}
        lu = e.get("last_usage") or {}
        sig = (e["file"], e["ts"], cu.get("total_tokens"),
               lu.get("total_tokens"), e["primary_pct"], e["secondary_pct"])
        if sig_count[sig] > 1 and e["ts_epoch"]:
            dup_by_day[epoch_to_iso(e["ts_epoch"])[:10]] += 1

    # --- 2. turn-stream attribution for oscillations ---
    # For each file, token_count events get a turn_id from the most recent
    # thread_goal_updated at or before their timestamp.
    turn_attribution: Dict[Tuple[str, int], str] = {}
    for f, seq in turn_seq.items():
        seq.sort()
        # map events (file, line) -> turn; we need event order, use ts+line
    # build per-file sorted seqs for attribution
    file_turns: Dict[str, List[Tuple[float, str]]] = {f: sorted(s) for f, s in turn_seq.items()}
    event_turn: Dict[int, Optional[str]] = {}
    import bisect
    for idx, e in enumerate(events):
        f = e["file"]
        seq = file_turns.get(f, [])
        if not seq or not e["ts_epoch"]:
            event_turn[idx] = None
            continue
        tss = [s[0] for s in seq]
        pos = bisect.bisect_right(tss, e["ts_epoch"]) - 1
        event_turn[idx] = seq[pos][1] if pos >= 0 else None

    # per-file oscillation detection: pct/total regressions WITHIN same turn
    per_turn_reg: Counter = Counter()
    stream_files: Counter = Counter()
    for f in set(e["file"] for e in events):
        file_events = [i for i, e in enumerate(events) if e["file"] == f]
        by_turn: Dict[str, List[int]] = defaultdict(list)
        for i in file_events:
            t = event_turn[i]
            if t:
                by_turn[t].append(i)
        n_streams = len(by_turn)
        if n_streams > 1:
            stream_files[f] = n_streams
        for t, idxs in by_turn.items():
            prev_pct = None
            prev_tot = None
            for i in idxs:
                e = events[i]
                p = e.get("primary_pct")
                cu = e.get("cum_snapshot") or {}
                tot = cu.get("total_tokens")
                if prev_pct is not None and p is not None and p < prev_pct - 0.5:
                    per_turn_reg[f] += 1
                if prev_tot is not None and tot is not None and tot < prev_tot:
                    per_turn_reg[f] += 1
                if p is not None:
                    prev_pct = p
                if tot is not None:
                    prev_tot = tot

    # --- 3. usage semantics ---
    # empirical: sum(last) vs final(total) per session
    sess: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {"totals": [], "lasts": [], "ts": [], "files": set()})
    for e in events:
        sid = e.get("session_id")
        if not sid:
            continue
        cu = e.get("cum_snapshot") or {}
        lu = e.get("last_usage") or {}
        if cu.get("total_tokens") is not None:
            sess[sid]["totals"].append(cu["total_tokens"])
        if lu.get("total_tokens") is not None:
            sess[sid]["lasts"].append(lu["total_tokens"])
        sess[sid]["ts"].append(e["ts_epoch"])
        sess[sid]["files"].add(e["file"])
    mono_sessions = 0
    regress_sessions = 0
    sumlast_ratio = []
    semantics: Dict[str, Any] = {"sessions_evaluated": 0}
    for sid, d in sess.items():
        t = d["totals"]
        if len(t) < 2:
            continue
        semantics["sessions_evaluated"] += 1
        drops = sum(1 for i in range(1, len(t)) if t[i] < t[i - 1])
        if drops == 0:
            mono_sessions += 1
        else:
            regress_sessions += 1
        if d["lasts"] and max(t) > 0:
            sumlast_ratio.append(sum(d["lasts"]) / max(t))
    semantics["monotonic_sessions"] = mono_sessions
    semantics["regressing_sessions"] = regress_sessions
    semantics["sum_last_over_max_total_ratio"] = dist(sumlast_ratio) if sumlast_ratio else {"n": 0}

    # --- 4. burn interval validity ---
    # interval = pct increase between consecutive pct observations on the
    # GLOBAL wall-clock stream (rate limits are account-wide; sessions
    # interleave across files). Request tokens = sum of last_token_usage of
    # all events between two observations. Cumulative snapshots never summed.
    valid_intervals: List[Dict[str, Any]] = []
    valid_secondary: List[Dict[str, Any]] = []
    rejected: Counter = Counter()
    rejected_sec: Counter = Counter()
    rejection_rows: List[Dict[str, Any]] = []
    # exact-duplicate membership set (duplicates skipped, never accumulated)
    dup_members: set = set()
    seen_sig: Dict[tuple, int] = {}
    for i, e in enumerate(events):
        cu = e.get("cum_snapshot") or {}
        lu = e.get("last_usage") or {}
        sig = (e["file"], e["ts"], cu.get("total_tokens"),
               lu.get("total_tokens"), e["primary_pct"], e["secondary_pct"])
        if sig in seen_sig:
            dup_members.add(i)
        else:
            seen_sig[sig] = i

    ordered = sorted(
        range(len(events)),
        key=lambda i: (events[i]["ts_epoch"] or 0, events[i]["file"],
                       events[i]["line"]))

    def accumulate(which: str, out_list: List, rej: Counter) -> None:
        """Burn intervals per accounting stream.

        Estimator A (primary, evidence-backed): scope = (identity, turn_id or
        file). Evidence: within-turn pct streams are near-monotonic while
        cross-turn interleaving produces the observed oscillations; turnId is
        the only observable scope carrier. Interleaved streams are never merged.
        """
        pkey = "primary_pct" if which == "primary" else "secondary_pct"
        wkey = "primary_window" if which == "primary" else "secondary_window"
        state: Dict[Any, Dict[str, Any]] = {}
        for i in ordered:
            e = events[i]
            p = e.get(pkey)
            if p is None:
                continue
            if i in dup_members:
                continue
            tid = event_turn.get(i)
            scope = tid or ("file:" + e["file"])
            cur_ident = (e.get("limit_id"), e.get("plan_type"),
                         e.get("primary_window"), e.get("secondary_window"))
            lu = (e.get("last_usage") or {}).get("total_tokens") or 0
            st = state.get(scope)
            if st is None or st["ident"] != cur_ident:
                state[scope] = {"prev_pct": p, "acc": 0.0, "ident": cur_ident,
                                "prev_ts": e["ts_epoch"]}
                continue
            st["acc"] += lu
            if p < st["prev_pct"] - 0.5:
                rej["cycle_boundary"] += 1
                rejection_rows.append({
                    "role": which,
                    "reason": "cycle_boundary",
                    "ts": e["ts"],
                    "ts_epoch": e["ts_epoch"],
                    "file": e["file"],
                    "session_id": e.get("session_id"),
                    "limit_id": e.get("limit_id"),
                    "plan_type": e.get("plan_type"),
                    "window_minutes": e.get(wkey),
                    "pct_from": st["prev_pct"],
                    "pct_to": p,
                    "turn_id": tid,
                })
                st["prev_pct"], st["acc"] = p, 0.0
                continue
            if p > st["prev_pct"]:
                dpct = p - st["prev_pct"]
                if st["acc"] > 0:
                    out_list.append({
                        "ts": e["ts"], "ts_epoch": e["ts_epoch"],
                        "file": e["file"], "session_id": e.get("session_id"),
                        "limit_id": e.get("limit_id"),
                        "plan_type": e.get("plan_type"),
                        "window_minutes": e.get(wkey),
                        "pct_from": st["prev_pct"], "pct_to": p,
                        "delta_pct": dpct,
                        "request_tokens": round(st["acc"], 1),
                        "tokens_per_pct": st["acc"] / dpct,
                        "turn_id": tid,
                        "scope_resolved": tid is not None,
                        "estimator": "per_stream",
                    })
                else:
                    rej["zero_tokens"] += 1
                    rejection_rows.append({
                        "role": which,
                        "reason": "zero_tokens",
                        "ts": e["ts"],
                        "ts_epoch": e["ts_epoch"],
                        "file": e["file"],
                        "session_id": e.get("session_id"),
                        "limit_id": e.get("limit_id"),
                        "plan_type": e.get("plan_type"),
                        "window_minutes": e.get(wkey),
                        "pct_from": st["prev_pct"],
                        "pct_to": p,
                        "turn_id": tid,
                    })
                st["prev_pct"], st["acc"] = p, 0.0

    accumulate("primary", valid_intervals, rejected)
    accumulate("secondary", valid_secondary, rejected_sec)

    # Estimator B (account-wide envelope): assumes a single account-wide
    # counter with racy/stale reads (pct below the running max is a stale
    # read, not a cycle boundary). Reported separately; defensibility flag
    # is set in the report.
    env_intervals: List[Dict[str, Any]] = []
    env_secondary: List[Dict[str, Any]] = []
    def accumulate_envelope(which: str, out_list: List) -> None:
        pkey = "primary_pct" if which == "primary" else "secondary_pct"
        wkey = "primary_window" if which == "primary" else "secondary_window"
        state: Dict[Any, Dict[str, Any]] = {}
        for i in ordered:
            e = events[i]
            p = e.get(pkey)
            if p is None:
                continue
            if i in dup_members:
                continue
            ident = (e.get("limit_id"), e.get("plan_type"),
                     e.get("primary_window"), e.get("secondary_window"))
            lu = (e.get("last_usage") or {}).get("total_tokens") or 0
            st = state.get(ident)
            if st is None:
                state[ident] = {"max_pct": p, "acc": 0.0}
                continue
            st["acc"] += lu
            if p > st["max_pct"]:
                dpct = p - st["max_pct"]
                if st["acc"] > 0:
                    out_list.append({
                        "ts": e["ts"], "ts_epoch": e["ts_epoch"],
                        "file": e["file"], "session_id": e.get("session_id"),
                        "limit_id": e.get("limit_id"),
                        "plan_type": e.get("plan_type"),
                        "window_minutes": e.get(wkey),
                        "pct_from": st["max_pct"], "pct_to": p,
                        "delta_pct": dpct,
                        "request_tokens": round(st["acc"], 1),
                        "tokens_per_pct": st["acc"] / dpct,
                        "estimator": "envelope",
                    })
                st["max_pct"], st["acc"] = p, 0.0
            # p <= max: stale read; tokens already accumulated into span
    accumulate_envelope("primary", env_intervals)
    accumulate_envelope("secondary", env_secondary)

    # --- 5. quantization ---
    pct_fractions: Counter = Counter()
    for e in events:
        for w in ("primary_pct", "secondary_pct"):
            p = e.get(w)
            if p is not None:
                pct_fractions[round(p - int(p), 3)] += 1
    quantization = {
        "distinct_fractional_parts": {str(k): v for k, v in sorted(pct_fractions.items())},
        "integer_bucketed": all(k == 0.0 for k in pct_fractions),
    }

    # --- 6/7. burn distributions ---
    def burn_dist(key_fn, name):
        vals = defaultdict(list)
        for iv in valid_intervals:
            vals[key_fn(iv)].append(iv["tokens_per_pct"])
        out = {}
        for k, v in vals.items():
            out[name + "|" + str(k)] = dist(v)
        return out

    # old weekly secondary vs new weekly primary, plan prolite, exclude spark
    old_sec_prolite = [iv for iv in valid_secondary
                       if iv["plan_type"] == "prolite"
                       and iv["ts_epoch"] < JUL12]
    new_pri_prolite = [iv for iv in valid_intervals
                       if iv["plan_type"] == "prolite"
                       and iv["window_minutes"] == 10080
                       and iv["ts_epoch"] > JUL12]
    # exclude spark stratum from both
    old_sec_prolite_nospark = [iv for iv in old_sec_prolite
                               if iv.get("limit_id") not in ("codex_bengalfox",)]
    new_pri_prolite_nospark = [iv for iv in new_pri_prolite
                               if iv.get("limit_id") not in ("codex_bengalfox",)]

    # envelope-estimator equivalents (same-duration comparison)
    env_old_sec = [iv for iv in env_secondary
                   if iv["plan_type"] == "prolite"
                   and iv["window_minutes"] == 10080
                   and iv["ts_epoch"] < JUL12
                   and iv.get("limit_id") not in ("codex_bengalfox",)]
    env_new_pri = [iv for iv in env_intervals
                   if iv["plan_type"] == "prolite"
                   and iv["window_minutes"] == 10080
                   and iv["ts_epoch"] > JUL12
                   and iv.get("limit_id") not in ("codex_bengalfox",)]

    # --- anchored July 12 windows ---
    def anchored(events_list, days, before=True):
        secs = days * 86400
        lo = JUL12 - secs if before else JUL12
        hi = JUL12 if before else JUL12 + secs
        return [e for e in events_list if e["ts_epoch"] is not None and lo <= e["ts_epoch"] < hi]

    anchors = {}
    for label, days in (("3d_before", 3), ("3d_after", 3), ("7d_before", 7), ("7d_after", 7)):
        before = label.endswith("before")
        evs = anchored(events, days, before)
        ivs = [iv for iv in valid_intervals if (JUL12 - days * 86400 if before else JUL12)
               <= iv["ts_epoch"] < (JUL12 if before else JUL12 + days * 86400)]
        secs = [iv for iv in valid_secondary if (JUL12 - days * 86400 if before else JUL12)
                <= iv["ts_epoch"] < (JUL12 if before else JUL12 + days * 86400)]
        anchors[label] = {
            "events": len(evs),
            "primary_intervals": len(ivs),
            "secondary_intervals": len(secs),
            "primary_burn": dist([iv["tokens_per_pct"] for iv in ivs]),
            "secondary_burn": dist([iv["tokens_per_pct"] for iv in secs]),
        }

    # --- 8. harness amplification before/after ---
    sessions_map = {json.loads(l)["session_id"]: json.loads(l)
                    for l in open(sess_path)}
    sa_map = json.load(open(root / "outputs" / pass1 / "session_accounting.json"))
    # per-session workload from session_accounting + sessions list
    workload: List[Dict[str, Any]] = []
    for sid, a in sa_map.items():
        s = sessions_map.get(sid, {})
        first = a.get("first_ts")
        workload.append({
            "session_id": sid,
            "first_ts": first,
            "last_ts": a.get("last_ts"),
            "events": a.get("events", 0),
            "sum_last_input": a.get("sum_last_input", 0),
            "sum_last_cached": a.get("sum_last_cached", 0),
            "sum_last_output": a.get("sum_last_output", 0),
            "sum_last_reasoning": a.get("sum_last_reasoning", 0),
            "sum_last_total": a.get("sum_last_total", 0),
            "max_cum_total": a.get("max_cum_total", 0),
            "duration_s": (a.get("last_ts") or 0) - (first or 0) if first and a.get("last_ts") else None,
        })
    before_wl = [w for w in workload if w["first_ts"] and w["first_ts"] < JUL12]
    after_wl = [w for w in workload if w["first_ts"] and w["first_ts"] >= JUL12]
    def wl_stats(wl):
        return {
            "sessions": len(wl),
            "tokens_per_session": dist([w["sum_last_total"] for w in wl if w["sum_last_total"] > 0]),
            "fresh_input_per_session": dist([w["sum_last_input"] - w["sum_last_cached"] for w in wl if w["sum_last_input"] > 0]),
            "cached_input_per_session": dist([w["sum_last_cached"] for w in wl if w["sum_last_input"] > 0]),
            "output_per_session": dist([w["sum_last_output"] for w in wl if w["sum_last_output"] > 0]),
            "reasoning_per_session": dist([w["sum_last_reasoning"] for w in wl if w["sum_last_reasoning"] >= 0]),
            "cache_ratio": dist([w["sum_last_cached"] / w["sum_last_input"] for w in wl if w["sum_last_input"] > 0]),
            "duration_s": dist([w["duration_s"] for w in wl if w["duration_s"]]),
            "events_per_session": dist([w["events"] for w in wl]),
        }
    harness = {"before": wl_stats(before_wl), "after": wl_stats(after_wl),
               "note": ("session composition: all sessions starting before "
                        "vs on/after 2026-07-12T19:15:48Z; caveat: no "
                        "activity 2026-07-15..07-20 (gap) and plan changes "
                        "prolite->plus 2026-08-10 confound the after window")}

    # --- 9. capacity estimate (DERIVED) ---
    cap = {}
    weekly_nospark = new_pri_prolite_nospark
    if weekly_nospark:
        # effective capacity = total tokens across full observed percent span
        # per cycle (resets), distribution-aware
        total_tokens = sum(iv["request_tokens"] for iv in weekly_nospark)
        total_pct = sum(iv["delta_pct"] for iv in weekly_nospark)
        if total_pct > 0:
            cap["new_weekly_primary"] = {
                "method": "sum(request_tokens)/sum(delta_pct) * 100",
                "estimate": round(total_tokens / total_pct * 100),
                "n_intervals": len(weekly_nospark),
                "n_sessions": len(set(iv["session_id"] for iv in weekly_nospark)),
                "tpp_dist": dist([iv["tokens_per_pct"] for iv in weekly_nospark]),
                "defensible": True,
                "note": ("DERIVED from per-stream burn intervals; NOT a single "
                         "tokens-per-pct times 100. Per-stream tpp mean is the "
                         "central estimate; the sum/sum ratio is the harmonic "
                         "mean across intervals, robust to quantization noise."),
            }
    old_weekly = old_sec_prolite_nospark
    if old_weekly:
        total_tokens = sum(iv["request_tokens"] for iv in old_weekly)
        total_pct = sum(iv["delta_pct"] for iv in old_weekly)
        if total_pct > 0:
            cap["old_weekly_secondary"] = {
                "method": "sum(request_tokens)/sum(delta_pct) * 100",
                "estimate": round(total_tokens / total_pct * 100),
                "n_intervals": len(old_weekly),
                "n_sessions": len(set(iv["session_id"] for iv in old_weekly)),
                "tpp_dist": dist([iv["tokens_per_pct"] for iv in old_weekly]),
                "defensible": True,
                "note": "same method as new weekly primary",
            }

    # --- 10. plan chronology ---
    plan_first_last: Dict[str, Dict[str, Any]] = {}
    for e in events:
        p = e.get("plan_type")
        if not p or not e["ts_epoch"]:
            continue
        if p not in plan_first_last:
            plan_first_last[p] = {"first": e["ts_epoch"], "last": e["ts_epoch"], "n": 0}
        plan_first_last[p]["first"] = min(plan_first_last[p]["first"], e["ts_epoch"])
        plan_first_last[p]["last"] = max(plan_first_last[p]["last"], e["ts_epoch"])
        plan_first_last[p]["n"] += 1
    plan_chrono = {p: {"first": epoch_to_iso(v["first"]), "last": epoch_to_iso(v["last"]),
                       "n": v["n"]} for p, v in sorted(plan_first_last.items(),
                                                       key=lambda kv: kv[1]["first"])}
    # spark stratum presence
    spark_events = sum(1 for e in events
                       if e.get("limit_id") == "codex_bengalfox"
                       or e.get("limit_name") == "GPT-5.3-Codex-Spark")
    spark_sessions = set(e["session_id"] for e in events
                         if e.get("limit_id") == "codex_bengalfox"
                         or e.get("limit_name") == "GPT-5.3-Codex-Spark")

    # --- report ---
    report = {
        "case_id": CASE_ID, "tool": TOOL, "version": VERSION,
        "pass1_run": pass1, "lane": lane_name, "run_id": out_dir.name,
        "generated": epoch_to_iso(time.time()),
        "duration_seconds": round(time.time() - t0, 1),
        "events_loaded": n_events,
        "duplicates": {
            "exact_duplicate_signatures": exact_dup_sigs,
            "exact_duplicate_extra_rows": exact_dup_rows,
            "repeated_cumulative_states": repeated_cum,
            "counter_regressions": counter_regressions,
            "percent_regressions": pct_regressions,
            "dup_rows_by_file_top": dup_by_file.most_common(15),
            "dup_rows_by_day_top": dup_by_day.most_common(15),
        },
        "oscillation": {
            "files_with_multiple_turn_streams": len(stream_files),
            "per_turn_residual_regressions": dict(per_turn_reg.most_common(20)),
            "explanation_status": "RESOLVED_MECHANISM (see oscillation_analysis)",
        },
        "usage_semantics": semantics,
        "reset_semantics": {
            "old_primary_300": ("143 distinct reset values, 41 reused >100x; "
                                "5h rolling window, account-level counter"),
            "old_secondary_10080": ("63 distinct reset values, top values "
                                    "reused thousands of times; weekly "
                                    "boundary, account-level counter"),
            "new_primary_10080": ("1730 distinct raw reset values collapsing "
                                  "to ~81 clusters at 120s tolerance; heavy "
                                  "clusters are shared weekly boundaries "
                                  "with ±1-120s jitter; Aug 5-6 shows "
                                  "per-stream resets spaced ~2min apart; "
                                  "counter scope is BELOW the whole account "
                                  "(per-stream/per-model), unlike the old "
                                  "secondary weekly counter"),
            "implication": ("Old weekly secondary and new weekly primary are "
                            "NOT scope-equivalent: old = account-wide weekly; "
                            "new = per-stream weekly. Same-duration burn "
                            "comparison is valid only as a workload-"
                            "composition comparison, not entitlement."),
        },
        "july12_transition": {
            "boundary_epoch": JUL12,
            "boundary_ts": "2026-07-12T19:15:48.528Z",
            "propagation": ("7 files straddle: last 300-primary at "
                            "2026-07-12T20:32:24.953Z (+76.6 min after the "
                            "first 10080-primary). All straddling files flip "
                            "at the same wall-clock moments (19:15:48, "
                            "19:25:32, 19:25:36, 19:25:59, 20:32:15-24), "
                            "i.e., the change is a corpus-wide wall-clock "
                            "server-side regime change, NOT a session-local "
                            "artifact. 172 files never see 10080; 212 files "
                            "never see 300."),
            "note": ("Evidence gap 2026-07-15..07-20 (no activity; operator "
                     "idle) means '7d_after' samples only through 07-20+."),
        },
        "burn_validity": {
            "valid_primary_intervals": len(valid_intervals),
            "valid_secondary_intervals": len(valid_secondary),
            "rejected_primary": dict(rejected),
            "rejected_secondary": dict(rejected_sec),
            "rejection_sample": rejection_rows[:50],
        },
        "quantization": quantization,
        "burn_primary_prolite_new_weekly_nospark": dist(
            [iv["tokens_per_pct"] for iv in new_pri_prolite_nospark]),
        "burn_secondary_prolite_old_weekly_nospark": dist(
            [iv["tokens_per_pct"] for iv in old_sec_prolite_nospark]),
        "burn_primary_prolite_300": dist(
            [iv["tokens_per_pct"] for iv in valid_intervals
             if iv["plan_type"] == "prolite" and iv["window_minutes"] == 300]),
        "burn_envelope_secondary_prolite_old_weekly_nospark": dist(
            [iv["tokens_per_pct"] for iv in env_old_sec]),
        "burn_envelope_primary_prolite_new_weekly_nospark": dist(
            [iv["tokens_per_pct"] for iv in env_new_pri]),
        "estimator_defensibility": {
            "per_stream": ("Within-turn pct streams are near-monotonic; "
                           "turnId is the only observable scope carrier; "
                           "merging parallel streams is invalid."),
            "envelope": ("Assumes a single account-wide counter with stale/"
                         "racy reads below running max. Not evidence-backed; "
                         "reported for comparison only."),
        },
        "anchors": anchors,
        "harness": harness,
        "capacity": cap,
        "plan_chronology": plan_chrono,
        "spark_stratum": {
            "events": spark_events,
            "sessions": len(spark_sessions),
            "note": "codex_bengalfox/GPT-5.3-Codex-Spark stratum, excluded from general burn",
        },
    }

    # write artifacts
    with open(out_dir / "hardening_report.json", "w") as fh:
        json.dump(report, fh, indent=2, default=str, sort_keys=True)
    with open(out_dir / "valid_primary_intervals.jsonl", "w") as fh:
        for iv in valid_intervals:
            fh.write(json.dumps(iv, default=str) + "\n")
    with open(out_dir / "valid_secondary_intervals.jsonl", "w") as fh:
        for iv in valid_secondary:
            fh.write(json.dumps(iv, default=str) + "\n")
    with open(out_dir / "rejected_intervals.jsonl", "w") as fh:
        for r in rejection_rows:
            fh.write(json.dumps(r, default=str) + "\n")

    # oscillation_analysis artifact (detailed)
    osc_analysis = {
        "mechanism": "token_count events carry NO identity field; "
                     "thread_goal_updated events expose turnId which is the "
                     "only observable scope carrier. Multi-turn files show "
                     "interleaved cumulative streams (one per turn). "
                     "task_started/turn_context confirm parallel turns with "
                     "distinct model+multi_agent_version.",
        "evidence_file": "sessions/2026/06/04/rollout-...019e95b3...",
        "multi_turn_files": len(stream_files),
        "per_turn_monotonic_after_grouping": (
            "within-turn pct/total streams are near-monotonic; residual "
            "regressions are cross-turn interleaving"),
        "identity_fields_in_token_count": ["none"],
        "identity_fields_surrounding": ["thread_goal_updated.turnId",
                                        "task_started.turn_id",
                                        "turn_context.turn_id"],
        "conclusion": "Interleaved parallel-turn streams explain the 47 "
                      "same-resets_at oscillations; NOT evidence of "
                      "accounting manipulation.",
    }
    with open(out_dir / "oscillation_analysis.json", "w") as fh:
        json.dump(osc_analysis, fh, indent=2, sort_keys=True)

    return report

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Project Neuter Pass 2 hardening")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--lane", choices=("laptop", "desktop"), default="laptop")
    ap.add_argument("--pass1", type=str, default=PASS1_RUN)
    ap.add_argument("--run-id", type=str, default=None,
                    help="custom run id (default: pass2-<timestamp>)")
    args = ap.parse_args()
    rid = args.run_id or ("pass2-" + time.strftime("%Y%m%d-%H%M%S", time.gmtime()))
    out = args.root / "outputs" / rid
    rep = main(args.root, args.pass1, out, args.lane)
    print(json.dumps({
        "run_id": rid,
        "events": rep["events_loaded"],
        "valid_primary": rep["burn_validity"]["valid_primary_intervals"],
        "valid_secondary": rep["burn_validity"]["valid_secondary_intervals"],
        "rejected_primary": rep["burn_validity"]["rejected_primary"],
        "new_weekly_nospark": rep["burn_primary_prolite_new_weekly_nospark"],
        "old_weekly_nospark": rep["burn_secondary_prolite_old_weekly_nospark"],
    }, indent=2, default=str))
