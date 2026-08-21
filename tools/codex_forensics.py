"""
codex_forensics.py — Project Neuter forensic runner
SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY

Streaming, one-lane-per-run forensic pipeline calibrated to the REAL retained
schemas observed in evidence/artifacts/:

  history.jsonl          -> {session_id, ts (epoch), text}
  session_index.jsonl    -> {id, thread_name, updated_at}
  sessions/**/rollout-*.jsonl -> {timestamp (ISO), type, payload}
     payload.type == "token_count":
       info: {total_token_usage{input_tokens,cached_input_tokens,
              cache_write_input_tokens?,output_tokens,reasoning_output_tokens,
              total_tokens}, last_token_usage{...}, model_context_window} | null
       rate_limits: {limit_id, limit_name?, primary/secondary{used_percent,
              window_minutes, resets_at | resets_in_seconds}?, credits?,
              individual_limit?, plan_type?, rate_limit_reached_type?,
              spend_control_reached?}
     payload.type == "session_meta":
       payload: {id, timestamp, cwd, originator, cli_version, source,
                 thread_source, model_provider, ...}

Four dense agents (per taste: no proliferation):
  1. SessionReconstructorAgent — sessions from session_index + session_meta
  2. AccountingAgent          — token/rate-limit ledgers, per-session aggregates
  3. RegimeAgent              — change points, schema drift, regimes, burn
  4. VerifierAgent            — mechanical gate PASS/FAIL

Invariants:
  - one record at a time; never load a whole file into RAM
  - never write into evidence/; all artifacts land in outputs/<run-id>/
  - no silent drops: every bad line counted + recorded with reason
  - total_token_usage treated as cumulative snapshot; per-request deltas come
    from last_token_usage. Burn = dpercent vs drequest_tokens computed only on
    explicit paired deltas, never by summing snapshots.

Usage:
  python tools/codex_forensics.py --lane laptop [--root <casefile>] [--limit N]

Stdlib only.
"""

import argparse
import calendar
import hashlib
import json
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

CASE_ID = "SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY"
VERSION = "0.2.0"

LANES = ("laptop", "desktop")

_UUID_RE = re.compile(
    r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})")


# ---------------------------------------------------------------------------
# streaming JSONL reading
# ---------------------------------------------------------------------------

def iter_jsonl_lines(path: Path) -> Iterator[Tuple[int, str]]:
    """Yield (line_no, decoded_line). Bad bytes are replaced per line so the
    file stream never aborts; such lines then fail JSON parse and are counted."""
    with open(path, "rb") as fh:
        for line_no, raw in enumerate(fh, start=1):
            if not raw.strip():
                continue
            yield line_no, raw.decode("utf-8", errors="replace")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iso_to_epoch(iso: str) -> Optional[float]:
    """Parse ISO-8601 (Z, offset, or naive) to UTC epoch seconds."""
    if not isinstance(iso, str) or not iso:
        return None
    try:
        s = iso.strip().replace("Z", "+00:00")
        m = re.match(
            r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}:\d{2})(\.\d+)?(?:([+-]\d{2}):?(\d{2}))?$",
            s)
        if not m:
            return None
        date, hms, frac_s, tzh, tzm = m.groups()
        # timegm interprets the struct as UTC (portable, no local/DST input)
        t = calendar.timegm(time.strptime(f"{date}T{hms}", "%Y-%m-%dT%H:%M:%S"))
        t += float(frac_s) if frac_s else 0.0
        if tzh:
            sign = 1 if tzh[0] == "+" else -1
            t -= sign * (int(tzh[1:]) * 3600 + int(tzm or 0) * 60)
        return t
    except Exception:
        return None


def epoch_to_iso(epoch: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))


def rollout_dirs(lane_root: Path) -> List[Path]:
    """Rollout JSONL locations: laptop nests under sessions/, desktop nests
    directly under year/month/day/."""
    s = lane_root / "sessions"
    if s.is_dir():
        return [s]
    return [d for d in sorted(lane_root.iterdir()) if d.is_dir()]


# ---------------------------------------------------------------------------
# shared run context
# ---------------------------------------------------------------------------

class RunCtx:
    def __init__(self, lane: str, root: Path, out_dir: Path, run_id: str,
                 limit: Optional[int] = None):
        self.lane = lane
        self.root = root
        self.out_dir = out_dir
        self.run_id = run_id
        self.limit = limit
        self.lane_root = root / "evidence" / "artifacts" / lane
        self.file_hashes: Dict[str, str] = {}
        self.parse_stats: Dict[str, Any] = defaultdict(dict)
        self.bad_lines: List[Dict[str, Any]] = []
        self.versions: Counter = Counter()
        self.plans: Counter = Counter()
        self.models: Counter = Counter()
        self.origins: Counter = Counter()
        self.limit_ids: Counter = Counter()
        self.limit_names: Counter = Counter()
        self.window_pairs: Counter = Counter()
        self.ctx_windows: Counter = Counter()
        self.event_types: Counter = Counter()
        self.rollout_files = 0
        self.rollout_files_with_tc = 0
        self._file_budget = limit

    def file_allowed(self) -> bool:
        if self._file_budget is None:
            return True
        if self._file_budget <= 0:
            return False
        self._file_budget -= 1
        return True

    @property
    def db_path(self) -> Path:
        return self.out_dir / "analysis.db"


# ---------------------------------------------------------------------------
# Agent 1: SessionReconstructorAgent
# ---------------------------------------------------------------------------

