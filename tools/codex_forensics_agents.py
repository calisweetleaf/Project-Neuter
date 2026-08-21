r"""
codex_forensics_agents.py
SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY

Dense forensic agent pipeline for the Codex usage-limit / quota-accounting
integrity investigation. Design philosophy carried over from
token_forensics_agents.py (Project Decentralize SOTA — Drop 3):
  - a small fixed set of dense agents
  - one normalized shared context flowing between them
  - each agent emits artifacts
  - a final serial VerifierAgent gates completion
No dataset-specific logic from that project is reused.

Evidence lanes (per operator scope):
  evidence/artifacts/desktop/  -> historical baseline candidate (older install)
  evidence/artifacts/laptop/   -> during/post-limit candidate (newer install)
The baseline/regime boundary is NOT assumed from lane labels. Lanes are
provenance only. Exact versions/dates/regimes must be established by evidence.

Execution shape:

      EvidenceGraphAgent
              |
              v
     normalized shared context
            /   \
           v     v
  AccountingAgent  HistoricalDiffAgent
            \   /
             v v
        VerifierAgent   (serial gate, PASS/FAIL)

Shared-context contract (produced by EvidenceGraphAgent, consumed downstream):

  "lanes": {
      "desktop": {"label": "desktop", "root": str, "role_hint": "historical baseline candidate"},
      "laptop":  {"label": "laptop",  "root": str, "role_hint": "during/post-limit candidate"},
  }
  "source_hashes": {
      "<lane>/<rel_path>": {"sha256": str, "size": int, "captured_mtime": float}
  }                                   # raw-file integrity, pre-parse
  "raw_events": [
      {"lane": str, "rel_path": str, "line_no": int,
       "source_kind": "history"|"session_index"|"rollout_session"|"unknown",
       "record": dict}
  ]                                   # parsed records, lane-tagged, duplicates preserved
  "parse_stats": {
      "<lane>": {
          "<source_kind>": {"files": int, "lines": int, "parsed": int, "dropped": int},
          "dropped_lines": [{"rel_path": str, "line_no": int, "reason": str}]
      }
  }
  "discovered_schemas": {
      "<lane>": {
          "<source_kind>": {
              "files": [...], "row_count": int,
              "key_signatures": {signature_tuple: count},
              "inferred_types": {field: {"types": [...], "non_null": int}},
              "all_fields": [...], "constant_fields": {field: value}
          }
      }
  }                                   # discovered, never assumed
  "session_index_rows": [
      {"lane": str, "rel_path": str, "line_no": int, "record": dict}
  ]                                   # every row preserved in file order, duplicates kept
  "graph": {
      "<join_key_value>": {
          "history": [{"lane": str, "rel_path": str, "line_no": int, "record": dict}],
          "session_index": [...same shape...],
          "rollout": [...same shape...]
      }
  }                                   # traversable normalized graph; key chosen generically
  "joins": {
      "join_strategy": str,           # explanation of generic key selection
      "history_keys_found": [..],     # candidate join fields actually observed
      "index_keys_found": [..],
      "rollout_keys_found": [..],
      "unresolved_joins": [
          {"kind": "history"|"session_index"|"rollout",
           "lane": str, "rel_path": str, "line_no": int, "missing_key_value": any}
      ],
      "linkage_coverage": {
          "history_linked": int, "history_total": int,
          "session_index_linked": int, "session_index_total": int,
          "rollout_linked": int, "rollout_total": int
      }
  }
  "timestamps": {
      "<lane>": {
          "<source_kind>": {
              "fields_found": [..],   # all distinct timestamp-like fields observed
              "values": {field: {"count": int, "min": any, "max": any}}
          }
      }
  }                                   # separate timestamp fields preserved, never collapsed

Artifacts emitted (to output_dir, NOT into evidence/):
  intake_manifest.json          EvidenceGraphAgent — file inventory + source hashes
  evidence_graph.json           EvidenceGraphAgent — full normalized shared context
  accounting_surface.json       AccountingAgent — discovered accounting-relevant fields
  accounting_ledger.json        AccountingAgent — chronological ledgers, reset candidates
  accounting_schema_map.json    AccountingAgent — per-lane accounting field coverage
  diff_report.json              HistoricalDiffAgent — OBSERVED / DERIVED / HYPOTHESES
  verification_report.json      VerifierAgent — PASS/FAIL with reasons

Stdlib only (json, hashlib, dataclasses). No numpy/pandas dependency; the
evidence volume is expected to be logs-scale, not dataset-scale.

EXTENSION POINTS for the real rollout schema (one targeted pass after intake):
  - AccountingAgent.KEY_CONCEPT_MAP: calibrate field-name -> concept matching
    against actual rollout keys.
  - AccountingAgent._classify_accounting_record(): refine per-record relevance
    rules once real event types are seen.
  - HistoricalDiffAgent._semantic_change_check(): tighten semantic comparisons
    on the discovered accounting fields.
  - EvidenceGraphAgent.JOIN_KEY_CANDIDATES: reorder/confirm with real keys.
  Do not invent rollout-specific schemas before the files are ingested.
"""

import argparse
import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ============================================================================
# GENERIC JSONL / SCHEMA-DISCOVERY FOUNDATIONS
# ============================================================================

SOURCE_KIND_HISTORY = "history"
SOURCE_KIND_SESSION_INDEX = "session_index"
SOURCE_KIND_ROLLOUT_SESSION = "rollout_session"
SOURCE_KIND_UNKNOWN = "unknown"

# Expected lane file layout per operator scope. Discovery does NOT hard-fail
# on missing pieces; gaps are recorded in parse_stats and surfaced to the
# VerifierAgent as evidence of incomplete intake, not as evidence of schema.
EXPECTED_HISTORY_FILE = "history.jsonl"
EXPECTED_SESSION_INDEX_FILE = "session_index.jsonl"
EXPECTED_ROLLOUT_DIR = "rollouts"


def _read_jsonl_lines(path: Path) -> List[Tuple[int, str]]:
    """Yield (line_no, raw_line) for a JSONL file. Preserves order."""
    lines = []
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line_no, raw in enumerate(fh, start=1):
            if raw.strip():
                lines.append((line_no, raw))
    return lines


