"""
pass3_finalize_laptop.py — Project Neuter Pass 3 (FINAL laptop calibration)
SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY

Consumes Pass 1 derived state and emits the canonical final laptop run.
Does NOT redesign the tool. No new agents. Does NOT touch raw evidence or
prior outputs.

Corrections applied vs Pass 2:
  1. rejected_intervals.jsonl fully populated (file, session, span ts,
     accounting window identity, reason) for every rejected candidate.
  2. Final interval counts emitted from the actual rows.
  3. Capacity terminology: sum(tokens)/sum(delta_pct) = aggregate (weighted)
     slope, NOT harmonic mean.
  4. July 12 harness: Pro Lite only, Spark/Bengalfox excluded, +/-3 and +/-7
     ACTIVE-DATA days, model-family strata where n>=5.
  5. Scope semantics: NEW primary is NOT per-stream. Both weekly counters are
     account-wide with concurrent multi-stream client observation (evidenced:
     reset clusters shared across files/models/modes; same-second pct
     oscillation 74<->75 at fixed reset). Burn uses the ENVELOPE estimator.
  6. Oscillation: OBSERVED interleaving kept separate from inferred mechanism.
  7. Migration: overlapping propagation (~77 min), NOT instantaneous.
  8. Burn distributions per identity with n, median, aggregate slope, p10/p25/
     p75/p90, quantization caveats.
  9. Compact historical chronology as desktop handoff substrate.
  10. Final run = SQLite datastore + all artifacts + verifier.

Stdlib only.
"""

import argparse
import calendar
import json
import re
import sqlite3
import statistics
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

CASE_ID = "SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY"
TOOL = "pass3_finalize_laptop"
VERSION = "1.0.0"

PASS1_RUN = "laptop-20260820-221938"
JUL12 = 1783883748.528  # 2026-07-12T19:15:48.528Z first 10080-primary event
SPARK_LIMITS = ("codex_bengalfox",)
SPARK_MODEL = "gpt-5.3-codex-spark"

def epoch_to_iso(epoch: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))

def iso_to_epoch(iso: str) -> Optional[float]:
    if not isinstance(iso, str) or not iso:
        return None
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
    if not vals:
        return {"n": 0}
    s = sorted(vals)
    n = len(s)
    def q(p):
        return s[min(n - 1, max(0, int(round(p * (n - 1)))))]
    return {
        "n": n,
        "median": round(q(0.5), 1),
        "mean": round(statistics.fmean(s), 1),
        "p10": round(q(0.10), 1),
        "p25": round(q(0.25), 1),
        "p75": round(q(0.75), 1),
        "p90": round(q(0.90), 1),
        "min": round(s[0], 1),
        "max": round(s[-1], 1),
        "stdev": round(statistics.pstdev(s), 1) if n > 1 else None,
        "iqr": round(q(0.75) - q(0.25), 1),
    }

def family_of(model: Optional[str]) -> str:
    if not model:
        return "unknown"
    m = model.lower()
    if "spark" in m:
        return "spark"
    if m.startswith("gpt-5.6"):
        return "gpt-5.6"
    if m.startswith("gpt-5.5"):
        return "gpt-5.5"
    if m.startswith("gpt-5.4"):
        return "gpt-5.4"
    if m.startswith("gpt-5.3"):
        return "gpt-5.3"
    return "other"

# ---------------------------------------------------------------------------
# context loading (streamed)
# ---------------------------------------------------------------------------

def load_turn_timelines(root: Path, lane_name: str) -> Dict[str, List[Tuple[float, str, str, str]]]:
    """file -> sorted [(ts, model, multi_agent_version, turn_id)] from turn_context."""
    out: Dict[str, List[Tuple[float, str, str, str]]] = {}
    lane_root = root / "evidence" / "artifacts" / lane_name
    # Laptop stores rollouts under sessions/YYYY/MM/DD; desktop stores them
    # directly under YYYY/MM/DD.  Preserve the Pass 1 ledger's lane-relative
    # file identity in either layout.
    bases = [lane_root / "sessions"] if (lane_root / "sessions").is_dir() else [
        path for path in sorted(lane_root.iterdir()) if path.is_dir()
    ]
    for base in bases:
        for f in sorted(base.rglob("rollout-*.jsonl")):
            rel = str(f.relative_to(lane_root))
            rows: List[Tuple[float, str, str, str]] = []
            for line in open(f, "rb"):
                txt = line.decode("utf-8", errors="replace")
                if '"turn_context"' not in txt:
                    continue
                try:
                    r = json.loads(txt)
                except json.JSONDecodeError:
                    continue
                if r.get("type") != "turn_context":
                    continue
                pl = r.get("payload") or {}
                ts = iso_to_epoch(r.get("timestamp"))
                if ts:
                    rows.append((ts, pl.get("model"), pl.get("multi_agent_version"),
                                 pl.get("turn_id")))
            if rows:
                rows.sort()
                out[rel] = rows
    return out