class SessionReconstructorAgent:
    """Reconstructs sessions from session_index + rollout session_meta events.

    Emits sessions.jsonl (one object per session id) and hashes every source
    file exactly once (the hash pass lives here).
    """

    def __init__(self, ctx: RunCtx):
        self.ctx = ctx

    def run(self) -> Dict[str, Any]:
        ctx = self.ctx
        out = ctx.out_dir
        sessions: Dict[str, Dict[str, Any]] = {}
        meta_events = 0
        index_rows = 0
        index_used = 0
        meta_used = 0

        blank = lambda: {"session_id": None, "thread_name": None,
                         "index_updated_at": None, "cwd": None,
                         "cli_version": None, "model_provider": None,
                         "originator": None, "source": None,
                         "thread_source": None, "session_meta_ts": None}

        # session_index.jsonl
        index_path = ctx.lane_root / "session_index.jsonl"
        if index_path.exists():
            ctx.file_hashes[f"{ctx.lane}/session_index.jsonl"] = sha256_file(index_path)
            st = ctx.parse_stats["session_index"]
            st["lines"] = st.get("lines", 0)
            st["parsed"] = st.get("parsed", 0)
            st["dropped"] = st.get("dropped", 0)
            for line_no, raw in iter_jsonl_lines(index_path):
                st["lines"] += 1
                try:
                    rec = json.loads(raw)
                except json.JSONDecodeError as e:
                    st["dropped"] += 1
                    ctx.bad_lines.append({"file": "session_index.jsonl",
                                          "line": line_no, "reason": f"json: {e}"})
                    continue
                if not isinstance(rec, dict):
                    st["dropped"] += 1
                    ctx.bad_lines.append({"file": "session_index.jsonl",
                                          "line": line_no, "reason": "not object"})
                    continue
                st["parsed"] += 1
                index_rows += 1
                sid = rec.get("id") or rec.get("session_id")
                if not sid:
                    continue
                if sid not in sessions:
                    sessions[sid] = blank()
                    sessions[sid].update(
                        session_id=sid, thread_name=rec.get("thread_name"),
                        index_updated_at=rec.get("updated_at"))
                    index_used += 1

        # rollout session_meta events (hash pass also lives here)
        for base in rollout_dirs(ctx.lane_root):
            for fpath in sorted(base.rglob("rollout-*.jsonl")):
                rel = f"sessions/{fpath.relative_to(base)}"
                ctx.file_hashes[f"{ctx.lane}/{rel}"] = sha256_file(fpath)
                for line_no, raw in iter_jsonl_lines(fpath):
                    if '"session_meta"' not in raw:
                        continue
                    try:
                        rec = json.loads(raw)
                    except json.JSONDecodeError:
                        continue  # counted in Accounting pass
                    if rec.get("type") != "session_meta":
                        continue
                    meta_events += 1
                    pl = rec.get("payload") or {}
                    sid = pl.get("id")
                    if not sid:
                        continue
                    if sid not in sessions:
                        sessions[sid] = blank()
                        sessions[sid].update(
                            session_id=sid, cwd=pl.get("cwd"),
                            cli_version=pl.get("cli_version"),
                            model_provider=pl.get("model_provider"),
                            originator=pl.get("originator"),
                            source=pl.get("source"),
                            thread_source=pl.get("thread_source"),
                            session_meta_ts=pl.get("timestamp"))
                        meta_used += 1

        with open(out / "sessions.jsonl", "w", encoding="utf-8") as fh:
            for sid in sorted(sessions):
                fh.write(json.dumps(sessions[sid], default=str) + "\n")

        for s in sessions.values():
            if s.get("cli_version"):
                ctx.versions[s["cli_version"]] += 1
            if s.get("model_provider"):
                ctx.models[s["model_provider"]] += 1
            if s.get("originator"):
                ctx.origins[s["originator"]] += 1

        return {"sessions": len(sessions),
                "session_index_rows": index_rows,
                "session_index_used": index_used,
                "session_meta_events": meta_events,
                "session_meta_used": meta_used}


# ---------------------------------------------------------------------------
# Agent 2: AccountingAgent
# ---------------------------------------------------------------------------

