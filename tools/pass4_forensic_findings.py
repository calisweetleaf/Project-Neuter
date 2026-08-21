#!/usr/bin/env python3
"""Project Neuter Pass 4: consolidated cross-regime forensic findings.

This is deliberately a measurement pass, not an entitlement estimator. It
rebuilds interval accounting from immutable Pass 1 ledgers under two explicit
views: INCLUSIVE (all locally monotonic exact-reset session fragments) and
FILTERED (same, minus known replay-run sessions and exact duplicate events).
Neither view silently solves account scope or trajectory overlap; both expose
those variables in the resulting report.
"""
from __future__ import annotations

import argparse, csv, hashlib, json, math, statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "forensic-pass4-20260821"
SOURCES = {
    "laptop_ledger": "outputs/laptop-20260820-221938/accounting_events.jsonl",
    "desktop_ledger": "outputs/desktop-20260821-124639/accounting_events.jsonl",
    "laptop_replay_runs": "outputs/laptop-replay-runs-20260821/replay_runs.jsonl",
    "desktop_replay_runs": "outputs/desktop-replay-runs-20260821/replay_runs.jsonl",
}

def h(path: Path) -> str:
    d = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()

def iso(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def label(x: object) -> str:
    return "null/missing" if x is None else str(x)

def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            try: yield n, json.loads(line)
            except json.JSONDecodeError as e: raise SystemExit(f"FATAL malformed JSONL {path}:{n}: {e}")

def replay_sessions(path: Path) -> set[str]:
    out=set()
    for _, r in read_jsonl(path):
        out.add(r["left_session_id"]); out.add(r["right_session_id"])
    return out

def q(vals: list[float], p: float) -> float | None:
    if not vals: return None
    s=sorted(vals); return s[round((len(s)-1)*p)]

def stats(rows: list[dict]) -> dict:
    t=sum(r["tokens"] for r in rows); dp=sum(r["dpct"] for r in rows)
    values=[r["tokens_per_pct"] for r in rows]
    return {"intervals":len(rows), "tokens":round(t,3), "delta_pct":round(dp,3),
            "weighted_tokens_per_pct":round(t/dp,3) if dp else None,
            "observed_100pct_extrapolation":round(t/dp*100,3) if dp else None,
            "median_tokens_per_pct":round(statistics.median(values),3) if values else None,
            "p10":round(q(values,.1),3) if values else None,
            "p90":round(q(values,.9),3) if values else None}

def overlap(windows: list[tuple[float,float]]) -> tuple[int,int]:
    points=[]
    for a,b in windows: points += [(a,1),(b,-1)]
    active=maxa=pairs=0
    for _,d in sorted(points, key=lambda x:(x[0],-x[1])):
        if d==1: pairs += active; active += 1; maxa=max(maxa,active)
        else: active -= 1
    return pairs,maxa

def svg_bars(path: Path, title: str, rows: list[dict], value: str) -> None:
    rows=rows[:18]; width=1120; left=370; top=70; step=31; height=top+step*max(1,len(rows))+70
    mx=max([r.get(value) or 0 for r in rows] or [1]); parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"><style>text{{font-family:system-ui;font-size:12px;fill:#1f2937}}.t{{font-size:18px;font-weight:700}}.s{{font-size:10px}}</style><text x="20" y="28" class="t">{title}</text>']
    for i,r in enumerate(rows):
        y=top+i*step; v=r.get(value) or 0; w=(width-left-70)*v/mx
        name=f"{r['lane']} | {r['limit_id']} | {r['plan_type']} | {r['role']} | {r['window_minutes']}m"
        parts += [f'<text x="15" y="{y+14}" class="s">{name}</text>',f'<rect x="{left}" y="{y}" width="{w:.1f}" height="18" fill="#2563eb"/>',f'<text x="{left+w+6:.1f}" y="{y+14}">{v:,.0f}</text>']
    parts.append('</svg>'); path.write_text(''.join(parts),encoding='utf-8')

def svg_timeline(path: Path, rows: list[dict]) -> None:
    rows=sorted(rows,key=lambda r:(r['first'],r['lane'])); lo=min(r['first'] for r in rows); hi=max(r['last'] for r in rows); width=1220; left=360; top=70; step=31; height=top+step*len(rows)+75
    scale=lambda x:left+(width-left-40)*(x-lo)/(hi-lo)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"><style>text{{font-family:system-ui;font-size:11px;fill:#1f2937}}.t{{font-size:18px;font-weight:700}}.s{{font-size:10px}}</style><text x="20" y="28" class="t">Observed configuration chronology — first/last retained observation</text>']
    for i,r in enumerate(rows):
        y=top+i*step; color='#2563eb' if r['lane']=='laptop' else '#b45309'; x=scale(r['first']); w=max(2,scale(r['last'])-x)
        n=f"{r['lane']} | {r['limit_id']} | {r['plan_type']} | {r['primary_minutes']}/{r['secondary_minutes']}m"
        parts += [f'<text x="15" y="{y+13}" class="s">{n}</text>',f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="17" fill="{color}"/>']
    for frac in (0,.25,.5,.75,1):
        x=left+(width-left-40)*frac; t=iso(lo+(hi-lo)*frac)[:10]; parts += [f'<line x1="{x:.1f}" y1="45" x2="{x:.1f}" y2="{height-35}" stroke="#d1d5db"/>',f'<text x="{x-30:.1f}" y="{height-15}">{t}</text>']
    parts.append('</svg>');path.write_text(''.join(parts),encoding='utf-8')

def main() -> None:
    OUT.mkdir(parents=True,exist_ok=True)
    replay={"laptop":replay_sessions(ROOT/SOURCES["laptop_replay_runs"]),"desktop":replay_sessions(ROOT/SOURCES["desktop_replay_runs"])}
    events=[]; configs={}; epoch_rows=[]; grouped=defaultdict(list); exact=defaultdict(list)
    for lane, source in (("laptop",SOURCES["laptop_ledger"]),("desktop",SOURCES["desktop_ledger"])):
        for _,e in read_jsonl(ROOT/source):
            for role in ("primary","secondary"):
                pct=e.get(role+"_pct"); reset=e.get(role+"_reset"); win=e.get(role+"_window")
                if pct is None or reset is None or win is None: continue
                lim,plan=e.get("limit_id"),e.get("plan_type")
                nominal=(lane,label(lim),label(plan),role,int(win)); epoch=(nominal,float(reset)); sid=e["session_id"]
                lu=(e.get("last_usage") or {}).get("total_tokens")
                ev={"lane":lane,"session_id":sid,"ts":float(e["ts_epoch"]),"limit_id":label(lim),"plan_type":label(plan),"role":role,"window_minutes":int(win),"reset_epoch":float(reset),"pct":float(pct),"last_tokens":float(lu or 0),"file":e["file"],"line":e["line"]}
                events.append(ev); grouped[(sid,epoch)].append(ev); exact[epoch].append(ev)
                ck=(lane,label(lim),label(plan),e.get("primary_window"),e.get("secondary_window"))
                c=configs.setdefault(ck,{"lane":lane,"limit_id":label(lim),"plan_type":label(plan),"primary_minutes":e.get("primary_window"),"secondary_minutes":e.get("secondary_window"),"first":ev["ts"],"last":ev["ts"],"observations":0,"sessions":set(),"workload":0.0})
                c["first"]=min(c["first"],ev["ts"]); c["last"]=max(c["last"],ev["ts"]); c["observations"]+=1; c["sessions"].add(sid)
                # Only count real request workload once per event, through primary.
                if role=="primary": c["workload"]+=ev["last_tokens"]
    # Exact epoch inventory and nominal overlap topology.
    by_nom=defaultdict(list)
    for (nom,reset), rs in exact.items():
        rs.sort(key=lambda x:(x["ts"],x["file"],x["line"])); p=[r["pct"] for r in rs]
        inc=sum(b>a for a,b in zip(p,p[1:])); dec=sum(b<a for a,b in zip(p,p[1:])); flat=len(p)-1-inc-dec
        row={"lane":nom[0],"limit_id":nom[1],"plan_type":nom[2],"role":nom[3],"window_minutes":nom[4],"reset_epoch":reset,"first_observed":iso(rs[0]["ts"]),"last_observed":iso(rs[-1]["ts"]),"observations":len(rs),"sessions":len({r["session_id"] for r in rs}),"pct_min":min(p),"pct_max":max(p),"increases":inc,"decreases":dec,"unchanged":flat}
        epoch_rows.append(row); by_nom[nom].append((rs[0]["ts"],rs[-1]["ts"],row))
    topology=[]
    overlap_by_nom={}
    for nom, ws in by_nom.items():
        pairs,mx=overlap([(a,b) for a,b,_ in ws]); overlap_by_nom[nom]=(pairs,mx)
        topology.append({"lane":nom[0],"limit_id":nom[1],"plan_type":nom[2],"role":nom[3],"window_minutes":nom[4],"exact_reset_epochs":len(ws),"overlap_pairs":pairs,"max_concurrent":mx})
    # Event exact duplicates are evidence, never silently removed.
    sig=Counter((x["file"],x["ts"],x["last_tokens"],x["pct"],x["reset_epoch"],x["role"]) for x in events)
    intervals=[]; rejects=[]
    for (sid,(nom,reset)), rs in grouped.items():
        rs.sort(key=lambda x:(x["ts"],x["file"],x["line"])); first=rs[0]; start=first; prev=first; acc=first["last_tokens"]; frag_dup=sig[(first["file"],first["ts"],first["last_tokens"],first["pct"],first["reset_epoch"],first["role"])]>1
        for cur in rs[1:]:
            curdup=sig[(cur["file"],cur["ts"],cur["last_tokens"],cur["pct"],cur["reset_epoch"],cur["role"])]>1; frag_dup |= curdup
            if cur["pct"] < prev["pct"]:
                rejects.append({"kind":"pct_decrease_fragment_break","lane":cur["lane"],"session_id":sid,"limit_id":cur["limit_id"],"plan_type":cur["plan_type"],"role":cur["role"],"window_minutes":cur["window_minutes"],"reset_epoch":reset,"pct_from":prev["pct"],"pct_to":cur["pct"],"ts":iso(cur["ts"])})
                start=cur; prev=cur; acc=cur["last_tokens"]; frag_dup=curdup; continue
            if cur["pct"] == prev["pct"]:
                acc += cur["last_tokens"]; prev=cur; continue
            dp=cur["pct"]-start["pct"]; tokens=acc+cur["last_tokens"]
            if tokens<=0: rejects.append({"kind":"zero_workload_increase","lane":cur["lane"],"session_id":sid,"role":cur["role"],"reset_epoch":reset,"ts":iso(cur["ts"])} )
            else:
                pairs,mx=overlap_by_nom[nom]
                intervals.append({"lane":cur["lane"],"session_id":sid,"limit_id":cur["limit_id"],"plan_type":cur["plan_type"],"role":cur["role"],"window_minutes":cur["window_minutes"],"reset_epoch":reset,"from_ts":iso(start["ts"]),"to_ts":iso(cur["ts"]),"pct_from":start["pct"],"pct_to":cur["pct"],"dpct":dp,"tokens":tokens,"tokens_per_pct":tokens/dp,"session_in_replay_run":sid in replay[cur["lane"]],"duplicate_event":frag_dup,"nominal_epoch_overlap_pairs":pairs,"nominal_max_concurrent_epochs":mx})
            start=cur; prev=cur; acc=0; frag_dup=False
    # Full observed 0→100 spans are reported separately, never assumed to be
    # account-wide windows. This is the strongest retained full-span evidence.
    full=[]
    for (sid,(nom,reset)), rs in grouped.items():
        rs=sorted(rs,key=lambda x:(x["ts"],x["file"],x["line"]))
        pcts=[r["pct"] for r in rs]
        if min(pcts)!=0 or max(pcts)!=100: continue
        ir=[r for r in intervals if r["session_id"]==sid and r["reset_epoch"]==reset and (r["lane"],r["limit_id"],r["plan_type"],r["role"],r["window_minutes"])==nom]
        if not ir: continue
        dec=any(b<a for a,b in zip(pcts,pcts[1:]))
        dup=any(r["duplicate_event"] for r in ir); rep=any(r["session_in_replay_run"] for r in ir)
        st=stats(ir)
        full.append({"lane":nom[0],"limit_id":nom[1],"plan_type":nom[2],"role":nom[3],"window_minutes":nom[4],"session_id":sid,"reset_epoch":reset,"first_observed":iso(rs[0]["ts"]),"last_observed":iso(rs[-1]["ts"]),"observed_pct_min":min(pcts),"observed_pct_max":max(pcts),"monotonic":not dec,"session_in_replay_run":rep,"duplicate_event":dup,"intervals":st["intervals"],"workload_tokens":st["tokens"],"observed_full_span_workload":st["weighted_tokens_per_pct"]*100 if st["weighted_tokens_per_pct"] else None,"nominal_overlap_pairs":overlap_by_nom[nom][0],"nominal_max_concurrent":overlap_by_nom[nom][1]})
    # Aggregate all numerical views by subscription/role/window stratum.
    def key(r): return tuple(r[x] for x in ("lane","limit_id","plan_type","role","window_minutes"))
    strata=[]
    for k in sorted({key(r) for r in intervals}):
        rows=[r for r in intervals if key(r)==k]; filt=[r for r in rows if not r["session_in_replay_run"] and not r["duplicate_event"]]
        a=stats(rows); b=stats(filt)
        strata.append(dict(zip(("lane","limit_id","plan_type","role","window_minutes"),k), inclusive=a, filtered=b,
          replay_exposed_intervals=sum(r["session_in_replay_run"] for r in rows), duplicate_exposed_intervals=sum(r["duplicate_event"] for r in rows),
          overlap_pairs=overlap_by_nom[(k[0],k[1],k[2],k[3],k[4])][0], max_concurrent=overlap_by_nom[(k[0],k[1],k[2],k[3],k[4])][1]))
    catalog=[]
    for c in configs.values(): catalog.append({**{k:v for k,v in c.items() if k not in ("sessions",)},"first_observed":iso(c["first"]),"last_observed":iso(c["last"]),"sessions":len(c["sessions"])})
    catalog.sort(key=lambda x:(x["lane"],x["first"]))
    # Output machine layer.
    def write_csv(name, rows):
        with (OUT/name).open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=sorted({k for r in rows for k in r}));w.writeheader();w.writerows(rows)
    write_csv("regime_catalog.csv",catalog); write_csv("epoch_inventory.csv",epoch_rows); write_csv("trajectory_topology.csv",topology)
    write_csv("full_span_candidates.csv",full)
    flat=[]
    for s in strata:
        base={k:s[k] for k in ("lane","limit_id","plan_type","role","window_minutes","replay_exposed_intervals","duplicate_exposed_intervals","overlap_pairs","max_concurrent")}
        for view in ("inclusive","filtered"): flat.append({**base,"view":view,**s[view]})
    # Requested old/new comparisons. These are direct numerical ratios, with
    # no claim that differently-labelled/scoped structures are equivalent.
    def select(lane, lim, plan, role, window):
        return next((s for s in strata if (s['lane'],s['limit_id'],s['plan_type'],s['role'],s['window_minutes'])==(lane,lim,plan,role,window)),None)
    comparisons=[]
    pairs=[
        ("desktop oldest primary 299 → laptop old primary 300",select('desktop','null/missing','null/missing','primary',299),select('laptop','codex','prolite','primary',300),"near-window comparison; identifiers/scope differ"),
        ("desktop oldest secondary 10079 → laptop old secondary 10080",select('desktop','null/missing','null/missing','secondary',10079),select('laptop','codex','prolite','secondary',10080),"near-week comparison; identifiers/scope differ"),
        ("desktop oldest primary 299 → laptop new primary 10080",select('desktop','null/missing','null/missing','primary',299),select('laptop','codex','prolite','primary',10080),"pre/post topology comparison; windows and identifiers differ"),
        ("desktop oldest secondary 10079 → laptop new primary 10080",select('desktop','null/missing','null/missing','secondary',10079),select('laptop','codex','prolite','primary',10080),"requested old-secondary/new-primary comparison; role/scope equivalence not established"),
    ]
    for name,a,b,note in pairs:
        if not a or not b: continue
        for view in ('inclusive','filtered'):
            old=a[view]; new=b[view]; ratio=new['weighted_tokens_per_pct']/old['weighted_tokens_per_pct'] if old['weighted_tokens_per_pct'] else None
            comparisons.append({"comparison":name,"view":view,"old_tokens_per_pct":old['weighted_tokens_per_pct'],"new_tokens_per_pct":new['weighted_tokens_per_pct'],"new_over_old_ratio":round(ratio,4) if ratio else None,"old_intervals":old['intervals'],"new_intervals":new['intervals'],"old_overlap_pairs":a['overlap_pairs'],"new_overlap_pairs":b['overlap_pairs'],"old_max_concurrent":a['max_concurrent'],"new_max_concurrent":b['max_concurrent'],"interpretation_boundary":note})
    write_csv("strata_comparison.csv",flat)
    write_csv("cross_regime_comparisons.csv",comparisons)
    with (OUT/"local_intervals.jsonl").open("w",encoding="utf-8") as f:
        for r in intervals:f.write(json.dumps(r,sort_keys=True)+"\n")
    with (OUT/"rejected_fragments.jsonl").open("w",encoding="utf-8") as f:
        for r in rejects:f.write(json.dumps(r,sort_keys=True)+"\n")
    # Charts (internal forensic figures, not public artifact work).
    svg_bars(OUT/"workload_per_pct_inclusive.svg","Inclusive observed workload per percentage point",[dict(r,**r["inclusive"]) for r in strata],"weighted_tokens_per_pct")
    svg_bars(OUT/"workload_per_pct_filtered.svg","Replay/duplicate-filtered observed workload per percentage point",[dict(r,**r["filtered"]) for r in strata],"weighted_tokens_per_pct")
    svg_timeline(OUT/"regime_timeline.svg",catalog)
    md=["# Project Neuter — Pass 4 Consolidated Forensic Findings","","## Scope","","This pass measures both Pass 1 ledgers without modifying raw evidence. It is a findings package: numerical inclusive and filtered views, topology, workload, and contamination—not an entitlement conclusion.","","## Executive findings","",f"- Parsed **{len(events):,}** role observations into **{len(epoch_rows):,}** exact reset epochs and **{len(intervals):,}** locally monotonic exact-reset/session movement intervals.",f"- Preserved **{len(rejects):,}** fragment breaks/rejections; no row is silently dropped.",f"- Found **{len(catalog):,}** observed lane/configuration strata and **{len(topology):,}** nominal counter topologies.","- Every slope below is workload per *observed percentage movement*. `×100` is an extrapolation, not a reconstructed entitlement or capacity.","- FILTERED excludes only sessions named by existing replay-run evidence plus exact duplicate events. It is a sensitivity view, not a claim that all remaining rows are clean; overlap and scope remain reported.","","## Observed regime configurations and workload","","| lane | limit | plan | primary min | secondary min | first observed | last observed | sessions | primary-event workload |","|---|---|---|---:|---:|---|---|---:|---:|"]
    for r in catalog: md.append(f"| {r['lane']} | {r['limit_id']} | {r['plan_type']} | {r['primary_minutes']} | {r['secondary_minutes']} | {r['first_observed']} | {r['last_observed']} | {r['sessions']:,} | {r['workload']:,.0f} |")
    md += ["","## Counter topology","","| lane | limit | plan | role | window min | exact epochs | overlap pairs | max concurrent |","|---|---|---|---|---:|---:|---:|---:|"]
    for r in sorted(topology,key=lambda x:(x['lane'],x['limit_id'],x['plan_type'],x['role'],x['window_minutes'])): md.append(f"| {r['lane']} | {r['limit_id']} | {r['plan_type']} | {r['role']} | {r['window_minutes']} | {r['exact_reset_epochs']} | {r['overlap_pairs']} | {r['max_concurrent']} |")
    md += ["","## Workload per observed percentage movement","","`inclusive` keeps every locally monotonic exact-reset/session fragment. `filtered` removes only intervals involving sessions in the persisted replay-run inventory or exact duplicate events. Both retain unresolved scope/trajectory problems; the columns make their sensitivity visible.","","| lane | limit | plan | role/window | view | intervals | tokens | Δ% | weighted tokens/% | ×100 extrapolation | p10–p90 | replay exposed | dup exposed | overlap pairs / max concurrent |","|---|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|"]
    for r in flat:
        md.append(f"| {r['lane']} | {r['limit_id']} | {r['plan_type']} | {r['role']}/{r['window_minutes']}m | {r['view']} | {r['intervals']:,} | {r['tokens']:,.0f} | {r['delta_pct']:,.0f} | {r['weighted_tokens_per_pct'] or 0:,.0f} | {r['observed_100pct_extrapolation'] or 0:,.0f} | {r['p10'] or 0:,.0f}–{r['p90'] or 0:,.0f} | {r['replay_exposed_intervals']:,} | {r['duplicate_exposed_intervals']:,} | {r['overlap_pairs']:,} / {r['max_concurrent']} |")
    md += ["","## Cross-regime numerical comparisons","","These ratios answer the requested old/new question numerically. They are workload-per-observed-percent ratios, with inclusive and replay/duplicate-filtered sensitivity views. They do **not** assert scope, role, plan, or server-side entitlement equivalence.","","| comparison | view | old tokens/% | new tokens/% | new/old | old/new intervals | old/new overlap pairs | boundary |","|---|---|---:|---:|---:|---:|---:|---|"]
    for r in comparisons: md.append(f"| {r['comparison']} | {r['view']} | {r['old_tokens_per_pct']:,.0f} | {r['new_tokens_per_pct']:,.0f} | {r['new_over_old_ratio']:.3f}× | {r['old_intervals']:,}/{r['new_intervals']:,} | {r['old_overlap_pairs']:,}/{r['new_overlap_pairs']:,} | {r['interpretation_boundary']} |")
    md += ["","## Full observed 0→100 candidates","",f"Found **{len(full):,}** session/exact-reset fragments that observed both 0% and 100%. They are full *displayed-percent spans*, not automatically full account windows. Rows tagged replay/duplicate/overlap remain numerically present and visibly contaminated.","","| lane | limit | plan | role/window | session | monotonic | replay | duplicate | workload | 100%-span extrapolation | overlap / concurrency |","|---|---|---|---|---|---|---|---|---:|---:|---|"]
    for r in sorted(full,key=lambda x:(x['lane'],x['limit_id'],x['plan_type'],x['role'],x['window_minutes'],x['first_observed']))[:100]: md.append(f"| {r['lane']} | {r['limit_id']} | {r['plan_type']} | {r['role']}/{r['window_minutes']}m | {r['session_id'][:8]} | {r['monotonic']} | {r['session_in_replay_run']} | {r['duplicate_event']} | {r['workload_tokens']:,.0f} | {r['observed_full_span_workload'] or 0:,.0f} | {r['nominal_overlap_pairs']:,} / {r['nominal_max_concurrent']} |")
    md += ["","## Interpretation and exact remaining gaps","","1. The inclusive/filtered spread is the first hard sensitivity band for replay/duplicate exposure. It does **not** solve server scope, nor does it prove a remaining interval belongs to one global counter.","2. A nominal label with overlapping exact reset observation windows cannot be used as a unique counter identity. The topology table quantifies this per stratum rather than stopping the calculation.","3. Full observed 0→100 candidates above are quantified but remain labelled by replay/duplicate exposure and nominal overlap. Only a 0→100 row with no unresolved identity/scope ambiguity could support a true effective-window reconstruction.","4. The cross-regime ratios quantify the comparison now; their stated role/window/scope boundaries are the exact gaps preventing conversion into a subscription-entitlement claim.","","## Figures","","- `regime_timeline.svg` — first/last retained observation, not inferred change instants.","- `workload_per_pct_inclusive.svg`","- `workload_per_pct_filtered.svg`","- `regime_catalog.csv`, `epoch_inventory.csv`, `trajectory_topology.csv`, `strata_comparison.csv`, `cross_regime_comparisons.csv`, `full_span_candidates.csv`, `local_intervals.jsonl`, and `rejected_fragments.jsonl` are the machine/audit layer."]
    (OUT/"forensic_findings.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    manifest={"sources":{v:{"sha256":h(ROOT/v),"bytes":(ROOT/v).stat().st_size} for v in SOURCES.values()},"counts":{"role_observations":len(events),"exact_epochs":len(epoch_rows),"local_intervals":len(intervals),"rejected_fragments":len(rejects),"regime_configurations":len(catalog),"full_span_candidates":len(full)},"outputs":[p.name for p in OUT.iterdir() if p.name!="manifest.json"]}
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(manifest["counts"],sort_keys=True))

if __name__ == "__main__": main()