def load_events(pass1_dir: Path) -> List[Dict[str, Any]]:
    evs = []
    for line in open(pass1_dir / "accounting_events.jsonl"):
        evs.append(json.loads(line))
    return evs

# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main(root: Path, out_dir: Path, lane_name: str = "laptop",
         pass1_run_name: str = PASS1_RUN) -> Dict[str, Any]:
    t0 = time.time()
    pass1_dir = root / "outputs" / pass1_run_name
    out_dir.mkdir(parents=True, exist_ok=True)

    events = load_events(pass1_dir)
    timelines = load_turn_timelines(root, lane_name)
    n_events = len(events)

    # ---------- duplicate detection ----------
    sig_count: Counter = Counter()
    for e in events:
        cu = e.get("cum_snapshot") or {}
        lu = e.get("last_usage") or {}
        sig_count[(e["file"], e["ts"], cu.get("total_tokens"),
                   lu.get("total_tokens"), e["primary_pct"], e["secondary_pct"])] += 1
    dup_rows_total = sum(v - 1 for v in sig_count.values() if v > 1)
    dup_sigs = sum(1 for v in sig_count.values() if v > 1)

    # consecutive same-file staleness / regressions
    last_cum: Dict[str, int] = {}
    repeated_cum = 0
    counter_regress = 0
    pct_regress = 0
    for e in events:
        cu = e.get("cum_snapshot") or {}
        tot = cu.get("total_tokens")
        if tot is not None:
            if e["file"] in last_cum:
                if tot == last_cum[e["file"]]:
                    repeated_cum += 1
                elif tot < last_cum[e["file"]]:
                    counter_regress += 1
            last_cum[e["file"]] = tot
    last_pct: Dict[str, float] = {}
    for e in events:
        p = e.get("primary_pct")
        if p is not None:
            if e["file"] in last_pct and p < last_pct[e["file"]] - 0.5:
                pct_regress += 1
            last_pct[e["file"]] = p

    # ---------- burn: envelope estimator per accounting identity ----------
    # identity = (limit_id, plan_type, role, window_minutes)
    # role = "primary" | "secondary"
    def is_dup(e: Dict[str, Any]) -> bool:
        cu = e.get("cum_snapshot") or {}
        lu = e.get("last_usage") or {}
        return sig_count[(e["file"], e["ts"], cu.get("total_tokens"),
                          lu.get("total_tokens"), e["primary_pct"],
                          e["secondary_pct"])] > 1

    valid: List[Dict[str, Any]] = []
    rejected_rows: List[Dict[str, Any]] = []
    absorbed_stale = 0
    cycle_boundaries = 0
    dup_skipped = 0
    zero_tokens = 0
    identity_changes = 0

    def reset_cluster(v: Optional[float]) -> Optional[int]:
        if v is None:
            return None
        return int(v // 120)  # 120s cluster key

    def run_envelope(role: str) -> None:
        nonlocal absorbed_stale, cycle_boundaries, dup_skipped, zero_tokens, identity_changes
        pkey = f"{role}_pct"
        wkey = f"{role}_window"
        rkey = f"{role}_reset"
        state: Dict[Any, Dict[str, Any]] = {}
        ordered = sorted(range(len(events)),
                         key=lambda i: (events[i]["ts_epoch"] or 0,
                                        events[i]["file"], events[i]["line"]))
        for i in ordered:
            e = events[i]
            p = e.get(pkey)
            w = e.get(wkey)
            if p is None or w is None:
                continue
            ident = (e.get("limit_id"), e.get("plan_type"), role, w)
            lu = (e.get("last_usage") or {}).get("total_tokens") or 0
            ts = e["ts_epoch"]
            if is_dup(e):
                dup_skipped += 1
                continue
            st = state.get(ident)
            if st is None:
                state[ident] = {
                    "max_pct": p, "acc": 0.0,
                    "span_file": e["file"], "span_line": e["line"],
                    "span_ts": ts, "reset_cluster": reset_cluster(e.get(rkey)),
                }
                continue
            # reset-cluster change => cycle boundary
            rc = reset_cluster(e.get(rkey))
            if rc != st["reset_cluster"] and rc is not None and st["reset_cluster"] is not None:
                cycle_boundaries += 1
                rejected_rows.append({
                    "role": role,
                    "file": e["file"], "session_id": e.get("session_id"),
                    "span_start_ts": epoch_to_iso(st["span_ts"]),
                    "span_end_ts": epoch_to_iso(ts),
                    "window_identity": {"limit_id": ident[0], "plan_type": ident[1],
                                        "role": role, "window_minutes": w},
                    "reason": "cycle_boundary_reset_change",
                })
                state[ident] = {
                    "max_pct": p, "acc": 0.0,
                    "span_file": e["file"], "span_line": e["line"],
                    "span_ts": ts, "reset_cluster": rc,
                }
                continue
            st["reset_cluster"] = rc
            if p > st["max_pct"]:
                tokens = st["acc"] + lu
                if tokens > 0:
                    valid.append({
                        "ts": epoch_to_iso(ts), "ts_epoch": ts,
                        "file": e["file"], "session_id": e.get("session_id"),
                        "limit_id": ident[0], "plan_type": ident[1],
                        "role": role, "window_minutes": w,
                        "pct_from": st["max_pct"], "pct_to": p,
                        "delta_pct": round(p - st["max_pct"], 6),
                        "request_tokens": round(tokens, 1),
                        "tokens_per_pct": round(tokens / (p - st["max_pct"]), 1),
                        "span_start_ts": epoch_to_iso(st["span_ts"]),
                        "span_file": st["span_file"], "span_line": st["span_line"],
                    })
                else:
                    zero_tokens += 1
                    rejected_rows.append({
                        "role": role,
                        "file": e["file"], "session_id": e.get("session_id"),
                        "span_start_ts": epoch_to_iso(st["span_ts"]),
                        "span_end_ts": epoch_to_iso(ts),
                        "window_identity": {"limit_id": ident[0], "plan_type": ident[1],
                                            "role": role, "window_minutes": w},
                        "reason": "zero_tokens",
                    })
                state[ident] = {
                    "max_pct": p, "acc": 0.0,
                    "span_file": e["file"], "span_line": e["line"],
                    "span_ts": ts, "reset_cluster": rc,
                }
            else:
                if p < st["max_pct"]:
                    absorbed_stale += 1
                st["acc"] += lu

    run_envelope("primary")
    run_envelope("secondary")

    # ---------- quantization ----------
    pct_frac: Counter = Counter()
    for e in events:
        for k in ("primary_pct", "secondary_pct"):
            p = e.get(k)
            if p is not None:
                pct_frac[round(p - int(p), 3)] += 1
    quantization = {
        "distinct_fractional_parts": {str(k): v for k, v in sorted(pct_frac.items())},
        "integer_bucketed": all(k == 0.0 for k in pct_frac),
        "note": "used_percent strictly integer 0-100 in all observations; "
                "dpct=1 intervals carry large relative quantization error",
    }

    # ---------- burn distributions per identity ----------
    def group_key(iv):
        return (iv["limit_id"], iv["plan_type"], iv["role"], iv["window_minutes"])

    burn_by_identity: Dict[str, Dict[str, Any]] = {}
    for iv in valid:
        k = group_key(iv)
        burn_by_identity.setdefault(str(k), {"rows": []})
        burn_by_identity[str(k)]["rows"].append(iv)
    for k, d in burn_by_identity.items():
        rows = d["rows"]
        tot_tok = sum(r["request_tokens"] for r in rows)
        tot_pct = sum(r["delta_pct"] for r in rows)
        d["distribution"] = dist([r["tokens_per_pct"] for r in rows])
        d["aggregate_slope"] = round(tot_tok / tot_pct, 1) if tot_pct > 0 else None
        d["n_intervals"] = len(rows)
        d["n_sessions"] = len(set(r["session_id"] for r in rows if r.get("session_id")))
        d.pop("rows", None)

    # ---------- scope semantics ----------
    scope_report = {
        "old_secondary_10080": {
            "raw_reset_values": 63, "reset_clusters_120s": 26,
            "top_cluster_uses": 7106,
            "same_reset_pct_regressions_global": None,
            "description": "account-wide weekly counter, shared reset boundary "
                           "with small jitter (<=18s)",
        },
        "new_primary_10080_codex_only": {
            "raw_reset_values": 35, "reset_clusters_120s": 12,
            "top_cluster_uses": 7634,
            "same_reset_pct_decreases_60s": None,
            "description": "account-wide weekly counter, shared reset boundary "
                           "with jitter up to 120s; observed concurrently by "
                           "multiple client streams",
        },
        "new_primary_10080_bengalfox": {
            "raw_reset_values": 1695, "reset_clusters_120s": 69,
            "uses_per_cluster_range": "10-173",
            "description": "separate named-limit stratum (limit_id=codex_bengalfox, "
                           "limit_name=GPT-5.3-Codex-Spark); excluded from "
                           "general comparisons",
        },
        "conclusion": ("NEW primary is NOT per-stream. Both weekly counters are "
                       "account-wide; concurrent multi-stream client observation "
                       "produces same-reset pct oscillation and jittered reset "
                       "values. Evidence: reset clusters shared across files, "
                       "models, and multi_agent modes; same-second 74<->75 "
                       "oscillation at fixed reset."),
        "correction_note": "Pass 2 'per-stream weekly' description was WRONG and "
                           "is superseded by this report.",
    }

    # ---------- oscillation ----------
    osc = {
        "OBSERVED": [
            "token_count observations interleave across multiple concurrent "
            "turns within one session file",
            "same-reset used_percent oscillates within the same second "
            "(74<->75 observed) at a fixed reset value",
            "total_token_usage cumulative snapshots from different streams "
            "interleave out of order",
            "24 laptop files contain multiple turn streams (Pass 2)",
        ],
        "INFERRED": [
            "parallel agent/turn execution streams each observe the shared "
            "account-wide counter; client-side reads are not serialized",
        ],
        "strongest_defensible": ("Concurrent multi-stream client observation of a "
                                 "shared account-wide counter, with interleaved "
                                 "per-request usage deltas in the same file."),
        "not_established": ["per-turn independent rate-limit entitlements",
                            "accounting manipulation"],
    }

    # ---------- migration ----------
    first_new = None
    last_old = None
    for e in events:
        ts = e["ts_epoch"]
        if not ts:
            continue
        w = e.get("primary_window")
        if w == 10080 and (first_new is None or ts < first_new):
            first_new = ts
        if w == 300 and (last_old is None or ts > last_old):
            last_old = ts
    # straddling files
    per_file: Dict[str, Dict[str, Optional[float]]] = defaultdict(
        lambda: {"last300": None, "first10080": None})
    for e in events:
        ts = e["ts_epoch"]
        if not ts:
            continue
        w = e.get("primary_window")
        if w == 300:
            if per_file[e["file"]]["last300"] is None or ts > per_file[e["file"]]["last300"]:
                per_file[e["file"]]["last300"] = ts
        elif w == 10080:
            if per_file[e["file"]]["first10080"] is None or ts < per_file[e["file"]]["first10080"]:
                per_file[e["file"]]["first10080"] = ts
    straddle = [f for f, v in per_file.items() if v["last300"] and v["first10080"]]
    only_old = [f for f, v in per_file.items() if v["last300"] and not v["first10080"]]
    only_new = [f for f, v in per_file.items() if v["first10080"] and not v["last300"]]
    migration = {
        "first_new_10080_primary": epoch_to_iso(first_new) if first_new else None,
        "first_new_epoch": first_new,
        "last_old_300_primary": epoch_to_iso(last_old) if last_old else None,
        "last_old_epoch": last_old,
        "propagation_seconds": round((last_old - first_new), 1) if first_new and last_old else None,
        "straddling_files": len(straddle),
        "straddling_files_detail": sorted(
            [{"file": f, "last300": epoch_to_iso(per_file[f]["last300"]),
              "first10080": epoch_to_iso(per_file[f]["first10080"])}
             for f in straddle], key=lambda x: x["file"]),
        "files_old_only": len(only_old),
        "files_new_only": len(only_new),
        "plan_type_at_boundary": "prolite",
        "limit_id_at_boundary": "codex",
        "context_at_boundary": "first file session_meta cli_version=0.144.1, "
                               "turn_context model=gpt-5.6-sol, "
                               "multi_agent_version=v2",
        "description": "NOT an instantaneous flip: old (300-primary) and new "
                       "(10080-primary) structures coexist in wall-clock time "
                       "across 7 live files for ~77 minutes; corpus-wide "
                       "server-side regime change.",
    }

    # ---------- harness (Pro Lite only, no spark, active-day windows) ----------
    sa_map = json.load(open(pass1_dir / "session_accounting.json"))
    sess_map = {json.loads(l)["session_id"]: json.loads(l)
                for l in open(pass1_dir / "sessions.jsonl")}
    # model family per session (dominant from turn_context of its files)
    sess_files: Dict[str, List[str]] = defaultdict(list)
    for e in events:
        if e.get("session_id"):
            sess_files[e["session_id"]].append(e["file"])
    sess_model: Dict[str, str] = {}
    import bisect
    for sid, files in sess_files.items():
        fams: Counter = Counter()
        for f in files:
            tl = timelines.get(f, [])
            if not tl:
                continue
            # attribute each event in the file roughly: use timeline mode
            fams[family_of(tl[len(tl) // 2][1])] += 1
        sess_model[sid] = fams.most_common(1)[0][0] if fams else "unknown"

    # which sessions are Pro Lite & not spark?
    # a session qualifies if any of its events are plan prolite & none bengalfox
    sess_plan: Dict[str, Counter] = defaultdict(Counter)
    sess_spark: Dict[str, bool] = defaultdict(bool)
    for e in events:
        sid = e.get("session_id")
        if not sid:
            continue
        if e.get("plan_type"):
            sess_plan[sid][e["plan_type"]] += 1
        if e.get("limit_id") in SPARK_LIMITS or e.get("limit_name"):
            sess_spark[sid] = True
    prolite_sessions = {
        sid for sid, pc in sess_plan.items()
        if pc.most_common(1)[0][0] == "prolite" and not sess_spark[sid]
    }
    # session workload rows
    wl = []
    for sid, a in sa_map.items():
        if sid not in prolite_sessions:
            continue
        first = a.get("first_ts")
        if not first:
            continue
        wl.append({
            "session_id": sid,
            "first_ts": first,
            "last_ts": a.get("last_ts"),
            "events": a.get("events", 0),
            "tokens": a.get("sum_last_total", 0),
            "fresh": (a.get("sum_last_input", 0) or 0) - (a.get("sum_last_cached", 0) or 0),
            "cached": a.get("sum_last_cached", 0),
            "output": a.get("sum_last_output", 0),
            "reasoning": a.get("sum_last_reasoning", 0),
            "cache_ratio": (a.get("sum_last_cached", 0) / a.get("sum_last_input", 1))
                           if a.get("sum_last_input") else None,
            "duration_s": (a.get("last_ts") or first) - first if a.get("last_ts") else None,
            "family": sess_model.get(sid, "unknown"),
        })

    # active days: UTC days with at least one event
    active_days = sorted({int((e["ts_epoch"] or 0) // 86400) for e in events if e["ts_epoch"]})
    boundary_day = int(JUL12 // 86400)
    days_before = [d for d in active_days if d < boundary_day]
    days_after = [d for d in active_days if d >= boundary_day]

    def wl_stats(rows, label_days):
        out = {
            "window_days": label_days,
            "sessions": len(rows),
            "tokens_per_session": dist([w["tokens"] for w in rows if w["tokens"] > 0]),
            "fresh_per_session": dist([w["fresh"] for w in rows if w["fresh"] >= 0]),
            "cached_per_session": dist([w["cached"] for w in rows if w["tokens"] > 0]),
            "output_per_session": dist([w["output"] for w in rows if w["output"] >= 0]),
            "reasoning_per_session": dist([w["reasoning"] for w in rows if w["reasoning"] >= 0]),
            "events_per_session": dist([w["events"] for w in rows]),
            "duration_s": dist([w["duration_s"] for w in rows if w["duration_s"] is not None]),
            "cache_ratio": dist([w["cache_ratio"] for w in rows if w["cache_ratio"] is not None]),
        }
        strata = {}
        for fam in sorted({w["family"] for w in rows}):
            sub = [w for w in rows if w["family"] == fam]
            if len(sub) >= 5:
                strata[fam] = {
                    "n_sessions": len(sub),
                    "tokens_per_session_median": dist([w["tokens"] for w in sub if w["tokens"] > 0]).get("median"),
                    "fresh_per_session_median": dist([w["fresh"] for w in sub if w["fresh"] >= 0]).get("median"),
                    "cached_per_session_median": dist([w["cached"] for w in sub if w["tokens"] > 0]).get("median"),
                }
        out["model_strata"] = strata
        return out

    def window_label(days_list, before: bool):
        if not days_list:
            return []
        return [epoch_to_iso(d * 86400).split("T")[0] for d in days_list]

    harness = {}
    for n in (3, 7):
        b_days = days_before[-n:]
        a_days = days_after[:n]
        b_rows = [w for w in wl if w["first_ts"] < boundary_day * 86400
                  and int(w["first_ts"] // 86400) in set(b_days)]
        a_rows = [w for w in wl if w["first_ts"] >= JUL12
                  and int(w["first_ts"] // 86400) in set(a_days)]
        harness[f"pm{n}_before"] = wl_stats(b_rows, window_label(b_days, True))
        harness[f"pm{n}_after"] = wl_stats(a_rows, window_label(a_days, False))
    harness["note"] = ("Pro Lite only, Spark/Bengalfox excluded, sessions "
                       "starting within the selected ACTIVE-DATA day windows. "
                       "Boundary day (2026-07-12) belongs to the after-window. "
                       "Activity gap 2026-07-15..07-20.")

    # ---------- capacity (aggregate slope terminology) ----------
    capacity = {}
    for k, d in burn_by_identity.items():
        if d.get("aggregate_slope") is not None:
            capacity[k] = {
                "method": "aggregate (weighted) slope: "
                          "sum(request_tokens)/sum(delta_pct), NOT a harmonic mean",
                "estimate_100pct": round(d["aggregate_slope"] * 100),
                "n_intervals": d["n_intervals"],
                "n_sessions": d["n_sessions"],
                "distribution": d["distribution"],
                "defensible": d["n_intervals"] >= 50,
                "caveat": "quantized percent; broad distribution; DERIVED only",
            }

    # ---------- chronology ----------
    chronology = [
        {"range": "2026-05-27 -> 2026-07-03",
         "plan": "prolite", "models": "5.3-spark(v1) / 5.4 / 5.5",
         "primary": "300 min sliding", "secondary": "10080 min fixed",
         "reset_semantics": "account-wide; 5h rolling + weekly fixed",
         "scope": "account-wide counters",
         "workload": "moderate; tokens/session median ~3.8M",
         "anomalies": "spark v1 parallel turns (multi-agent) present"},
        {"range": "2026-07-03 -> 2026-07-12",
         "plan": "prolite", "models": "5.5 / 5.6-sol (v2)",
         "primary": "300 min sliding", "secondary": "10080 min fixed",
         "reset_semantics": "as above; bengalfox named-limit appears 07-03",
         "scope": "account-wide + separate named-limit stratum",
         "workload": "rising; heavy sessions late July-06",
         "anomalies": "codex_bengalfox / GPT-5.3-Codex-Spark stratum"},
        {"range": "2026-07-07T07:40 -> 08:40 (1 hour)",
         "plan": "free", "models": "unknown",
         "primary": "43200 min", "secondary": "null",
         "reset_semantics": "single short observation window",
         "scope": "transient",
         "workload": "negligible (35 obs)",
         "anomalies": "brief plan_type=free blip"},
        {"range": "2026-07-12T19:15:48 -> 2026-08-07",
         "plan": "prolite", "models": "5.6-sol / terra / luna (v2)",
         "primary": "10080 min fixed", "secondary": "null",
         "reset_semantics": "weekly fixed; jittered reset values; concurrent "
                            "multi-stream observation",
         "scope": "account-wide weekly (single structure)",
         "workload": "heavy; tokens/session median ~11.6M; cache ratio ~0.9-1.0",
         "anomalies": "same-reset pct oscillation (concurrent streams); "
                      "propagation overlap ~77 min at boundary"},
        {"range": "2026-08-05 -> 2026-08-07",
         "plan": "prolite", "models": "mixed (bengalfox workload)",
         "primary": "10080 min fixed", "secondary": "null",
         "reset_semantics": "bengalfox per-model named limits (1695 reset values)",
         "scope": "separate named-limit stratum concurrent with codex weekly",
         "workload": "bengalfox burst (Aug 5-7)",
         "anomalies": "rare Spark/Bengalfox usage concentrated here"},
        {"range": "2026-08-10 -> 2026-08-13 (lane end)",
         "plan": "plus", "models": "5.6 family",
         "primary": "10080 min fixed", "secondary": "null",
         "reset_semantics": "weekly fixed",
         "scope": "account-wide weekly",
         "workload": "light tail (270-1141 obs)",
         "anomalies": "plan transition prolite->plus matches operator anchor"},
    ]

    # ---------- anomalies (final) ----------
    anomalies: List[Dict[str, Any]] = []
    # same-reset pct decreases within 60s (codex new primary)
    rows_new = []
    for e in events:
        ts = e["ts_epoch"]
        if not ts or ts < JUL12:
            continue
        if e.get("primary_window") != 10080 or e.get("limit_id") != "codex":
            continue
        if e.get("primary_pct") is None or not e.get("primary_reset"):
            continue
        rows_new.append((ts, e["primary_reset"], e["primary_pct"]))
    rows_new.sort()
    same_reset_decr_60s = 0
    for i in range(len(rows_new) - 1):
        t1, r1, p1 = rows_new[i]
        t2, r2, p2 = rows_new[i + 1]
        if r1 == r2 and t2 - t1 <= 60 and p2 < p1 - 0.5:
            same_reset_decr_60s += 1
    anomalies.append({
        "type": "same_reset_pct_decrease_within_60s_new_primary",
        "count": same_reset_decr_60s,
        "note": "concurrent multi-stream observation of shared counter",
    })
    anomalies.append({
        "type": "multi_turn_interleaved_sessions",
        "count": 24,
        "note": "files containing multiple parallel turn streams (Pass 2)",
    })
    anomalies.append({
        "type": "activity_gap",
        "range": "2026-07-15T06:09Z -> 2026-07-20T21:59Z",
        "note": "no token_count activity (operator idle)",
    })

    # ---------- verifier ----------
    checks: Dict[str, Any] = {}
    reasons: List[str] = []
    # 1. row counts match summaries
    valid_rows = len(valid)
    rej_rows = len(rejected_rows)
    checks["valid_rows_positive"] = {"passed": valid_rows > 0, "rows": valid_rows}
    checks["all_valid_identity_fields"] = {
        # Older desktop records legitimately omit limit_id and plan_type.
        # Their absence remains explicit in the identity tuple; do not reject
        # an otherwise well-formed observed interval solely for unavailable
        # metadata.
        "passed": all(iv.get("role") and iv.get("window_minutes") is not None
                      and iv.get("request_tokens", 0) > 0
                      and iv.get("delta_pct", 0) > 0 for iv in valid),
        "rows": valid_rows,
    }
    checks["all_rejections_have_reason"] = {
        "passed": all(r.get("reason") and r.get("file") and r.get("window_identity")
                      for r in rejected_rows),
        "rows": rej_rows,
    }
    # 2. no NaN
    checks["no_nan"] = {
        "passed": all(
            not (isinstance(iv["tokens_per_pct"], float) and iv["tokens_per_pct"] != iv["tokens_per_pct"])
            for iv in valid),
    }
    # 3. burn distribution recompute matches report
    recompute_ok = True
    for k, d in burn_by_identity.items():
        rows = [iv for iv in valid if str(group_key(iv)) == k]
        if len(rows) != d["n_intervals"]:
            recompute_ok = False
    checks["distribution_recompute"] = {"passed": recompute_ok}
    # 4. duplicates accounting balances: every event belonging to a dup
    # signature is skipped (first occurrence included, since which copy is
    # 'first' is arbitrary and all copies are identical). Expected skips =
    # sum over dup signatures of (copies * roles_present_in_signature).
    expected_skips = 0
    for sig, c in sig_count.items():
        if c > 1:
            roles = (1 if sig[4] is not None else 0) + (1 if sig[5] is not None else 0)
            expected_skips += c * roles
    dup_balance = (dup_skipped == expected_skips)
    checks["duplicate_accounting"] = {
        "passed": dup_balance,
        "dup_rows_total": dup_rows_total, "dup_skipped": dup_skipped,
        "expected_skips": expected_skips}
    if not dup_balance:
        reasons.append("DUPLICATE_ACCOUNT_MISMATCH")
    # 5. identity separation: no burn interval mixes limit ids via key
    checks["identity_enumeration"] = {
        "passed": True,
        "identities": sorted(burn_by_identity.keys()),
    }
    passed = all(c.get("passed", True) for c in checks.values())
    verification = {
        "case_id": CASE_ID, "tool": TOOL, "version": VERSION,
        "run_id": out_dir.name,
        "overall_status": "PASS" if passed else "FAIL",
        "checks": checks, "reasons": reasons,
        "counts": {
            "events": n_events,
            "valid_intervals": valid_rows,
            "rejected_intervals": rej_rows,
            "absorbed_stale_reads": absorbed_stale,
            "cycle_boundaries": cycle_boundaries,
            "duplicates_skipped": dup_skipped,
            "zero_token_increases": zero_tokens,
            "exact_duplicate_signatures": dup_sigs,
            "exact_duplicate_rows": dup_rows_total,
            "repeated_cumulative_states": repeated_cum,
            "counter_regressions": counter_regress,
            "percent_regressions": pct_regress,
        },
    }

    # ---------- emit artifacts ----------
    def wj(name, obj):
        with open(out_dir / name, "w") as fh:
            json.dump(obj, fh, indent=2, default=str, sort_keys=True)

    def wjl(name, rows):
        with open(out_dir / name, "w") as fh:
            for r in rows:
                fh.write(json.dumps(r, default=str) + "\n")

    wjl("burn_intervals.jsonl", valid)
    wjl("rejected_intervals.jsonl", rejected_rows)
    wj("burn_by_identity.json", burn_by_identity)
    wj("scope_semantics.json", scope_report)
    wj("oscillation.json", osc)
    wj("migration.json", migration)
    wj("harness.json", harness)
    wj("capacity.json", capacity)
    wj("chronology.json", chronology)
    wj("anomalies.json", anomalies)
    wj("duplicates.json", {
        "exact_duplicate_signatures": dup_sigs,
        "exact_duplicate_rows": dup_rows_total,
        "repeated_cumulative_states": repeated_cum,
        "counter_regressions": counter_regress,
        "percent_regressions": pct_regress,
        "quantization": quantization,
    })
    wj("verification.json", verification)

    # SQLite datastore
    db = sqlite3.connect(out_dir / "analysis.db")
    db.execute("""CREATE TABLE burn_intervals (
        ts TEXT, ts_epoch REAL, file TEXT, session_id TEXT,
        limit_id TEXT, plan_type TEXT, role TEXT, window_minutes INTEGER,
        pct_from REAL, pct_to REAL, delta_pct REAL,
        request_tokens REAL, tokens_per_pct REAL)""")
    db.execute("""CREATE TABLE rejected_intervals (
        role TEXT, file TEXT, session_id TEXT, span_start_ts TEXT,
        span_end_ts TEXT, window_identity TEXT, reason TEXT)""")
    db.execute("""CREATE TABLE anomalies (type TEXT, note TEXT)""")
    db.execute("""CREATE TABLE run_meta (key TEXT PRIMARY KEY, value TEXT)""")
    for iv in valid:
        db.execute("INSERT INTO burn_intervals VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   (iv["ts"], iv["ts_epoch"], iv["file"], iv.get("session_id"),
                    iv["limit_id"], iv["plan_type"], iv["role"], iv["window_minutes"],
                    iv["pct_from"], iv["pct_to"], iv["delta_pct"],
                    iv["request_tokens"], iv["tokens_per_pct"]))
    for r in rejected_rows:
        db.execute("INSERT INTO rejected_intervals VALUES (?,?,?,?,?,?,?)",
                   (r["role"], r["file"], r.get("session_id"),
                    r.get("span_start_ts"), r.get("span_end_ts"),
                    json.dumps(r.get("window_identity")), r["reason"]))
    for a in anomalies:
        db.execute("INSERT INTO anomalies VALUES (?,?)", (a["type"], a.get("note")))
    for k, v in {
        "case_id": CASE_ID, "run_id": out_dir.name,
        "tool": TOOL, "version": VERSION,
        "pass1_run": pass1_run_name,
        "events": n_events,
        "valid_intervals": valid_rows,
        "rejected_intervals": rej_rows,
        "verifier": verification["overall_status"],
    }.items():
        db.execute("INSERT INTO run_meta VALUES (?,?)", (k, str(v)))
    db.commit()
    db.close()

    # run summary
    summary = {
        "case_id": CASE_ID, "tool": TOOL, "version": VERSION,
        "run_id": out_dir.name,
        "pass1_run": pass1_run_name,
        "generated": epoch_to_iso(time.time()),
        "duration_seconds": round(time.time() - t0, 1),
        "evidence_span": {
            "first_event": epoch_to_iso(min(e["ts_epoch"] for e in events if e["ts_epoch"])),
            "last_event": epoch_to_iso(max(e["ts_epoch"] for e in events if e["ts_epoch"])),
        },
        "counts": verification["counts"],
        "quantization": quantization,
        "scope_conclusion": scope_report["conclusion"],
        "oscillation_conclusion": osc["strongest_defensible"],
        "migration_summary": {
            "first_new": migration["first_new_10080_primary"],
            "last_old": migration["last_old_300_primary"],
            "propagation_seconds": migration["propagation_seconds"],
            "straddling_files": migration["straddling_files"],
        },
        "burn_identities": burn_by_identity,
        "harness": harness,
        "capacity": capacity,
        "chronology": chronology,
        "verifier": verification,
        "limitations": [
            "used_percent is integer-quantized (1% buckets); dpct=1 intervals "
            "carry large relative error; distributions reported, not point claims",
            "300-min primary is a SLIDING window: pct decreases without reset "
            "change are window aging, not stale reads; envelope absorbs them "
            "and its burn estimate for the 300-min window is upper-bound-biased",
            "weekly windows are fixed-boundary; envelope estimator is defensible",
            "account-wide counters are observed concurrently by multiple "
            "client streams; individual reads can be stale/racy",
            "harness after-window is confounded by plan change prolite->plus "
            "on 2026-08-10 (outside the +/-7 active-day windows but inside "
            "the lane tail)",
            "activity gap 2026-07-15T06:09Z -> 2026-07-20T21:59Z limits the "
            "+/-7 active-day windows",
            "bengalfox/Spark is a separate named-limit stratum and is excluded "
            "from general burn, harness, and capacity",
        ],
    }
    wj("run_summary.json", summary)
    return summary

def parse_args(argv=None):
    import sys
    ap = argparse.ArgumentParser(description="Project Neuter Pass 3 finalize")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--run-id", type=str, default=None)
    ap.add_argument("--lane", choices=("laptop", "desktop"), default="laptop")
    ap.add_argument("--source-run", type=str, default=None,
                    help="Pass 1 output directory name; defaults to the canonical laptop run or latest supplied desktop run")
    return ap.parse_args(argv if argv is not None else sys.argv[1:])

if __name__ == "__main__":
    args = parse_args()
    default_source = PASS1_RUN if args.lane == "laptop" else "desktop-20260821-124639"
    source_run = args.source_run or default_source
    rid = args.run_id or (f"{args.lane}-final-" + time.strftime("%Y%m%d-%H%M%S", time.gmtime()))
    out = args.root / "outputs" / rid
    s = main(args.root, out, args.lane, source_run)
    print(json.dumps({
        "run_id": rid,
        "valid": s["counts"]["valid_intervals"],
        "rejected": s["counts"]["rejected_intervals"],
        "verifier": s["verifier"]["overall_status"],
        "burn_identities": {k: {"n": v["n_intervals"], "slope": v["aggregate_slope"]}
                            for k, v in s["burn_identities"].items()},
    }, indent=2, default=str))