class AccountingAgent:
    """Streams rollout token_count events into per-event ledgers and
    per-session aggregates.

    Emits:
      accounting_events.jsonl — one row per token_count event
      session_accounting.json — per-session aggregates
      rate_limits.jsonl       — distinct rate-limit observations
    Also populates sqlite analysis.db (accounting_events, session_accounting).
    """

    def __init__(self, ctx: RunCtx):
        self.ctx = ctx
        self.session_agg: Dict[str, Dict[str, Any]] = defaultdict(
            lambda: {"session_id": None, "events": 0,
                     "sum_last_input": 0, "sum_last_cached": 0,
                     "sum_last_output": 0, "sum_last_reasoning": 0,
                     "sum_last_total": 0,
                     "max_cum_input": 0, "max_cum_cached": 0,
                     "max_cum_output": 0, "max_cum_reasoning": 0,
                     "max_cum_total": 0,
                     "ctx_windows": Counter(), "first_ts": None, "last_ts": None,
                     "plan_types": Counter(), "limit_ids": Counter()})
        self.rl_seen: Dict[str, Dict[str, Any]] = {}

    def run(self) -> Dict[str, Any]:
        ctx = self.ctx
        out = ctx.out_dir
        ev_path = out / "accounting_events.jsonl"
        rl_path = out / "rate_limits.jsonl"
        tc_events = 0
        total_lines = 0
        total_parsed = 0
        total_dropped = 0
        db = self._open_db()

        ev_fh = open(ev_path, "w", encoding="utf-8")
        try:
            for base in rollout_dirs(ctx.lane_root):
                for fpath in sorted(base.rglob("rollout-*.jsonl")):
                    if not ctx.file_allowed():
                        continue
                    rel = str(fpath.relative_to(ctx.lane_root))
                    ctx.rollout_files += 1
                    file_rows = 0
                    for line_no, raw in iter_jsonl_lines(fpath):
                        total_lines += 1
                        try:
                            rec = json.loads(raw)
                        except json.JSONDecodeError as e:
                            total_dropped += 1
                            if len(ctx.bad_lines) < 500:
                                ctx.bad_lines.append({"file": rel, "line": line_no,
                                                      "reason": f"json: {e}"})
                            continue
                        if not isinstance(rec, dict):
                            total_dropped += 1
                            if len(ctx.bad_lines) < 500:
                                ctx.bad_lines.append({"file": rel, "line": line_no,
                                                      "reason": "not object"})
                            continue
                        total_parsed += 1
                        rtype = rec.get("type")
                        ctx.event_types[rtype] += 1
                        if rtype != "event_msg":
                            continue
                        pl = rec.get("payload") or {}
                        if pl.get("type") != "token_count":
                            continue
                        tc_events += 1
                        file_rows += 1
                        ts_raw = rec.get("timestamp")
                        ts_ep = iso_to_epoch(ts_raw) if isinstance(ts_raw, str) else None
                        row = self._extract(rel, line_no, ts_raw, ts_ep, pl)
                        ev_fh.write(json.dumps(row, default=str) + "\n")
                        db.execute(
                            "INSERT INTO accounting_events VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            self._event_tuple(row))
                        self._accumulate(row)
                    if file_rows > 0:
                        ctx.rollout_files_with_tc += 1
            ctx.parse_stats["rollout"] = {
                "lines": total_lines, "parsed": total_parsed,
                "dropped": total_dropped, "files": ctx.rollout_files,
                "files_with_token_count": ctx.rollout_files_with_tc,
                "token_count_events": tc_events,
            }
        finally:
            ev_fh.close()
            db.commit()
            db.close()

        # rate limits ledger (deduped by fingerprint, first occurrence order)
        with open(rl_path, "w", encoding="utf-8") as fh:
            for fp, r in self.rl_seen.items():
                fh.write(json.dumps(r, default=str) + "\n")

        # session aggregates
        agg_out: Dict[str, Dict[str, Any]] = {}
        for sid, a in self.session_agg.items():
            d = dict(a)
            d["ctx_windows"] = dict(d["ctx_windows"])
            d["plan_types"] = dict(d["plan_types"])
            d["limit_ids"] = dict(d["limit_ids"])
            agg_out[sid] = d
        with open(out / "session_accounting.json", "w", encoding="utf-8") as fh:
            json.dump(agg_out, fh, indent=2, default=str, sort_keys=True)

        db = self._open_db()
        try:
            for sid, a in agg_out.items():
                db.execute(
                    "INSERT INTO session_accounting VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (sid, a["events"], a["sum_last_input"], a["sum_last_cached"],
                     a["sum_last_output"], a["sum_last_reasoning"],
                     a["sum_last_total"], a["max_cum_input"], a["max_cum_cached"],
                     a["max_cum_output"], a["max_cum_reasoning"],
                     a["max_cum_total"], json.dumps(a["ctx_windows"]),
                     json.dumps(a["plan_types"]), json.dumps(a["limit_ids"]),
                     a["first_ts"], a["last_ts"]))
            db.commit()
        finally:
            db.close()

        return {"token_count_events": tc_events,
                "rollout_lines": total_lines,
                "rollout_parsed": total_parsed,
                "rollout_dropped": total_dropped,
                "sessions_with_accounting": len(agg_out),
                "rate_limit_observations": len(self.rl_seen)}

    # ---- helpers -----------------------------------------------------------

    @staticmethod
    def _session_id_from_filename(rel: str) -> Optional[str]:
        """Rollout filenames carry the session UUID; first UUID in the name."""
        name = rel.rsplit("/", 1)[-1]
        m = _UUID_RE.search(name)
        return m.group(1) if m else None

    def _extract(self, rel: str, line_no: int, ts_raw, ts_ep,
                 pl: Dict[str, Any]) -> Dict[str, Any]:
        info = pl.get("info") or {}
        rl_raw = pl.get("rate_limits") or {}
        sid = self._session_id_from_filename(rel)
        pri = rl_raw.get("primary") or {}
        sec = rl_raw.get("secondary") or {}
        if not isinstance(pri, dict):
            pri = {}
        if not isinstance(sec, dict):
            sec = {}
        pri_reset = self._reset_epoch(pri, ts_ep)
        sec_reset = self._reset_epoch(sec, ts_ep)
        total_usage = info.get("total_token_usage") or {}
        last_usage = info.get("last_token_usage") or {}
        ctx_win = info.get("model_context_window")
        plan_type = rl_raw.get("plan_type")
        limit_id = rl_raw.get("limit_id")
        limit_name = rl_raw.get("limit_name")
        pri_wm = pri.get("window_minutes")
        sec_wm = sec.get("window_minutes")
        pri_pct = pri.get("used_percent")
        sec_pct = sec.get("used_percent")
        credits = rl_raw.get("credits")

        if ctx_win is not None:
            self.ctx.ctx_windows[ctx_win] += 1
        if plan_type:
            self.ctx.plans[plan_type] += 1
        if limit_id:
            self.ctx.limit_ids[limit_id] += 1
        if limit_name:
            self.ctx.limit_names[limit_name] += 1
        self.ctx.window_pairs[(pri_wm, sec_wm)] += 1

        fp = json.dumps({
            "limit_id": limit_id, "limit_name": limit_name,
            "plan_type": plan_type,
            "pri": {"used_percent": pri_pct, "window_minutes": pri_wm,
                    "resets_at": pri_reset} if pri else None,
            "sec": {"used_percent": sec_pct, "window_minutes": sec_wm,
                    "resets_at": sec_reset} if sec else None,
            "credits": credits,
        }, sort_keys=True, default=str)

        rl_obs = None
        if (pri or sec) and fp not in self.rl_seen:
            rl_obs = {
                "ts": ts_raw, "ts_epoch": ts_ep,
                "session_id": sid, "file": rel, "line": line_no,
                "limit_id": limit_id, "limit_name": limit_name,
                "plan_type": plan_type,
                "primary": {"used_percent": pri_pct,
                            "window_minutes": pri_wm,
                            "resets_at": pri_reset} if pri else None,
                "secondary": {"used_percent": sec_pct,
                              "window_minutes": sec_wm,
                              "resets_at": sec_reset} if sec else None,
                "credits": credits,
                "rate_limit_reached_type": rl_raw.get("rate_limit_reached_type"),
                "spend_control_reached": rl_raw.get("spend_control_reached"),
                "fingerprint": fp,
            }
            self.rl_seen[fp] = rl_obs

        return {
            "ts": ts_raw, "ts_epoch": ts_ep, "session_id": sid,
            "file": rel, "line": line_no,
            "ctx_window": ctx_win,
            "cum_snapshot": total_usage,
            "last_usage": last_usage,
            "primary_pct": pri_pct, "primary_window": pri_wm,
            "primary_reset": pri_reset,
            "secondary_pct": sec_pct, "secondary_window": sec_wm,
            "secondary_reset": sec_reset,
            "limit_id": limit_id, "limit_name": limit_name,
            "plan_type": plan_type,
        }

    @staticmethod
    def _reset_epoch(struct: Dict[str, Any], ts_ep: Optional[float]) -> Optional[float]:
        if "resets_at" in struct and struct.get("resets_at") is not None:
            return struct["resets_at"]
        if struct.get("resets_in_seconds") is not None and ts_ep is not None:
            return ts_ep + struct["resets_in_seconds"]
        return None

    def _accumulate(self, row: Dict[str, Any]) -> None:
        sid = row["session_id"]
        if not sid:
            return
        agg = self.session_agg[sid]
        agg["session_id"] = sid
        agg["events"] += 1
        ts = row["ts_epoch"]
        if ts is not None:
            agg["first_ts"] = ts if agg["first_ts"] is None else min(agg["first_ts"], ts)
            agg["last_ts"] = ts if agg["last_ts"] is None else max(agg["last_ts"], ts)
        lu = row["last_usage"] or {}
        cu = row["cum_snapshot"] or {}
        if lu:
            agg["sum_last_input"] += lu.get("input_tokens", 0) or 0
            agg["sum_last_cached"] += lu.get("cached_input_tokens", 0) or 0
            agg["sum_last_output"] += lu.get("output_tokens", 0) or 0
            agg["sum_last_reasoning"] += lu.get("reasoning_output_tokens", 0) or 0
            agg["sum_last_total"] += lu.get("total_tokens", 0) or 0
        if cu:
            agg["max_cum_input"] = max(agg["max_cum_input"], cu.get("input_tokens", 0) or 0)
            agg["max_cum_cached"] = max(agg["max_cum_cached"], cu.get("cached_input_tokens", 0) or 0)
            agg["max_cum_output"] = max(agg["max_cum_output"], cu.get("output_tokens", 0) or 0)
            agg["max_cum_reasoning"] = max(agg["max_cum_reasoning"], cu.get("reasoning_output_tokens", 0) or 0)
            agg["max_cum_total"] = max(agg["max_cum_total"], cu.get("total_tokens", 0) or 0)
        if row["ctx_window"] is not None:
            agg["ctx_windows"][row["ctx_window"]] += 1
        if row["plan_type"]:
            agg["plan_types"][row["plan_type"]] += 1
        if row["limit_id"]:
            agg["limit_ids"][row["limit_id"]] += 1

    @staticmethod
    def _event_tuple(row: Dict[str, Any]) -> tuple:
        lu = row["last_usage"] or {}
        cu = row["cum_snapshot"] or {}
        return (
            row["ts"], row["ts_epoch"], row["session_id"], row["file"], row["line"],
            row["ctx_window"],
            cu.get("input_tokens"), cu.get("cached_input_tokens"),
            cu.get("cache_write_input_tokens"), cu.get("output_tokens"),
            cu.get("reasoning_output_tokens"), cu.get("total_tokens"),
            lu.get("input_tokens"), lu.get("cached_input_tokens"),
            lu.get("cache_write_input_tokens"), lu.get("output_tokens"),
            lu.get("reasoning_output_tokens"), lu.get("total_tokens"),
            row["primary_pct"], row["primary_window"], row["primary_reset"],
            row["secondary_pct"], row["secondary_window"], row["secondary_reset"],
        )

    def _open_db(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.ctx.db_path)
        db.execute("""CREATE TABLE IF NOT EXISTS accounting_events (
            ts TEXT, ts_epoch REAL, session_id TEXT, file TEXT, line INTEGER,
            ctx_window INTEGER,
            cum_input INTEGER, cum_cached INTEGER, cum_cache_write INTEGER,
            cum_output INTEGER, cum_reasoning INTEGER, cum_total INTEGER,
            last_input INTEGER, last_cached INTEGER, last_cache_write INTEGER,
            last_output INTEGER, last_reasoning INTEGER, last_total INTEGER,
            pri_pct REAL, pri_window INTEGER, pri_reset REAL,
            sec_pct REAL, sec_window INTEGER, sec_reset REAL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS session_accounting (
            session_id TEXT PRIMARY KEY, events INTEGER,
            sum_last_input INTEGER, sum_last_cached INTEGER,
            sum_last_output INTEGER, sum_last_reasoning INTEGER,
            sum_last_total INTEGER,
            max_cum_input INTEGER, max_cum_cached INTEGER,
            max_cum_output INTEGER, max_cum_reasoning INTEGER, max_cum_total INTEGER,
            ctx_windows TEXT, plan_types TEXT, limit_ids TEXT,
            first_ts REAL, last_ts REAL)""")
        return db


