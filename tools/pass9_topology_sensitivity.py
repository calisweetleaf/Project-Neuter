#!/usr/bin/env python3
"""Project Neuter Pass 9: observed same-reset overlap sensitivity.

This is a retained-observation topology split.  'Isolated' means only that no
other-session local monotonic interval with the same exact reset overlaps this
interval's observed time span. It never means an account-wide or server-unique
trajectory.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,random,statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P4=ROOT/'outputs/forensic-pass4-20260821'
CONTAM={'inclusive':lambda r:True,'replay_removed':lambda r:not r['session_in_replay_run'],'duplicate_removed':lambda r:not r['duplicate_event'],'both_removed':lambda r:not r['session_in_replay_run'] and not r['duplicate_event']}
COMPS=[
 ('desktop oldest primary 299 → laptop old primary 300',('desktop','null/missing','null/missing','primary',299),('laptop','codex','prolite','primary',300),'near-window; identifiers/scope differ'),
 ('desktop oldest secondary 10079 → laptop old secondary 10080',('desktop','null/missing','null/missing','secondary',10079),('laptop','codex','prolite','secondary',10080),'near-week; identifiers/scope differ'),
 ('desktop oldest primary 299 → laptop new primary 10080',('desktop','null/missing','null/missing','primary',299),('laptop','codex','prolite','primary',10080),'pre/post topology; windows/identifiers differ'),
 ('desktop oldest secondary 10079 → laptop new primary 10080',('desktop','null/missing','null/missing','secondary',10079),('laptop','codex','prolite','primary',10080),'requested relation; role/scope equivalence unestablished'),]
def sha(p):
 d=hashlib.sha256();
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):d.update(b)
 return d.hexdigest()
def epoch(s):return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def load(p):
 with p.open() as f:
  for n,l in enumerate(f,1):
   try:yield json.loads(l)
   except Exception as e:raise SystemExit(f'FATAL {p}:{n}: {e}')
def write(p,rs):
 ks=sorted({k for r in rs for k in r})
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=ks);w.writeheader();w.writerows(rs)
def q(x,p):
 if not x:return None
 x=sorted(x);return x[round((len(x)-1)*p)]
def calc(rs):
 t=sum(r['tokens'] for r in rs);d=sum(r['dpct'] for r in rs);v=[r['tokens_per_pct'] for r in rs]
 return {'intervals':len(rs),'tokens':t,'delta_pct':d,'tokens_per_pct':t/d if d else None,'median_interval_tokens_per_pct':statistics.median(v) if v else None,'p10_interval_tokens_per_pct':q(v,.1),'p90_interval_tokens_per_pct':q(v,.9)}
def band(a,b,seed):
 def clusters(rs):
  x=defaultdict(lambda:[0.,0.])
  for r in rs:x[(r['session_id'],r['reset_epoch'])][0]+=r['tokens'];x[(r['session_id'],r['reset_epoch'])][1]+=r['dpct']
  return list(x.values())
 a,b=clusters(a),clusters(b)
 if not a or not b:return None,None,None,len(a),len(b)
 rng=random.Random(seed);v=[]
 for _ in range(1000):
  at=sum(rng.choice(a)[0] for _ in a);ad=sum(rng.choice(a)[1] for _ in a);bt=sum(rng.choice(b)[0] for _ in b);bd=sum(rng.choice(b)[1] for _ in b)
  if ad and bd:v.append((bt/bd)/(at/ad))
 return q(v,.05),q(v,.5),q(v,.95),len(a),len(b)
def svg(p,rs):
 rs=[r for r in rs if r['ratio'] is not None and r['p05_ratio'] is not None and r['p95_ratio'] is not None]
 w,left,top=1320,540,75;h=top+30*len(rs)+65;mx=max((r['p95_ratio'] or 0) for r in rs) or 1
 colors={'observed_isolated':'#059669','observed_overlapped':'#dc2626'};x=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><style>text{{font-family:system-ui;font-size:11px;fill:#172033}}.t{{font-size:18px;font-weight:700}}.s{{font-size:10px}}</style><text x="20" y="28" class="t">Old/new workload/% ratio — observed topology × contamination sensitivity</text><text x="20" y="48" class="s">Whisker = deterministic 90% session/reset-cluster band. Isolated means no retained cross-session same-reset interval overlap, not a unique server trajectory.</text>']
 for i,r in enumerate(rs):
  y=top+i*30;a=left+740*(r['p05_ratio'] or 0)/mx;b=left+740*(r['p95_ratio'] or 0)/mx;c=left+740*(r['ratio'] or 0)/mx;lab=f"{r['comparison'][:29]} | {r['topology_view']} | {r['contamination_view']}"
  x += [f'<text x="15" y="{y+10}" class="s">{lab}</text>',f'<line x1="{a:.1f}" y1="{y+6}" x2="{b:.1f}" y2="{y+6}" stroke="{colors[r["topology_view"]]}" stroke-width="3"/>',f'<circle cx="{c:.1f}" cy="{y+6}" r="4" fill="{colors[r["topology_view"]]}"/>',f'<text x="{b+7:.1f}" y="{y+10}">{r["ratio"]:.2f}× [{r["p05_ratio"]:.2f}–{r["p95_ratio"]:.2f}]</text>']
 x.append('</svg>');p.write_text(''.join(x))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',default=str(ROOT));ap.add_argument('--run-id',default='forensic-pass9-topology-sensitivity-20260821');a=ap.parse_args();root=Path(a.root).resolve();out=root/'outputs'/a.run_id;out.mkdir(parents=True,exist_ok=True)
 data=list(load(root/'outputs/forensic-pass4-20260821/local_intervals.jsonl'))
 # Group exactly as prior passes, then mark an interval if any *other session*
 # local interval overlaps positive time. Pair enumeration is an audit count;
 # no row is removed based on this topology flag.
 groups=defaultdict(list)
 for i,r in enumerate(data):
  r['_i']=i;r['_start']=epoch(r['from_ts']);r['_end']=epoch(r['to_ts']);r['_other_overlap_count']=0
  groups[tuple(r[k] for k in ('lane','limit_id','plan_type','role','window_minutes','reset_epoch'))].append(r)
 for rs in groups.values():
  rs.sort(key=lambda r:(r['_start'],r['_end'],r['session_id']))
  active=[]
  for cur in rs:
   active=[x for x in active if x['_end']>cur['_start']]
   for prior in active:
    if prior['session_id']!=cur['session_id']:
     prior['_other_overlap_count']+=1;cur['_other_overlap_count']+=1
   active.append(cur)
 for r in data:r['topology_view']='observed_overlapped' if r['_other_overlap_count'] else 'observed_isolated'
 audit=[]
 for r in data:audit.append({k:r[k] for k in ('lane','limit_id','plan_type','role','window_minutes','session_id','reset_epoch','from_ts','to_ts','tokens','dpct','tokens_per_pct','session_in_replay_run','duplicate_event','topology_view','_other_overlap_count')})
 write(out/'interval_topology_classification.csv',audit)
 by=defaultdict(list)
 for r in data:by[tuple(r[k] for k in ('lane','limit_id','plan_type','role','window_minutes'))].append(r)
 strata=[]
 for k,rs in sorted(by.items()):
  for topo in ('observed_isolated','observed_overlapped'):
   tr=[r for r in rs if r['topology_view']==topo]
   for name,pred in CONTAM.items():strata.append(dict(zip(('lane','limit_id','plan_type','role','window_minutes'),k),topology_view=topo,contamination_view=name,**calc([r for r in tr if pred(r)]),total_stratum_intervals=len(rs),topology_intervals=len(tr)))
 write(out/'topology_sensitivity_ladder.csv',strata)
 comp=[]
 for cn,ok,nk,bound in COMPS:
  for topo in ('observed_isolated','observed_overlapped'):
   for cv,pred in CONTAM.items():
    old=[r for r in by[ok] if r['topology_view']==topo and pred(r)];new=[r for r in by[nk] if r['topology_view']==topo and pred(r)];o=calc(old);n=calc(new);ratio=n['tokens_per_pct']/o['tokens_per_pct'] if o['tokens_per_pct'] and n['tokens_per_pct'] else None
    lo,mid,hi,oc,nc=band(old,new,int(hashlib.sha256((cn+topo+cv).encode()).hexdigest()[:16],16))
    comp.append({'comparison':cn,'boundary':bound,'topology_view':topo,'contamination_view':cv,'old_tokens_per_pct':o['tokens_per_pct'],'new_tokens_per_pct':n['tokens_per_pct'],'ratio':ratio,'p05_ratio':lo,'p50_ratio':mid,'p95_ratio':hi,'old_intervals':o['intervals'],'new_intervals':n['intervals'],'old_clusters':oc,'new_clusters':nc})
 write(out/'comparison_topology_sensitivity.csv',comp);svg(out/'comparison_topology_bands.svg',comp)
 req=[r for r in comp if r['comparison'].startswith('desktop oldest secondary') and r['comparison'].endswith('laptop new primary 10080')]
 md=['# Project Neuter — Pass 9 Observed Topology Sensitivity','','## Question','','Passes 6–7 show that sessions can overlap under one exact reset and can show either coherent or divergent displayed percentages. This pass quantifies the existing workload/% comparisons separately for locally **observed-isolated** and **observed-overlapped** intervals. An isolated interval only lacks a retained other-session interval overlap; it is not a unique server trajectory or capacity.','','## Requested old-secondary → new-primary relation','','| topology | contamination view | old tokens/% | new tokens/% | ratio | 90% cluster band | old/new intervals |','|---|---|---:|---:|---:|---|---:|']
 def fmtn(v):return f'{v:,.0f}' if v is not None else '—'
 for r in req:md.append(f"| {r['topology_view']} | {r['contamination_view']} | {fmtn(r['old_tokens_per_pct'])} | {fmtn(r['new_tokens_per_pct'])} | {(f'{r["ratio"]:.2f}×' if r['ratio'] is not None else '—')} | {(f'{r["p05_ratio"]:.2f}–{r["p95_ratio"]:.2f}×' if r['p05_ratio'] is not None else '—')} | {r['old_intervals']}/{r['new_intervals']} |")
 iso=sum(r['topology_view']=='observed_isolated' for r in data);over=len(data)-iso
 md+=['','## Reading boundary','',f'Of **{len(data):,}** Pass 4 local intervals, **{iso:,}** are observed-isolated and **{over:,}** have at least one retained cross-session same-exact-reset interval overlap. This is a real topology sensitivity split, not a filter policy. The same replay/duplicate conditions remain visible within each topology row.','','## Files','','- `interval_topology_classification.csv` — every local interval and its retained-overlap count.','- `topology_sensitivity_ladder.csv` — every stratum × topology × contamination view.','- `comparison_topology_sensitivity.csv` and `comparison_topology_bands.svg` — all comparisons and deterministic cluster bands.']
 (out/'topology_sensitivity_findings.md').write_text('\n'.join(md)+'\n')
 src={'pass4_intervals':root/'outputs/forensic-pass4-20260821/local_intervals.jsonl','pass8_ladder':root/'outputs/forensic-pass8-contamination-sensitivity-20260821/comparison_sensitivity_ladder.csv'};man={'sources':{k:{'sha256':sha(v),'bytes':v.stat().st_size} for k,v in src.items()},'counts':{'local_intervals':len(data),'observed_isolated':iso,'observed_overlapped':over,'strata_rows':len(strata),'comparison_rows':len(comp)},'outputs':sorted(x.name for x in out.iterdir() if x.name!='manifest.json')};(out/'manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n');print(json.dumps(man['counts']))
if __name__=='__main__':main()