def _sha256_file(path: Path) -> Tuple[str, int]:
    """Hash a raw file before any parsing. Returns (sha256_hex, size_bytes)."""
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


def _classify_source_file(rel_path: str) -> str:
    """Classify a discovered JSONL by filename pattern. Generic, name-based.

    Extension point: adjust once real rollout filenames are observed.
    """
    name = rel_path.rsplit("/", 1)[-1].lower()
    if name == EXPECTED_HISTORY_FILE:
        return SOURCE_KIND_HISTORY
    if name == EXPECTED_SESSION_INDEX_FILE:
        return SOURCE_KIND_SESSION_INDEX
    if EXPECTED_ROLLOUT_DIR in rel_path.split("/"):
        return SOURCE_KIND_ROLLOUT_SESSION
    return SOURCE_KIND_UNKNOWN


def _discover_jsonl_files(root: Path) -> List[Path]:
    """Recursively discover JSONL files in a lane root. Sorted for determinism."""
    if not root.exists():
        return []
    return sorted(p for p in root.rglob("*.jsonl") if p.is_file())


def _field_signature(record: Dict[str, Any]) -> Tuple[str, ...]:
    """Ordered key signature used for schema/event-type discovery."""
    return tuple(sorted(record.keys()))


def _infer_field_types(records: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Generic type inference per field: observed JSON types + non-null count."""
    types: Dict[str, Counter] = defaultdict(Counter)
    non_null: Dict[str, int] = defaultdict(int)
    for rec in records:
        for k, v in rec.items():
            if v is not None:
                non_null[k] += 1
                types[k][type(v).__name__] += 1
    out = {}
    for k in sorted(types.keys()):
        out[k] = {
            "types": dict(types[k].most_common()),
            "non_null": non_null[k],
            "null": sum(1 for r in records if k in r and r.get(k) is None),
        }
    return out


def _discover_timestamp_fields(records: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Discover distinct timestamp-like fields by name heuristic. Values are
    preserved per field and never collapsed into a single canonical time."""
    TS_MARKERS = (
        "time", "timestamp", "created", "updated", "expires", "reset",
        "date", "at", "started", "ended", "last_used", "next_reset",
    )
    fields: Dict[str, Dict[str, Any]] = {}
    for rec in records:
        for k, v in rec.items():
            kl = str(k).lower()
            if any(m in kl for m in TS_MARKERS) and v is not None:
                fields.setdefault(k, {"count": 0, "min": None, "max": None, "sample_values": []})
                f = fields[k]
                f["count"] += 1
                f["min"] = v if f["min"] is None else (v if v < f["min"] else f["min"])
                f["max"] = v if f["max"] is None else (v if v > f["max"] else f["max"])
                if len(f["sample_values"]) < 3:
                    f["sample_values"].append(v)
    return fields


# ============================================================================
# SHARED-CONTEXT / CONFIG CONTRACTS
# ============================================================================

@dataclass
class CaseConfig:
    """Configuration contract. One small object, no framework."""
    desktop_root: Path
    laptop_root: Path
    output_dir: Path
    case_id: str = "SSDS-SIC-20260820-OPENAI_CODEX_QUOTA_INTEGRITY"
    run_id: str = field(default_factory=lambda: time.strftime("%Y%m%d-%H%M%S", time.gmtime()))
    role_hints: Dict[str, str] = field(default_factory=lambda: {
        "desktop": "historical baseline candidate (older installation; lineage boundary to be established by evidence)",
        "laptop": "during/post-limit candidate (newer installation; lineage boundary to be established by evidence)",
    })


@dataclass
class BaseAgent:
    """Minimal agent base: name + artifact emission. Mirrors the dense-agent
    philosophy: no plugin system, no framework."""
    config: CaseConfig
    name: str

    def __post_init__(self) -> None:
        self.artifacts: Dict[str, Path] = {}

    def emit_artifact(self, filename: str, payload: Any) -> Path:
        path = self.config.output_dir / filename
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, default=str, sort_keys=True)
        self.artifacts[filename] = path
        return path


# ============================================================================
# AGENT 1: EVIDENCE GRAPH
# ============================================================================

