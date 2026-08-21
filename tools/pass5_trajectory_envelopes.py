#!/usr/bin/env python3
"""Pass 5 — exact-reset trajectory envelopes and clustered comparison bands.

Uses only Pass 4 persisted measurements. Exact reset is a deliberately narrow
candidate identity; overlap/scope are reported rather than assumed away.
Bootstrap resampling is by session/reset fragment, not by individual interval.
"""
from __future__ import annotations
import csv, hashlib, json, random, statistics
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'outputs/forensic-pass4-20260821'
OUT=ROOT/'outputs/forensic-pass5-trajectory-envelopes-20260821'
SOURCES=['local_intervals.jsonl','trajectory_topology.csv','full_span_candidates.csv','cross_regime_comparisons.csv']

def sha(p):
 d=hashlib.sha256();d.update(p.read_bytes());return d.hexdigest()
def q(v,p):
 s=sorted(v);return s[round((len(s)-1)*p)] if s else None
def key(r):return tuple(r[x] for x in ('lane','limit_id','plan_type','role','window_minutes'))
def stat(rows):
 t=sum(r['tokens'] for r in rows); d=sum(r['dpct'] for r in rows)
 return {'intervals':len(rows),'tokens':round(t,3),'delta_pct':round(d,3),'tokens_per_pct':round(t/d,3) if d else None,'x100':round(t/d*100,3) if d else None}
def write_csv(path,rows):
 fields=sorted({k for r in rows for k in r})
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def clusters(rows):
 d=defaultdict(list)
 for r in rows:d[(r['session_id'],r['reset_epoch'])].append(r)
 return list(d.values())
def boot(rows,n=1000,seed=0):
 c=clusters(rows)
 if not c:return []
 rng=random.Random(seed);out=[]
 for _ in range(n):
  pick=[c[rng.randrange(len(c))] for __ in range(len(c))]
  s=stat([r for g in pick for r in g])['tokens_per_pct']
  if s is not None:out.append(s)
 return out