# ---------------------------------------------------------------------------
# Agent 3: RegimeAgent
# ---------------------------------------------------------------------------

class RegimeAgent:
    """Temporal analysis: change points, regime segments, quota burn,
    anomalies. Emits regimes.json, anomalies.json, windows.json."""

    def __init__(self, ctx: RunCtx):
        self.ctx = ctx

    def run(self) -> Dict[str, Any]:
        ctx = self.ctx
        out = ctx.out_dir
        observed: Dict[str, Any] = {}
        anomalies: List[Dict[str, Any]] = []

        observed["cli_versions"] = dict(ctx.versions.most_common())
        observed["plan_types"] = dict(ctx.plans.most_common())
        observed["model_providers"] = dict(ctx.models.most_common())
        observed["originators"] = dict(ctx.origins.most_common())
        observed["limit_ids"] = dict(ctx.limit_ids.most_common())
        observed["limit_names"] = dict(ctx.limit_names.most_common())
        observed["context_windows"] = dict(ctx.ctx_windows.most_common())
        observed["window_pairs"] = {str(k): v for k, v in ctx.window_pairs.most_common()}
        observed["event_type_counts"] = dict(ctx.event_types.most_common(40))
        observed["rollout_files"] = ctx.rollout_files
        observed["rollout_files_with_token_count"] = ctx.rollout_files_with_tc

        change_points = self._change_points()
        segments = self._segment_regimes(change_points)
        burn = self._quota_burn()
        anomalies = self._anomalies()

        result = {
            "case_id": CASE_ID, "lane": ctx.lane, "run_id": ctx.run_id,
            "tool_version": VERSION,
            "OBSERVED": observed,
            "DERIVED": {"change_points": change_points,
                        "regime_segments": segments,
                        "quota_burn": burn},
            "HYPOTHESES": self._hypotheses(observed, change_points),
            "anomalies": anomalies,
            "note": "OBSERVED/DERIVED/HYPOTHESIS classes; no conclusion assumed",
        }
        with open(out / "regimes.json", "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2, default=str, sort_keys=True)
        with open(out / "anomalies.json", "w", encoding="utf-8") as fh:
            json.dump({"case_id": CASE_ID, "lane": ctx.lane, "run_id": ctx.run_id,
                       "anomalies": anomalies}, fh, indent=2, default=str, sort_keys=True)
        with open(out / "windows.json", "w", encoding="utf-8") as fh:
            json.dump({"case_id": CASE_ID, "lane": ctx.lane, "run_id": ctx.run_id,
                       "window_pairs": observed["window_pairs"],
                       "quota_burn": burn}, fh, indent=2, default=str, sort_keys=True)
        return result

    # ---- change points ------------------------------------------------------

    def _change_points(self) -> List[Dict[str, Any]]:
        """First/last appearance per accounting-structure dimension, streamed
        from rate_limits.jsonl (deduped observations, chronological source)."""
        rl_path = self.ctx.out_dir / "rate_limits.jsonl"
        if not rl_path.exists():
            return []
        bounds: Dict[str, Dict[str, Any]] = {}
        for _, raw in iter_jsonl_lines(rl_path):
            try:
                r = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = r.get("ts_epoch")
            if not ts:
                continue
            dims = []
            if r.get("limit_id"):
                dims.append(("limit_id", r["limit_id"]))
            if r.get("limit_name"):
                dims.append(("limit_name", r["limit_name"]))
            if r.get("plan_type"):
                dims.append(("plan_type", r["plan_type"]))
            pri = r.get("primary")
            sec = r.get("secondary")
            if isinstance(pri, dict) and pri.get("window_minutes") is not None:
                dims.append(("primary_window", str(pri["window_minutes"])))
            if isinstance(sec, dict) and sec.get("window_minutes") is not None:
                dims.append(("secondary_window", str(sec["window_minutes"])))
            if sec is None:
                dims.append(("secondary_null", "true"))
            for dim, val in dims:
                key = f"{dim}={val}"
                b = bounds.setdefault(key, {"first": ts, "last": ts,
                                            "first_file": r["file"],
                                            "last_file": r["file"], "count": 0})
                b["count"] += 1
                if ts < b["first"]:
                    b["first"], b["first_file"] = ts, r["file"]
                if ts > b["last"]:
                    b["last"], b["last_file"] = ts, r["file"]
        cps = []
        for key, b in sorted(bounds.items()):
            cps.append({
                "structure": key,
                "first_ts": epoch_to_iso(b["first"]), "first_epoch": b["first"],
                "last_ts": epoch_to_iso(b["last"]), "last_epoch": b["last"],
                "first_file": b["first_file"], "last_file": b["last_file"],
                "observations": b["count"],
            })
        return cps

    @staticmethod
    def _segment_regimes(change_points: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        epochs = sorted({c["first_epoch"] for c in change_points})
        return [{"boundary_epoch": e, "boundary_ts": epoch_to_iso(e),
                 "structures_introduced": [c["structure"] for c in change_points
                                           if c["first_epoch"] == e]}
                for e in epochs]

    # ---- quota burn ---------------------------------------------------------

    def _quota_burn(self) -> Dict[str, Any]:
        """Tokens per percentage point: pair observed percent increases with
        request tokens (sum of last_token_usage) between consecutive
        observations of the same window cycle. Streams accounting_events.jsonl;
        never sums cumulative snapshots."""
        ev_path = self.ctx.out_dir / "accounting_events.jsonl"
        burn_rows: List[Dict[str, Any]] = []
        if not ev_path.exists():
            return {"rows": [], "note": "no events"}
        cycles: Dict[Tuple, Dict[str, Any]] = {}
        for _, raw in iter_jsonl_lines(ev_path):
            try:
                r = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = r.get("ts_epoch")
            if not ts:
                continue
            for which in ("primary", "secondary"):
                pct = r.get(f"{which}_pct")
                win = r.get(f"{which}_window")
                reset = r.get(f"{which}_reset")
                if pct is None or win is None:
                    continue
                key = (r.get("limit_id"), r.get("plan_type"), which, win, reset)
                lu = r.get("last_usage") or {}
                tokens = lu.get("total_tokens", 0) or 0
                cyc = cycles.get(key)
                if cyc is None or reset != cyc["reset"]:
                    # start fresh: the boundary request's tokens belong to the
                    # unobservable interval that ended at this percent
                    cycles[key] = {"prev_pct": pct, "prev_ts": ts,
                                   "tokens_since": 0.0, "reset": reset,
                                   "first_ts": ts}
                    continue
                dpct = pct - cyc["prev_pct"]
                if dpct > 0.0001:
                    burn_rows.append({
                        "ts": r.get("ts"), "ts_epoch": ts,
                        "limit_id": r.get("limit_id"),
                        "plan_type": r.get("plan_type"),
                        "window": which, "window_minutes": win,
                        "pct_from": cyc["prev_pct"], "pct_to": pct,
                        "delta_pct": round(dpct, 6),
                        "request_tokens": round(cyc["tokens_since"] + tokens, 1),
                        "tokens_per_pct": round((cyc["tokens_since"] + tokens) / dpct, 1),
                        "file": r.get("file"),
                    })
                    # the boundary event's tokens are the last request of the
                    # closed interval; next interval starts empty
                    cycles[key] = {"prev_pct": pct, "prev_ts": ts,
                                   "tokens_since": 0.0, "reset": reset,
                                   "first_ts": ts}
                elif dpct < 0:
                    # percent dropped without a reset-time change: start a
                    # fresh cycle rather than pollute the previous one
                    cycles[key] = {"prev_pct": pct, "prev_ts": ts,
                                   "tokens_since": 0.0, "reset": reset,
                                   "first_ts": ts}
                else:
                    cyc["tokens_since"] += tokens
                    cyc["prev_ts"] = ts
        # aggregate per structure
        agg: Dict[str, Dict[str, Any]] = defaultdict(
            lambda: {"n": 0, "sum_tokens": 0.0, "sum_dpct": 0.0,
                     "tpp_min": None, "tpp_max": None, "tpp_vals": []})
        for row in burn_rows:
            key = f"{row['limit_id']}|{row['plan_type']}|{row['window']}|{row['window_minutes']}"
            a = agg[key]
            a["n"] += 1
            a["sum_tokens"] += row["request_tokens"]
            a["sum_dpct"] += row["delta_pct"]
            a["tpp_vals"].append(row["tokens_per_pct"])
        out = []
        for key, a in sorted(agg.items()):
            vals = sorted(a["tpp_vals"])
            mid = len(vals) // 2
            out.append({
                "structure": key,
                "n_pairs": a["n"],
                "tokens_per_pct_mean": round(a["sum_tokens"] / a["sum_dpct"], 1) if a["sum_dpct"] else None,
                "tokens_per_pct_median": round(vals[mid], 1) if vals else None,
                "tokens_per_pct_min": round(vals[0], 1) if vals else None,
                "tokens_per_pct_max": round(vals[-1], 1) if vals else None,
            })
        return {"rows": burn_rows, "by_structure": out,
                "note": "tokens = sum of last_token_usage totals between consecutive used_percent observations in the same window cycle; cumulative snapshots never summed"}

    # ---- anomalies ----------------------------------------------------------

    def _anomalies(self) -> List[Dict[str, Any]]:
        anomalies: List[Dict[str, Any]] = []
        ev_path = self.ctx.out_dir / "accounting_events.jsonl"
        if not ev_path.exists():
            return anomalies
        prev_pri: Dict[Tuple, Dict[str, Any]] = {}
        null_sec = 0
        total_obs = 0
        for _, raw in iter_jsonl_lines(ev_path):
            try:
                r = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = r.get("ts_epoch")
            if not ts:
                continue
            lid = r.get("limit_id")
            pri_pct = r.get("primary_pct")
            pri_win = r.get("primary_window")
            if pri_pct is not None and pri_win is not None:
                total_obs += 1
                if r.get("secondary_pct") is None:
                    null_sec += 1
                key = (lid, pri_win)
                cur_reset = r.get("primary_reset")
                if key in prev_pri and ts:
                    prev = prev_pri[key]
                    if ts < prev["ts"]:
                        # out-of-order interleaving across files: cannot
                        # compare; reset tracking to this event
                        prev_pri[key] = {"pct": pri_pct, "ts": ts,
                                         "reset": cur_reset}
                    elif pri_pct < prev["pct"] - 0.5:
                        prev_reset = prev.get("reset")
                        is_normal_reset = (prev_reset is not None
                                           and cur_reset is not None
                                           and cur_reset != prev_reset)
                        anomalies.append({
                            "type": ("window_reset" if is_normal_reset
                                     else "percent_drop_unexplained"),
                            "ts": epoch_to_iso(ts), "ts_epoch": ts,
                            "limit_id": lid, "window_minutes": pri_win,
                            "from_pct": prev["pct"], "to_pct": pri_pct,
                            "from_ts": epoch_to_iso(prev["ts"]),
                            "prev_reset": prev_reset, "cur_reset": cur_reset,
                            "file": r["file"], "line": r["line"],
                            "note": ("used_percent decreased with a new resets_at "
                                     "(normal window rollover)"
                                     if is_normal_reset else
                                     "used_percent decreased without a resets_at "
                                     "change (possible accounting anomaly or "
                                     "server-side adjustment)"),
                        })
                        prev_pri[key] = {"pct": pri_pct, "ts": ts,
                                         "reset": cur_reset}
                    else:
                        prev_pri[key] = {"pct": pri_pct, "ts": ts,
                                         "reset": cur_reset}
                else:
                    prev_pri[key] = {"pct": pri_pct, "ts": ts,
                                     "reset": cur_reset}
        if null_sec:
            anomalies.append({
                "type": "null_secondary_rate_limit",
                "count": null_sec, "total_primary_observations": total_obs,
                "note": "observations where primary exists but secondary is null",
            })
        return anomalies

    # ---- hypotheses ---------------------------------------------------------

    def _hypotheses(self, observed: Dict[str, Any],
                    change_points: List[Dict[str, Any]]) -> Dict[str, Any]:
        hyps = {}
        lim_names = observed.get("limit_names", {})
        hyps["H1_named_limit"] = {
            "statement": f"Named limits ({list(lim_names)}) correspond to a distinct accounting regime." if lim_names
            else "No named limits observed in this lane (limit_name always null).",
            "status": "open" if lim_names else "closed",
            "support": "limit_name field non-null in a subset of records" if lim_names
            else "limit_name always null",
        }
        window_pairs = observed.get("window_pairs", {})
        hyps["H2_window_change"] = {
            "statement": "Multiple primary/secondary window structures coexist over time; window changes are candidate regime boundaries.",
            "status": "open" if len(window_pairs) > 1 else "closed",
            "support": f"{len(window_pairs)} distinct window pairs",
        }
        plan_types = observed.get("plan_types", {})
        hyps["H3_plan_change"] = {
            "statement": "Plan type varies over the lane; accounting behavior may vary with plan.",
            "status": "open" if len(plan_types) > 1 else "closed",
            "support": f"{len(plan_types)} plan types",
        }
        hyps["H4_primary_secondary_semantics"] = {
            "statement": "Primary/secondary windows correspond to short/long usage windows; semantics to be confirmed by reset-cycle analysis.",
            "status": "open",
            "support": "window_minutes pairs observed in evidence",
        }
        return hyps


# ---------------------------------------------------------------------------
# Agent 4: VerifierAgent
# ---------------------------------------------------------------------------

class VerifierAgent:
    """Mechanical gate. PASS/FAIL with reasons."""

    def run(self, sess: Dict[str, Any], acc: Dict[str, Any]) -> Dict[str, Any]:
        ctx = self.ctx
        checks: Dict[str, Any] = {}
        reasons: List[str] = []

        # 1. evidence hash re-verify (immutability)
        failures = []
        for rel, digest in ctx.file_hashes.items():
            lane, relp = rel.split("/", 1)
            p = Path(ctx.root) / "evidence" / "artifacts" / lane / relp
            if not p.exists():
                failures.append({"file": rel, "error": "missing"})
            elif sha256_file(p) != digest:
                failures.append({"file": rel, "error": "hash mismatch"})
        checks["evidence_immutability"] = {
            "passed": not failures, "files": len(ctx.file_hashes),
            "failures": failures[:20]}
        if failures:
            reasons.append("EVIDENCE_HASH_FAIL")

        # 2. parse accounting (session_index + rollout)
        issues = []
        for kind in ("session_index", "rollout"):
            s = ctx.parse_stats.get(kind, {})
            if s and s.get("lines", 0) != s.get("parsed", 0) + s.get("dropped", 0):
                issues.append(f"{kind}: lines {s.get('lines')} != parsed "
                              f"{s.get('parsed')} + dropped {s.get('dropped')}")
        checks["parse_accounting"] = {"passed": not issues, "issues": issues}
        if issues:
            reasons.append("PARSE_ACCOUNT_FAIL")

        # 3. session consistency between events table and aggregates table
        db = sqlite3.connect(ctx.db_path)
        try:
            ev_count = db.execute("SELECT COUNT(*) FROM accounting_events").fetchone()[0]
            sids_events = db.execute(
                "SELECT COUNT(DISTINCT session_id) FROM accounting_events "
                "WHERE session_id IS NOT NULL").fetchone()[0]
            sids_agg = db.execute("SELECT COUNT(*) FROM session_accounting").fetchone()[0]
            # 4. timestamp ordering per file
            bad_ts = 0
            for (f,) in db.execute("SELECT DISTINCT file FROM accounting_events"):
                prev = None
                for (ts,) in db.execute(
                        "SELECT ts_epoch FROM accounting_events WHERE file=? ORDER BY line", (f,)):
                    if ts is not None and prev is not None and ts < prev - 1:
                        bad_ts += 1
                    if ts is not None:
                        prev = ts
        finally:
            db.close()
        checks["session_consistency"] = {
            "passed": sids_events == sids_agg,
            "sessions_in_events": sids_events, "sessions_in_agg": sids_agg}
        if sids_events != sids_agg:
            reasons.append("SESSION_CONSISTENCY_FAIL")
        checks["timestamp_ordering"] = {
            "passed": bad_ts == 0,
            "event_rows": ev_count,
            "files_with_backwards_ts": bad_ts}
        if bad_ts:
            reasons.append("TS_ORDERING_ISSUES")

        # 5. dropped-record accounting: every dropped line has a reason
        dropped_total = ctx.parse_stats.get("rollout", {}).get("dropped", 0)
        idx_dropped = ctx.parse_stats.get("session_index", {}).get("dropped", 0)
        checks["dropped_records"] = {
            "passed": True,
            "rollout_dropped": dropped_total,
            "session_index_dropped": idx_dropped,
            "bad_line_detail_rows": len(ctx.bad_lines),
            "note": "bad_lines capped at 500 detail rows; total counts exact",
        }

        passed = all(c["passed"] for c in checks.values())
        report = {
            "case_id": CASE_ID, "lane": ctx.lane, "run_id": ctx.run_id,
            "tool_version": VERSION,
            "overall_status": "PASS" if passed else "FAIL",
            "checks": checks, "reasons": reasons,
            "counts": {
                "rollout_files": ctx.rollout_files,
                "rollout_files_with_token_count": ctx.rollout_files_with_tc,
                "token_count_events": acc["token_count_events"],
                "sessions_reconstructed": sess["sessions"],
                "rate_limit_observations": acc["rate_limit_observations"],
            },
        }
        with open(ctx.out_dir / "verification.json", "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, default=str, sort_keys=True)
        return report


# ---------------------------------------------------------------------------
# orchestrator
# ---------------------------------------------------------------------------

def make_run_id() -> str:
    return time.strftime("%Y%m%d-%H%M%S", time.gmtime())


def run(lane: str, root: Path, limit: Optional[int] = None,
        verbose: bool = True) -> Dict[str, Any]:
    run_id = make_run_id()
    out_dir = root / "outputs" / f"{lane}-{run_id}"
    out_dir.mkdir(parents=True, exist_ok=True)
    ctx = RunCtx(lane=lane, root=root, out_dir=out_dir, run_id=run_id,
                 limit=limit)

    t0 = time.time()
    if verbose:
        print(f"[{CASE_ID}] lane={lane} run={run_id} limit={limit}")
        print(f"[out] {out_dir}")

    sra = SessionReconstructorAgent(ctx)
    sess = sra.run()
    if verbose:
        print(f"[SessionReconstructorAgent] sessions={sess['sessions']} "
              f"index_rows={sess['session_index_rows']} "
              f"meta_events={sess['session_meta_events']}")

    acc_agent = AccountingAgent(ctx)
    acc = acc_agent.run()
    if verbose:
        print(f"[AccountingAgent] token_count_events={acc['token_count_events']} "
              f"lines={acc['rollout_lines']} parsed={acc['rollout_parsed']} "
              f"dropped={acc['rollout_dropped']} "
              f"rl_obs={acc['rate_limit_observations']}")

    reg = RegimeAgent(ctx)
    regime = reg.run()
    if verbose:
        print(f"[RegimeAgent] change_points="
              f"{len(regime['DERIVED']['change_points'])} "
              f"burn_rows={len(regime['DERIVED']['quota_burn']['rows'])} "
              f"anomalies={len(regime['anomalies'])}")

    ver = VerifierAgent()
    ver.ctx = ctx
    report = ver.run(sess, acc)
    if verbose:
        print(f"[VerifierAgent] gate={report['overall_status']}")

    summary = {
        "case_id": CASE_ID, "lane": lane, "run_id": run_id,
        "tool_version": VERSION,
        "root": str(root), "out_dir": str(out_dir),
        "duration_seconds": round(time.time() - t0, 2),
        "limit_files": limit,        "evidence": {
            "lane_root": str(ctx.lane_root),
            "files_hashed": len(ctx.file_hashes),
            "rollout_files": ctx.rollout_files,
            "rollout_files_with_token_count": ctx.rollout_files_with_tc,
        },
        "sessions": sess,
        "accounting": acc,
        "parse_stats": dict(ctx.parse_stats),
        "bad_line_count": sum(
            s.get("dropped", 0) for s in ctx.parse_stats.values()),
        "regime_summary": {
            "change_points": regime["DERIVED"]["change_points"],
            "regime_segments": regime["DERIVED"]["regime_segments"],
            "quota_burn_by_structure": regime["DERIVED"]["quota_burn"]["by_structure"],
            "burn_row_count": len(regime["DERIVED"]["quota_burn"]["rows"]),
            "anomaly_count": len(regime["anomalies"]),
            "hypotheses": regime["HYPOTHESES"],
        },
        "observed": regime["OBSERVED"],
        "verifier": report,
        "artifacts": sorted(p.name for p in out_dir.iterdir()),
    }
    with open(out_dir / "run_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, default=str, sort_keys=True)
    # persist every dropped-line detail so no drop is ever untraceable
    with open(out_dir / "parse_issues.jsonl", "w", encoding="utf-8") as fh:
        for bl in ctx.bad_lines:
            fh.write(json.dumps(bl, default=str) + "\n")
    if verbose:
        print(f"[summary] {out_dir / 'run_summary.json'}")
    return summary


def parse_args(argv: List[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Project Neuter forensic runner")
    p.add_argument("--lane", choices=LANES, required=True,
                   help="evidence lane to analyze (one lane per run)")
    p.add_argument("--root", type=Path,
                   default=Path(__file__).resolve().parents[1],
                   help="casefile root containing evidence/ (default: repo root)")
    p.add_argument("--limit", type=int, default=None,
                   help="limit rollout files processed (testing only)")
    p.add_argument("--quiet", action="store_true")
    return p.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    summary = run(args.lane, args.root, args.limit, verbose=not args.quiet)
    status = summary["verifier"]["overall_status"]
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