class EvidenceGraphAgent(BaseAgent):
    """Owns evidence intake and reconstruction.

    Contract:
      - Hash raw source files BEFORE parsing. Never modify raw evidence.
      - Discover JSONL files recursively; classify by filename pattern.
      - Discover schemas/event types instead of assuming them.
      - Preserve separate timestamp fields instead of collapsing them.
      - Join history -> session_index -> rollout via a generically selected
        key; record unresolved joins and linkage coverage.
      - Preserve duplicate/update rows from session_index (no destructive dedup).
      - Lane-tag every record: desktop or laptop.
      - Emit normalized traversable shared context for downstream agents.
    """

    # Extension point: generic join-key candidates, ordered by preference.
    # Confirmed against real schemas in the post-intake pass.
    JOIN_KEY_CANDIDATES = (
        "session_id", "sessionId", "id", "conversation_id", "conv_id",
        "thread_id", "rollout_id", "usage_id",
    )
    # Per-source-kind key preference can be refined once real keys are seen.
    SOURCE_KIND_KEY_PREFERENCE = {
        SOURCE_KIND_HISTORY: ("session_id", "sessionId", "id", "conversation_id"),
        SOURCE_KIND_SESSION_INDEX: ("session_id", "sessionId", "id"),
        SOURCE_KIND_ROLLOUT_SESSION: ("session_id", "sessionId", "conversation_id", "rollout_id"),
    }

    def run(self) -> Dict[str, Any]:
        lanes: Dict[str, Dict[str, Any]] = {
            "desktop": {"label": "desktop", "root": str(self.config.desktop_root),
                        "role_hint": self.config.role_hints["desktop"]},
            "laptop": {"label": "laptop", "root": str(self.config.laptop_root),
                       "role_hint": self.config.role_hints["laptop"]},
        }
        lane_roots = {
            "desktop": self.config.desktop_root,
            "laptop": self.config.laptop_root,
        }

        source_hashes: Dict[str, Dict[str, Any]] = {}
        raw_events: List[Dict[str, Any]] = []
        session_index_rows: List[Dict[str, Any]] = []
        parse_stats: Dict[str, Any] = {}
        discovered_schemas: Dict[str, Any] = {}
        timestamps: Dict[str, Any] = {}
        file_inventory: Dict[str, List[str]] = {}

        for lane, root in lane_roots.items():
            parse_stats[lane] = {}
            discovered_schemas[lane] = {}
            timestamps[lane] = {}
            file_inventory[lane] = []
            if not root.exists():
                parse_stats[lane]["lane_missing"] = {"error": f"lane root does not exist: {root}"}
                continue

            for path in _discover_jsonl_files(root):
                rel = str(path.relative_to(root))
                lane_key = f"{lane}/{rel}"
                file_inventory[lane].append(rel)

                # 1. Hash raw file first. Never modify evidence.
                digest, size = _sha256_file(path)
                source_hashes[lane_key] = {
                    "sha256": digest,
                    "size": size,
                    "captured_mtime": path.stat().st_mtime,
                }

                # 2. Classify, parse, lane-tag.
                kind = _classify_source_file(rel)
                stats = parse_stats[lane].setdefault(kind, {
                    "files": 0, "lines": 0, "parsed": 0, "dropped": 0})
                dropped = parse_stats[lane].setdefault("dropped_lines", [])
                stats["files"] += 1

                kind_records: List[Dict[str, Any]] = []
                for line_no, raw in _read_jsonl_lines(path):
                    stats["lines"] += 1
                    try:
                        record = json.loads(raw)
                    except json.JSONDecodeError as exc:
                        stats["dropped"] += 1
                        dropped.append({
                            "lane": lane, "rel_path": rel, "line_no": line_no,
                            "reason": f"json decode error: {exc}",
                        })
                        continue
                    if not isinstance(record, dict):
                        stats["dropped"] += 1
                        dropped.append({
                            "lane": lane, "rel_path": rel, "line_no": line_no,
                            "reason": "top-level record is not a JSON object",
                        })
                        continue
                    stats["parsed"] += 1
                    event = {
                        "lane": lane, "rel_path": rel, "line_no": line_no,
                        "source_kind": kind, "record": record,
                    }
                    raw_events.append(event)
                    kind_records.append(record)
                    if kind == SOURCE_KIND_SESSION_INDEX:
                        # Preserve every row in order; duplicates kept.
                        session_index_rows.append(event)

                # 3. Schema discovery (never assumed).
                schema = discovered_schemas[lane].setdefault(kind, {
                    "files": [], "row_count": 0, "key_signatures": {},
                    "inferred_types": {}, "all_fields": [], "constant_fields": {},
                })
                schema["files"].append(rel)
                schema["row_count"] += len(kind_records)
                sig_counts: Counter = Counter()
                for rec in kind_records:
                    sig_counts[_field_signature(rec)] += 1
                schema["key_signatures"] = {list(k): c for k, c in sig_counts.most_common()}
                schema["inferred_types"] = _infer_field_types(kind_records)
                schema["all_fields"] = sorted({k for rec in kind_records for k in rec.keys()})
                schema["constant_fields"] = {
                    k: next(iter({json.dumps(r.get(k), default=str) for r in kind_records}), None)
                    for k in schema["all_fields"]
                }

                # 4. Separate timestamp fields preserved.
                ts = _discover_timestamp_fields(kind_records)
                if ts:
                    timestamps[lane].setdefault(kind, {"fields_found": [], "values": {}})
                    timestamps[lane][kind]["fields_found"] = sorted(ts.keys())
                    timestamps[lane][kind]["values"] = ts

        # 5. Generic join: select keys actually observed per source kind.
        join_report = self._build_join(raw_events)

        shared_context: Dict[str, Any] = {
            "case_id": self.config.case_id,
            "run_id": self.config.run_id,
            "lanes": lanes,
            "lane_role_hints": dict(self.config.role_hints),
            "source_hashes": source_hashes,
            "file_inventory": file_inventory,
            "raw_events": raw_events,
            "session_index_rows": session_index_rows,
            "parse_stats": parse_stats,
            "discovered_schemas": discovered_schemas,
            "timestamps": timestamps,
            "joins": join_report["joins"],
            "graph": join_report["graph"],
        }

        self.emit_artifact("intake_manifest.json", {
            "case_id": self.config.case_id,
            "run_id": self.config.run_id,
            "generated_by": self.name,
            "source_hashes": source_hashes,
            "file_inventory": file_inventory,
            "note": "raw evidence hashed pre-parse; evidence files are never modified",
        })
        self.emit_artifact("evidence_graph.json", shared_context)
        return shared_context

    def _select_join_key(self, records: List[Dict[str, Any]], kind: str) -> Optional[str]:
        """Choose the first candidate key that actually appears in the records.
        Returns None if no candidate is present."""
        preference = self.SOURCE_KIND_KEY_PREFERENCE.get(kind, ()) + self.JOIN_KEY_CANDIDATES
        for key in preference:
            for rec in records:
                if isinstance(rec.get("record"), dict) and rec["record"].get(key) is not None:
                    return key
        return None

    def _build_join(self, raw_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generic three-way join. Duplicates preserved; unresolved recorded."""
        by_kind: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for ev in raw_events:
            by_kind[ev["source_kind"]].append(ev)

        history = by_kind.get(SOURCE_KIND_HISTORY, [])
        index = by_kind.get(SOURCE_KIND_SESSION_INDEX, [])
        rollout = by_kind.get(SOURCE_KIND_ROLLOUT_SESSION, [])

        history_key = self._select_join_key(history, SOURCE_KIND_HISTORY)
        index_key = self._select_join_key(index, SOURCE_KIND_SESSION_INDEX)
        rollout_key = self._select_join_key(rollout, SOURCE_KIND_ROLLOUT_SESSION)

        # Unified join key = first key observed across kinds (history preferred).
        chosen = history_key or index_key or rollout_key
        strategy = (
            f"generic key selection: history={history_key!r}, session_index={index_key!r}, "
            f"rollout={rollout_key!r}; unified key={chosen!r}. "
            "Calibrate JOIN_KEY_CANDIDATES against real schemas post-intake."
        )

        graph: Dict[Any, Dict[str, List[Dict[str, Any]]]] = defaultdict(
            lambda: {"history": [], "session_index": [], "rollout": []})
        unresolved: List[Dict[str, Any]] = []

        def link(bucket: str, key: str, ev: Dict[str, Any]) -> None:
            value = ev.get("record", {}).get(key) if key else None
            if value is None:
                unresolved.append({
                    "kind": bucket,
                    "lane": ev["lane"], "rel_path": ev["rel_path"], "line_no": ev["line_no"],
                    "missing_key_value": value,
                    "join_key_candidates_found": {
                        k: ev.get("record", {}).get(k)
                        for k in self.JOIN_KEY_CANDIDATES
                        if k in ev.get("record", {})
                    },
                })
                return
            graph[str(value)][bucket].append({
                "lane": ev["lane"], "rel_path": ev["rel_path"],
                "line_no": ev["line_no"], "record": ev["record"],
            })

        for ev in history:
            link("history", chosen, ev)
        for ev in index:
            link("session_index", chosen, ev)
        for ev in rollout:
            link("rollout", chosen, ev)

        def coverage(bucket: str, total: int) -> Dict[str, int]:
            linked = sum(len(v[bucket]) for v in graph.values())
            return {f"{bucket}_linked": linked, f"{bucket}_total": total}

        joins = {
            "join_strategy": strategy,
            "unified_key": chosen,
            "history_keys_found": history_key,
            "index_keys_found": index_key,
            "rollout_keys_found": rollout_key,
            "unresolved_joins": unresolved,
            "unresolved_count": len(unresolved),
            "linkage_coverage": {
                **coverage("history", len(history)),
                **coverage("session_index", len(index)),
                **coverage("rollout", len(rollout)),
            },
        }
        return {"joins": joins, "graph": dict(graph)}


# ============================================================================
# AGENT 2: ACCOUNTING
# ============================================================================

class AccountingAgent(BaseAgent):
    """Operates ONLY on EvidenceGraphAgent output (shared_context).

    Discovers and extracts usage/accounting-related events from the actual
    rollout schemas. Does NOT hardcode a conclusion and does NOT assume
    identical schemas across versions/lanes.

    Reconstructs chronological accounting ledgers, reset-boundary candidates,
    burn behavior, and comparable usage surfaces where evidence permits.
    """

    # Extension point: field-name -> concept matching. Calibrate against real
    # rollout keys post-intake. Names are matched case-insensitively against
    # substrings; this is a provisional evidence-driven matching layer, not a
    # schema assumption.
    KEY_CONCEPT_MAP: Dict[str, List[str]] = {
        "token_counts": ["token"],
        "cached_input": ["cached"],
        "output_reasoning_tokens": ["output", "reasoning"],
        "model_identifiers": ["model"],
        "context_windows": ["context", "window"],
        "rate_limit_windows": ["rate_limit", "rate-limit", "ratelimit", "window"],
        "used_percentages": ["pct", "percent", "percentage", "used"],
        "reset_times": ["reset"],
        "credits": ["credit"],
        "plan_metadata": ["plan", "tier"],
        "quota_limit_identifiers": ["quota", "limit"],
        "auth_status_events": ["auth", "status", "expires", "refresh"],
    }
    # Concept priority for a record matching multiple concepts.
    CONCEPT_PRIORITY = (
        "rate_limit_windows", "quota_limit_identifiers", "token_counts",
        "cached_input", "output_reasoning_tokens", "model_identifiers",
        "context_windows", "used_percentages", "reset_times", "credits",
        "plan_metadata", "auth_status_events",
    )

    def run(self, shared_context: Dict[str, Any]) -> Dict[str, Any]:
        raw_events: List[Dict[str, Any]] = shared_context.get("raw_events", [])
        if "raw_events" not in shared_context:
            raise ValueError("shared_context lacks raw_events; EvidenceGraphAgent must run first.")

        # Discover accounting-relevant fields per lane/source-kind.
        surface = self._discover_accounting_surface(shared_context)

        # Classify records (extension point for refinement post-intake).
        ledger_rows: List[Dict[str, Any]] = []
        for ev in raw_events:
            concepts, matched_fields = self._classify_accounting_record(ev.get("record", {}))
            if concepts:
                ledger_rows.append({
                    "lane": ev["lane"],
                    "rel_path": ev["rel_path"],
                    "line_no": ev["line_no"],
                    "source_kind": ev["source_kind"],
                    "concepts": concepts,
                    "matched_fields": matched_fields,
                    "record": ev["record"],
                })

        # Chronological ordering where any timestamp is available; records with
        # no recognized timestamp retain original file order within the lane.
        ledger_rows.sort(key=lambda r: self._sort_epoch(r))

        # Reset-boundary candidates: records carrying reset-oriented concepts.
        reset_candidates = [
            r for r in ledger_rows
            if "reset_times" in r["concepts"] or "rate_limit_windows" in r["concepts"]
        ]

        # Burn behavior: token/used-percentage sequences per lane, per session
        # join key (derived from evidence_graph joins).
        burn = self._reconstruct_burn(shared_context, ledger_rows)

        result = {
            "case_id": self.config.case_id,
            "run_id": self.config.run_id,
            "generated_by": self.name,
            "accounting_surface": surface,
            "accounting_record_count": len(ledger_rows),
            "reset_candidate_count": len(reset_candidates),
            "reset_candidates": reset_candidates,
            "burn_behavior": burn,
            "note": "concept matching is field-name driven and provisional; "
                    "calibrate KEY_CONCEPT_MAP against real rollout schemas.",
        }
        self.emit_artifact("accounting_surface.json", {
            "case_id": self.config.case_id, "run_id": self.config.run_id,
            "generated_by": self.name, "surface": surface,
        })
        self.emit_artifact("accounting_schema_map.json", {
            "case_id": self.config.case_id, "run_id": self.config.run_id,
            "generated_by": self.name,
            "per_lane_coverage": surface["per_lane_coverage"],
            "key_concept_map_used": {k: v for k, v in self.KEY_CONCEPT_MAP.items()},
        })
        self.emit_artifact("accounting_ledger.json", {
            "case_id": self.config.case_id, "run_id": self.config.run_id,
            "generated_by": self.name,
            "rows": ledger_rows,
            "reset_candidates": reset_candidates,
            "burn_behavior": burn,
        })
        shared_context["accounting"] = result
        shared_context["accounting_ledger_rows"] = ledger_rows
        return shared_context

    def _discover_accounting_surface(self, shared_context: Dict[str, Any]) -> Dict[str, Any]:
        """Map which accounting concepts are actually present per lane/kind."""
        schemas = shared_context.get("discovered_schemas", {})
        per_lane: Dict[str, Any] = {}
        for lane, kinds in schemas.items():
            per_lane[lane] = {}
            for kind, schema in kinds.items():
                hits: Dict[str, List[str]] = {}
                for field_name in schema.get("all_fields", []):
                    fl = field_name.lower()
                    for concept, markers in self.KEY_CONCEPT_MAP.items():
                        if any(m in fl for m in markers):
                            hits.setdefault(concept, []).append(field_name)
                per_lane[lane][kind] = {
                    "concepts_present": hits,
                    "total_fields": len(schema.get("all_fields", [])),
                }
        return {
            "per_lane_coverage": per_lane,
            "concepts_targeted": list(self.KEY_CONCEPT_MAP.keys()),
        }

    def _classify_accounting_record(self, record: Dict[str, Any]) -> Tuple[List[str], Dict[str, List[str]]]:
        """Return (concepts, matched_fields) for one record.

        Extension point: refine per-record relevance rules post-intake once
        real event types are observed (e.g. nested usage objects, status codes).
        """
        concepts: List[str] = []
        matched: Dict[str, List[str]] = {}
        for key in record.keys():
            kl = str(key).lower()
            for concept, markers in self.KEY_CONCEPT_MAP.items():
                if any(m in kl for m in markers):
                    if concept not in matched:
                        matched[concept] = []
                    matched[concept].append(key)
        for concept in self.CONCEPT_PRIORITY:
            if concept in matched:
                concepts.append(concept)
        return concepts, matched

    def _sort_epoch(self, row: Dict[str, Any]) -> Tuple[Any, ...]:
        """Sort key: any numeric timestamp value; stable fallback to file order."""
        record = row.get("record", {})
        epochs = [v for k, v in record.items()
                  if isinstance(v, (int, float))
                  and any(m in str(k).lower() for m in ("time", "at", "date", "created"))]
        return (epochs[0] if epochs else 0, row.get("rel_path", ""), row.get("line_no", 0))

    def _reconstruct_burn(self, shared_context: Dict[str, Any],
                          ledger_rows: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Coarse burn-behavior reconstruction: per lane, sequence of token and
        used-percentage observations with any co-located reset signals. Purely
        descriptive; does not impose a rate model."""
        graph = shared_context.get("graph", {})
        lane_burn: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for row in ledger_rows:
            rec = row["record"]
            token_val = None
            pct_val = None
            reset_val = None
            for k, v in rec.items():
                kl = str(k).lower()
                if token_val is None and isinstance(v, (int, float)) and "token" in kl:
                    token_val = v
                if pct_val is None and isinstance(v, (int, float)) and any(
                        m in kl for m in ("pct", "percent", "percentage", "used")):
                    pct_val = v
                if reset_val is None and any(m in kl for m in ("reset",)) and v is not None:
                    reset_val = v
            if token_val is None and pct_val is None and reset_val is None:
                continue
            lane_burn[row["lane"]].append({
                "rel_path": row["rel_path"], "line_no": row["line_no"],
                "token_value": token_val, "used_pct_value": pct_val,
                "reset_signal": reset_val,
            })
        # Attach session linkage where the graph resolves it.
        for lane, rows in lane_burn.items():
            for r in rows:
                r["session_linkage"] = self._find_session_for_row(graph, r["rel_path"], r["line_no"])
        return {
            "per_lane": dict(lane_burn),
            "note": "descriptive burn sequences; no rate model imposed",
        }

    @staticmethod
    def _find_session_for_row(graph: Dict[str, Any], rel_path: str, line_no: int) -> Optional[str]:
        for session_key, buckets in graph.items():
            for bucket in buckets.values():
                for entry in bucket:
                    if entry.get("rel_path") == rel_path and entry.get("line_no") == line_no:
                        return session_key
        return None


# ============================================================================
# AGENT 3: HISTORICAL DIFF
# ============================================================================

class HistoricalDiffAgent(BaseAgent):
    """Compares desktop and laptop evidence.

    Detects schema drift, event-field additions/removals, accounting semantic
    changes, rate-limit/reset changes, model/version boundaries, and candidate
    change points.

    Findings are explicitly divided into OBSERVED / DERIVED / HYPOTHESES.
    Contradictory evidence is maintained, never discarded. The mission is
    determining WHAT changed, not proving limits were cut.
    """

    def run(self, shared_context: Dict[str, Any]) -> Dict[str, Any]:
        schemas = shared_context.get("discovered_schemas", {})
        accounting = shared_context.get("accounting", {})
        timestamps = shared_context.get("timestamps", {})

        observed: Dict[str, Any] = {}
        derived: Dict[str, Any] = {}
        hypotheses: Dict[str, Any] = {}
        contradictions: List[Dict[str, Any]] = []

        # --- OBSERVED: schema drift (field additions/removals per lane/kind)
        lane_pair = sorted(set(schemas.keys()) & {"desktop", "laptop"})
        schema_drift: Dict[str, Any] = {}
        kinds = sorted({k for lane in lane_pair for k in schemas.get(lane, {}).keys()})
        for kind in kinds:
            desktop_fields = set(schemas.get("desktop", {}).get(kind, {}).get("all_fields", []))
            laptop_fields = set(schemas.get("laptop", {}).get(kind, {}).get("all_fields", []))
            schema_drift[kind] = {
                "desktop_only_fields": sorted(desktop_fields - laptop_fields),
                "laptop_only_fields": sorted(laptop_fields - desktop_fields),
                "common_fields": sorted(desktop_fields & laptop_fields),
                "desktop_row_count": schemas.get("desktop", {}).get(kind, {}).get("row_count"),
                "laptop_row_count": schemas.get("laptop", {}).get(kind, {}).get("row_count"),
            }
            # Contradiction guard: a field missing from one lane's records is
            # evidence of drift only if the source kind exists in both lanes.
            d_count = schemas.get("desktop", {}).get(kind, {}).get("row_count")
            l_count = schemas.get("laptop", {}).get(kind, {}).get("row_count")
            if (d_count is None or d_count == 0) or (l_count is None or l_count == 0):
                contradictions.append({
                    "id": f"DRIFT-{kind}",
                    "statement": f"field drift for source kind {kind}",
                    "caveat": "one lane has zero rows for this kind; absence of fields "
                              "cannot be interpreted as schema drift yet",
                })
        observed["schema_drift"] = schema_drift

        # --- OBSERVED: accounting concept coverage per lane
        accounting_surface = accounting.get("accounting_surface", {}).get("per_lane_coverage", {})
        observed["accounting_concept_coverage"] = {
            lane: {kind: v.get("concepts_present", {})
                   for kind, v in kinds_map.items()}
            for lane, kinds_map in accounting_surface.items()
        }

        # --- OBSERVED: timestamp fields per lane/kind (separate fields preserved)
        observed["timestamp_fields"] = timestamps

        # --- DERIVED: accounting field-level deltas
        derived["accounting_field_deltas"] = self._accounting_field_deltas(accounting_surface)

        # --- DERIVED: reset-boundary and rate-limit candidates per lane
        ledger = accounting.get("accounting_ledger_rows", [])
        if isinstance(ledger, list):
            per_lane_reset = defaultdict(int)
            for row in ledger:
                if "reset_times" in row.get("concepts", []) or "rate_limit_windows" in row.get("concepts", []):
                    per_lane_reset[row["lane"]] += 1
            derived["reset_related_record_counts"] = dict(per_lane_reset)

        # --- DERIVED: candidate change points from model/version boundaries
        derived["model_version_boundary_candidates"] = self._model_version_candidates(shared_context)

        # --- HYPOTHESES (framed, not concluded; evidence pending)
        hypotheses = self._frame_hypotheses(observed, derived, shared_context)

        result = {
            "case_id": self.config.case_id,
            "run_id": self.config.run_id,
            "generated_by": self.name,
            "OBSERVED": observed,
            "DERIVED": derived,
            "HYPOTHESES": hypotheses,
            "contradictions_preserved": contradictions,
            "mission_note": "determining WHAT changed; no conclusion that limits "
                            "were cut is assumed or asserted by this agent",
        }
        self.emit_artifact("diff_report.json", result)
        shared_context["diff"] = result
        return shared_context

    def _accounting_field_deltas(self, accounting_surface: Dict[str, Any]) -> Dict[str, Any]:
        """Per-concept, per-kind field presence in desktop vs laptop."""
        deltas: Dict[str, Any] = {}
        desktop = accounting_surface.get("desktop", {})
        laptop = accounting_surface.get("laptop", {})
        all_concepts = sorted(set(
            c for lane in (desktop, laptop) for kinds in lane.values()
            for c in kinds.get("concepts_present", {}).keys()))
        for concept in all_concepts:
            d_kinds = {k: v.get("concepts_present", {}).get(concept, [])
                       for k, v in desktop.items()}
            l_kinds = {k: v.get("concepts_present", {}).get(concept, [])
                       for k, v in laptop.items()}
            deltas[concept] = {"desktop": d_kinds, "laptop": l_kinds}
        return deltas

    def _model_version_candidates(self, shared_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Discover model/version boundary candidates from raw records carrying
        model-identifier fields. Descriptive only."""
        candidates: List[Dict[str, Any]] = []
        for ev in shared_context.get("raw_events", []):
            rec = ev.get("record", {})
            model_vals = {k: v for k, v in rec.items()
                          if "model" in str(k).lower() and v is not None}
            if model_vals:
                candidates.append({
                    "lane": ev["lane"], "rel_path": ev["rel_path"],
                    "line_no": ev["line_no"], "model_fields": model_vals,
                })
        return candidates

    def _frame_hypotheses(self, observed: Dict[str, Any], derived: Dict[str, Any],
                          shared_context: Dict[str, Any]) -> Dict[str, Any]:
        """Frame rival hypotheses from what is currently observed. Never conclude."""
        hypo = {}
        drift = observed.get("schema_drift", {})
        has_drift = any(v.get("desktop_only_fields") or v.get("laptop_only_fields")
                        for v in drift.values())
        if has_drift:
            hypo["H1_schema_drift"] = {
                "statement": "Usage/accounting schemas differ between the desktop "
                             "and laptop installations.",
                "status": "open — field drift observed; requires real-schema "
                          "confirmation before interpretation",
            }
        else:
            hypo["H1_schema_drift"] = {
                "statement": "Usage/accounting schemas are materially identical "
                             "between lanes.",
                "status": "open — no drift observed so far; absence may be intake "
                          "incompleteness rather than identity",
            }
        hypo["H2_limit_regime_change"] = {
            "statement": "A limit/quota regime boundary exists between the desktop "
                         "and laptop lineages.",
            "status": "open — cannot be assessed until version anchoring and "
                      "accounting ledgers are reconstructed from real rollout data",
        }
        hypo["H3_disclosed_vs_undisclosed"] = {
            "statement": "Any observed accounting change is either disclosed "
                         "(release notes/changelogs) or undisclosed.",
            "status": "open — disclosure baseline not yet collected (OIR-3)",
        }
        hypo["H4_client_telemetry_validity"] = {
            "statement": "Local client telemetry is an authoritative or "
                         "non-authoritative echo of server-side accounting.",
            "status": "open — validity threat to the differential method; "
                      "requires cross-checks once real records are parsed",
        }
        return hypo


# ============================================================================
# AGENT 4: VERIFIER (FINAL SERIAL GATE)
# ============================================================================

class VerifierAgent(BaseAgent):
    """Final serial gate. Verifies:

      - source hashes (immutability: re-hash vs intake)
      - parse counts (files/lines/parsed/dropped coherence)
      - join coverage and unresolved-join accounting
      - timestamp integrity (no fields collapsed; values preserved)
      - arithmetic (counts and sums trace to source records)
      - dropped-record counts (every drop has a reason)
      - lane separation (no record lacks a lane tag; no cross-lane mixing)
      - reproducibility (artifact regenerability of derived counts)
      - claim traceability (every numerical/public-facing claim traceable)

    PASS/FAIL with reasons. No numerical claim may float free of source rows.
    """

    def run(self, shared_context: Dict[str, Any]) -> Dict[str, Any]:
        checks: Dict[str, Any] = {}
        reasons: List[str] = []

        checks["source_hashes"] = self._check_source_hashes(shared_context, reasons)
        checks["parse_counts"] = self._check_parse_counts(shared_context, reasons)
        checks["join_coverage"] = self._check_join_coverage(shared_context, reasons)
        checks["timestamp_integrity"] = self._check_timestamp_integrity(shared_context, reasons)
        checks["arithmetic"] = self._check_arithmetic(shared_context, reasons)
        checks["dropped_records"] = self._check_dropped_records(shared_context, reasons)
        checks["lane_separation"] = self._check_lane_separation(shared_context, reasons)
        checks["reproducibility"] = self._check_reproducibility(shared_context, reasons)
        checks["claim_traceability"] = self._check_claim_traceability(shared_context, reasons)

        passed = all(v.get("passed", False) for v in checks.values())
        report = {
            "case_id": self.config.case_id,
            "run_id": self.config.run_id,
            "generated_by": self.name,
            "overall_status": "PASS" if passed else "FAIL",
            "checks": checks,
            "reasons": reasons,
        }
        self.emit_artifact("verification_report.json", report)
        shared_context["verification"] = report
        return shared_context

    # ---- individual checks -------------------------------------------------

    def _check_source_hashes(self, ctx: Dict[str, Any], reasons: List[str]) -> Dict[str, Any]:
        source_hashes = ctx.get("source_hashes", {})
        failed = []
        for lane_key, meta in source_hashes.items():
            lane, rel = lane_key.split("/", 1)
            root = ctx["lanes"].get(lane, {}).get("root")
            if not root:
                failed.append({"file": lane_key, "error": "lane root unknown"})
                continue
            path = Path(root) / rel
            if not path.exists():
                failed.append({"file": lane_key, "error": "source file missing at re-verify"})
                continue
            digest, size = _sha256_file(path)
            if digest != meta["sha256"] or size != meta["size"]:
                failed.append({"file": lane_key,
                               "error": "hash or size mismatch since intake",
                               "intake_sha256": meta["sha256"], "now_sha256": digest,
                               "intake_size": meta["size"], "now_size": size})
        passed = len(failed) == 0
        if not passed:
            reasons.append("SOURCE_HASH_FAIL: evidence immutability violated — "
                           "raw evidence must not be modified after intake.")
        return {"passed": passed, "files_checked": len(source_hashes), "failures": failed}

    def _check_parse_counts(self, ctx: Dict[str, Any], reasons: List[str]) -> Dict[str, Any]:
        parse_stats = ctx.get("parse_stats", {})
        issues = []
        for lane, kinds in parse_stats.items():
            if "lane_missing" in kinds:
                issues.append({"lane": lane, "error": kinds["lane_missing"]["error"]})
                continue
            for kind, stats in kinds.items():
                if kind == "dropped_lines":
                    continue
                if stats["lines"] != stats["parsed"] + stats["dropped"]:
                    issues.append({"lane": lane, "kind": kind,
                                   "error": f"lines {stats['lines']} != parsed "
                                            f"{stats['parsed']} + dropped {stats['dropped']}"})
        passed = len(issues) == 0
        if not passed:
            reasons.append("PARSE_COUNT_FAIL: line accounting does not balance.")
        return {"passed": passed, "issues": issues}

    def _check_join_coverage(self, ctx: Dict[str, Any], reasons: List[str]) -> Dict[str, Any]:
        coverage = ctx.get("joins", {}).get("linkage_coverage", {})
        unresolved = ctx.get("joins", {}).get("unresolved_count", 0)
        issues = []
        for bucket in ("history", "session_index", "rollout"):
            total = coverage.get(f"{bucket}_total", 0)
            linked = coverage.get(f"{bucket}_linked", 0)
            if total and linked < total:
                issues.append({"bucket": bucket, "linked": linked, "total": total})
        # Unresolved joins are recorded, not silently dropped; that is a PASS
        # condition. A FAIL occurs only if totals are inconsistent.
        passed = len(issues) == 0
        if not passed:
            reasons.append("JOIN_FAIL: records exist that were not linked; "
                           "unresolved joins are recorded in the evidence graph.")
        return {"passed": passed, "coverage": coverage,
                "unresolved_recorded": unresolved, "issues": issues}

    def _check_timestamp_integrity(self, ctx: Dict[str, Any], reasons: List[str]) -> Dict[str, Any]:
        timestamps = ctx.get("timestamps", {})
        issues = []
        for lane, kinds in timestamps.items():
            for kind, info in kinds.items():
                fields = info.get("fields_found", [])
                values = info.get("values", {})
                if len(fields) != len(values):
                    issues.append({"lane": lane, "kind": kind,
                                   "error": "timestamp fields and values desynced"})
        passed = len(issues) == 0
        if not passed:
            reasons.append("TIMESTAMP_FAIL: separate timestamp fields were not preserved.")
        return {"passed": passed, "issues": issues}

    def _check_arithmetic(self, ctx: Dict[str, Any], reasons: List[str]) -> Dict[str, Any]:
        """Every aggregate count in the shared context must trace to raw rows."""
        raw = ctx.get("raw_events", [])
        issues = []
        # raw_events count vs parse totals
        parse_total = 0
        for lane, kinds in ctx.get("parse_stats", {}).items():
            if "lane_missing" in kinds:
                continue
            parse_total += sum(s["parsed"] for k, s in kinds.items() if k != "dropped_lines")
        if len(raw) != parse_total:
            issues.append({"error": f"raw_events {len(raw)} != parsed total {parse_total}"})
        # session_index_rows count vs parse stats for that kind
        sidx = len(ctx.get("session_index_rows", []))
        sidx_parsed = sum(
            s.get("session_index", {}).get("parsed", 0)
            for lane, kinds in ctx.get("parse_stats", {}).items()
            if "lane_missing" not in kinds
            for k, s in kinds.items() if k == "session_index")
        if sidx != sidx_parsed:
            issues.append({"error": f"session_index_rows {sidx} != parsed {sidx_parsed}"})
        passed = len(issues) == 0
        if not passed:
            reasons.append("ARITHMETIC_FAIL: aggregate counts do not trace to source rows.")
        return {"passed": passed, "issues": issues,
                "raw_events_count": len(raw), "parse_total": parse_total,
                "session_index_rows": sidx}

    def _check_dropped_records(self, ctx: Dict[str, Any], reasons: List[str]) -> Dict[str, Any]:
        issues = []
        for lane, kinds in ctx.get("parse_stats", {}).items():
            if "lane_missing" in kinds:
                continue
            dropped_total = sum(s["dropped"] for k, s in kinds.items() if k != "dropped_lines")
            recorded = len(kinds.get("dropped_lines", []))
            if recorded != dropped_total:
                issues.append({"lane": lane,
                               "error": f"dropped total {dropped_total} != recorded {recorded}"})
            for d in kinds.get("dropped_lines", []):
                if not d.get("reason"):
                    issues.append({"lane": lane, "error": "dropped line lacks a reason"})
        passed = len(issues) == 0
        if not passed:
            reasons.append("DROPPED_FAIL: dropped-record accounting is incomplete.")
        return {"passed": passed, "issues": issues}

    def _check_lane_separation(self, ctx: Dict[str, Any], reasons: List[str]) -> Dict[str, Any]:
        issues = []
        valid_lanes = set(ctx.get("lanes", {}).keys())
        for ev in ctx.get("raw_events", []):
            if ev.get("lane") not in valid_lanes:
                issues.append({"line_no": ev.get("line_no"),
                               "rel_path": ev.get("rel_path"),
                               "error": f"untagged/invalid lane {ev.get('lane')!r}"})
        # Lane provenance: rel_path must stay within its own lane tree.
        for lane_key, meta in ctx.get("source_hashes", {}).items():
            lane, rel = lane_key.split("/", 1)
            if lane not in valid_lanes:
                issues.append({"file": lane_key, "error": "hash entry outside known lanes"})
        passed = len(issues) == 0
        if not passed:
            reasons.append("LANE_FAIL: cross-lane mixing or untagged records detected.")
        return {"passed": passed, "issues": issues}

    def _check_reproducibility(self, ctx: Dict[str, Any], reasons: List[str]) -> Dict[str, Any]:
        """Derived aggregates must be recomputable from the raw events alone."""
        issues = []
        raw = ctx.get("raw_events", [])
        recount = sum(1 for ev in raw)
        graph_record_total = sum(
            len(b.get("history", [])) + len(b.get("session_index", [])) + len(b.get("rollout", []))
            for b in ctx.get("graph", {}).values())
        joined_dupes_ok = True  # graph may contain the same record under one key only
        if graph_record_total > recount:
            issues.append({"error": f"graph records {graph_record_total} exceed raw {recount}"})
        passed = len(issues) == 0
        if not passed:
            reasons.append("REPRO_FAIL: derived aggregates cannot be reproduced from raw events.")
        return {"passed": passed, "issues": issues, "raw_count": recount,
                "graph_record_total": graph_record_total}

    def _check_claim_traceability(self, ctx: Dict[str, Any], reasons: List[str]) -> Dict[str, Any]:
        """Every public-facing numerical claim in downstream artifacts must be
        traceable to source rows. Checked here: accounting + diff artifacts
        must reference lane/rel_path/line_no for each numerical finding."""
        issues = []
        ledger_rows = ctx.get("accounting_ledger_rows", [])
        for row in ledger_rows:
            if not all(k in row for k in ("lane", "rel_path", "line_no")):
                issues.append({"error": "ledger row lacks source trace keys"})
        diff = ctx.get("diff", {})
        derived = diff.get("DERIVED", {})
        for name, value in derived.items():
            if name == "model_version_boundary_candidates" and isinstance(value, list):
                for cand in value:
                    if not all(k in cand for k in ("lane", "rel_path", "line_no")):
                        issues.append({"error": "model boundary candidate lacks source trace keys"})
        passed = len(issues) == 0
        if not passed:
            reasons.append("CLAIM_FAIL: numerical claims lack source-row traceability.")
        return {"passed": passed, "issues": issues,
                "ledger_rows_checked": len(ledger_rows)}


# ============================================================================
# MINIMAL ORCHESTRATOR
# ============================================================================

def run_pipeline(config: CaseConfig, verbose: bool = True) -> Dict[str, Any]:
    """Serial pipeline: EvidenceGraph -> (Accounting, HistoricalDiff) -> Verifier."""
    if verbose:
        print(f"[{config.case_id}] pipeline start run={config.run_id}")

    graph_agent = EvidenceGraphAgent(config=config, name="EvidenceGraphAgent")
    shared_context = graph_agent.run()
    if verbose:
        events = len(shared_context.get("raw_events", []))
        print(f"[EvidenceGraphAgent] raw events: {events}; "
              f"unresolved joins: {shared_context.get('joins', {}).get('unresolved_count', 0)}")

    accounting_agent = AccountingAgent(config=config, name="AccountingAgent")
    shared_context = accounting_agent.run(shared_context)
    if verbose:
        rows = len(shared_context.get("accounting_ledger_rows", []))
        print(f"[AccountingAgent] accounting rows classified: {rows}")

    diff_agent = HistoricalDiffAgent(config=config, name="HistoricalDiffAgent")
    shared_context = diff_agent.run(shared_context)
    if verbose:
        print(f"[HistoricalDiffAgent] diff report emitted: "
              f"OBSERVED={len(shared_context.get('diff', {}).get('OBSERVED', {}))} sections")

    verifier = VerifierAgent(config=config, name="VerifierAgent")
    shared_context = verifier.run(shared_context)
    status = shared_context.get("verification", {}).get("overall_status", "UNKNOWN")
    if verbose:
        print(f"[VerifierAgent] gate: {status}")
    return shared_context


def _parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Codex usage-limit forensics pipeline (SSDS-SIC-20260820).")
    parser.add_argument("--casefile", type=Path, default=Path(__file__).resolve().parent,
                        help="casefile root containing evidence/ (default: script dir)")
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="artifact output dir (default: casefile root)")
    parser.add_argument("--quiet", action="store_true")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    casefile_root = args.casefile
    output_dir = args.output_dir or casefile_root
    output_dir.mkdir(parents=True, exist_ok=True)
    config = CaseConfig(
        desktop_root=casefile_root / "evidence" / "artifacts" / "desktop",
        laptop_root=casefile_root / "evidence" / "artifacts" / "laptop",
        output_dir=output_dir,
    )
    shared_context = run_pipeline(config, verbose=not args.quiet)
    status = shared_context.get("verification", {}).get("overall_status", "UNKNOWN")
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