def bar_svg(path,title,rows):
 w,h,left=1120,80+38*len(rows),440; mx=max(r['ratio_p95'] for r in rows)
 p=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><style>text{{font-family:system-ui;font-size:12px;fill:#172033}}.t{{font-size:18px;font-weight:700}}.s{{font-size:10px}}</style><text x="20" y="28" class="t">{title}</text>']
 for i,r in enumerate(rows):
  y=55+i*38; a=left+r['ratio_p05']/mx*(w-left-100);b=left+r['ratio_p95']/mx*(w-left-100);m=left+r['ratio_median']/mx*(w-left-100)
  p += [f'<text class="s" x="15" y="{y+10}">{r["comparison"]} · {r["view"]}</text>',f'<line x1="{a:.1f}" y1="{y+22}" x2="{b:.1f}" y2="{y+22}" stroke="#2563eb" stroke-width="7"/>',f'<line x1="{m:.1f}" y1="{y+14}" x2="{m:.1f}" y2="{y+30}" stroke="#111827" stroke-width="2"/>',f'<text x="{b+8:.1f}" y="{y+26}">{r["ratio_p05"]:.2f}–{r["ratio_p95"]:.2f}×</text>']
 p.append('</svg>');path.write_text(''.join(p),encoding='utf-8')

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 rows=[json.loads(x) for x in (IN/'local_intervals.jsonl').read_text().splitlines()]
 topo={tuple([r['lane'],r['limit_id'],r['plan_type'],r['role'],int(r['window_minutes'])]):r for r in csv.DictReader((IN/'trajectory_topology.csv').open())}
 # Normalize numeric input loaded from JSON.
 for r in rows:r['window_minutes']=int(r['window_minutes'])
 env=[]; by_epoch=defaultdict(list)
 for r in rows:by_epoch[(key(r),r['reset_epoch'])].append(r)
 full={(r['lane'],r['limit_id'],r['plan_type'],r['role'],int(r['window_minutes']),float(r['reset_epoch'])):r for r in csv.DictReader((IN/'full_span_candidates.csv').open())}
 for (k,reset),rs in by_epoch.items():
  filt=[r for r in rs if not r['session_in_replay_run'] and not r['duplicate_event']]
  t=topo[k]; fr=full.get((*k,float(reset)))
  env.append({'lane':k[0],'limit_id':k[1],'plan_type':k[2],'role':k[3],'window_minutes':k[4],'reset_epoch':reset,'sessions':len({r['session_id'] for r in rs}),'first_ts':min(r['from_ts'] for r in rs),'last_ts':max(r['to_ts'] for r in rs),'pct_min':min(r['pct_from'] for r in rs),'pct_max':max(r['pct_to'] for r in rs),'full_observed_0_100':fr is not None,'replay_exposed':sum(r['session_in_replay_run'] for r in rs),'duplicate_exposed':sum(r['duplicate_event'] for r in rs),'overlap_pairs':int(t['overlap_pairs']),'max_concurrent':int(t['max_concurrent']),'inclusive_tpp':stat(rs)['tokens_per_pct'],'filtered_tpp':stat(filt)['tokens_per_pct'],'inclusive_tokens':stat(rs)['tokens'],'filtered_tokens':stat(filt)['tokens']})
 write_csv(OUT/'trajectory_envelopes.csv',env)
 # Direct old/new ratio bands. Each comparison is independently cluster-resampled.
 def sel(k):return [r for r in rows if key(r)==k]
 defs=[
 ('desktop primary 299 → laptop old primary 300',('desktop','null/missing','null/missing','primary',299),('laptop','codex','prolite','primary',300),'near-window; identifiers/scope differ'),
 ('desktop secondary 10079 → laptop old secondary 10080',('desktop','null/missing','null/missing','secondary',10079),('laptop','codex','prolite','secondary',10080),'near-week; identifiers/scope differ'),
 ('desktop primary 299 → laptop new primary 10080',('desktop','null/missing','null/missing','primary',299),('laptop','codex','prolite','primary',10080),'pre/post topology; windows and identifiers differ'),
 ('desktop secondary 10079 → laptop new primary 10080',('desktop','null/missing','null/missing','secondary',10079),('laptop','codex','prolite','primary',10080),'role/scope equivalence not established'),]
 bands=[]
 for n,a,b,boundary in defs:
  for view in ('inclusive','filtered'):
   ar=sel(a);br=sel(b)
   if view=='filtered': ar=[r for r in ar if not r['session_in_replay_run'] and not r['duplicate_event']];br=[r for r in br if not r['session_in_replay_run'] and not r['duplicate_event']]
   seed=lambda suffix:int(hashlib.sha256(f'{n}|{view}|{suffix}'.encode()).hexdigest()[:8],16)
   ba=boot(ar,1000,seed('a'));bb=boot(br,1000,seed('b'))
   ratios=[y/x for x,y in zip(ba,bb) if x]
   bands.append({'comparison':n,'view':view,'old_clusters':len(clusters(ar)),'new_clusters':len(clusters(br)),'old_tpp':stat(ar)['tokens_per_pct'],'new_tpp':stat(br)['tokens_per_pct'],'ratio_point':round(stat(br)['tokens_per_pct']/stat(ar)['tokens_per_pct'],4),'ratio_p05':round(q(ratios,.05),4),'ratio_median':round(q(ratios,.5),4),'ratio_p95':round(q(ratios,.95),4),'boundary':boundary})
 write_csv(OUT/'comparison_bootstrap_bands.csv',bands);bar_svg(OUT/'comparison_ratio_bands.svg','Cluster-resampled new/old workload-per-percent ratios (90% bands)',bands)
 fulls=[r for r in env if r['full_observed_0_100']]
 md=['# Project Neuter — Pass 5 Trajectory Envelopes and Comparison Bands','', '## What this pass adds','', 'Pass 4 measured all local exact-reset/session movement. Pass 5 groups those intervals into **exact-reset candidate trajectory envelopes** and resamples at the session/reset fragment level. This avoids pretending thousands of adjacent interval rows are independent observations. Exact reset is still not assumed to establish account scope or unique server-side identity; overlap remains on every row.','',f'- Exact-reset candidate envelopes: **{len(env):,}**','- Full observed 0→100 envelopes: **%d**' % len(fulls),'- Bootstrap: 1,000 deterministic cluster resamples per comparison/view; 5th–95th percentile ratio band.','','## Exact-reset envelope inventory','','| lane | limit | plan | role/window | envelopes | full 0→100 | replay-exposed envelopes | overlap-free envelopes |','|---|---|---|---|---:|---:|---:|---:|']
 for k in sorted({(x['lane'],x['limit_id'],x['plan_type'],x['role'],x['window_minutes']) for x in env}):
  es=[x for x in env if (x['lane'],x['limit_id'],x['plan_type'],x['role'],x['window_minutes'])==k]
  md.append(f'| {k[0]} | {k[1]} | {k[2]} | {k[3]}/{k[4]}m | {len(es):,} | {sum(x["full_observed_0_100"] for x in es)} | {sum(x["replay_exposed"]>0 for x in es):,} | {sum(x["overlap_pairs"]==0 for x in es):,} |')
 md += ['','## Cross-regime cluster-resampled ratios','','| comparison | view | old tpp | new tpp | point ratio | 90% cluster band | old/new clusters | boundary |','|---|---|---:|---:|---:|---:|---:|---|']
 for r in bands:md.append(f'| {r["comparison"]} | {r["view"]} | {r["old_tpp"]:,.0f} | {r["new_tpp"]:,.0f} | {r["ratio_point"]:.2f}× | {r["ratio_p05"]:.2f}–{r["ratio_p95"]:.2f}× | {r["old_clusters"]}/{r["new_clusters"]} | {r["boundary"]} |')
 md += ['','## Full observed spans','','Pass 4 found three full observed 0→100 laptop primary-300 fragments. Pass 5 maps their exact reset epochs into candidate envelopes, all with no replay/duplicate flag but with 19 nominal overlap pairs / max concurrency 3. `local interval workload` is the actual sum inside the exact-reset envelope; `slope ×100` is separately shown because multi-session envelope Δ% can exceed 100. Neither is silently renamed subscription capacity.','','| reset epoch | tokens per displayed % | local interval workload | slope ×100 | sessions | overlap / concurrency |','|---:|---:|---:|---:|---:|---|']
 for x in fulls:md.append(f'| {x["reset_epoch"]:.0f} | {x["inclusive_tpp"]:,.0f} | {x["inclusive_tokens"]:,.0f} | {x["inclusive_tpp"]*100:,.0f} | {x["sessions"]} | {x["overlap_pairs"]} / {x["max_concurrent"]} |')
 md += ['','## Current defensible numerical statement','','Across requested desktop-old/laptop-new comparisons, the inclusive and replay/duplicate-filtered ratios remain large after cluster resampling. The band quantifies sampling/fragment heterogeneity; it does not remove the recorded role, window, label, overlap, or server-scope differences. The numerical evidence supports materially different **workload per displayed percentage movement**. It does not by itself identify nominal subscription entitlement.','','## Files','','- `trajectory_envelopes.csv` — every exact-reset candidate envelope.','- `comparison_bootstrap_bands.csv` — point estimates and 90% clustered bands.','- `comparison_ratio_bands.svg` — visual band plot.']
 (OUT/'trajectory_findings.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
 man={'sources':{s:{'sha256':sha(IN/s),'bytes':(IN/s).stat().st_size} for s in SOURCES},'counts':{'intervals':len(rows),'trajectory_envelopes':len(env),'full_observed_envelopes':len(fulls),'comparison_bands':len(bands)},'outputs':[p.name for p in OUT.iterdir() if p.name!='manifest.json']}
 (OUT/'manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n');print(json.dumps(man['counts']))
if __name__=='__main__':main()
