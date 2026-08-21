#!/usr/bin/env python3
"""Project Neuter Pass 8: four-view replay/duplicate sensitivity ladder."""
from __future__ import annotations
import argparse,csv,hashlib,json,random,statistics
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P4=ROOT/'outputs/forensic-pass4-20260821'
VIEWS={
 'inclusive':lambda r:True,
 'replay_removed':lambda r:not r['session_in_replay_run'],
 'duplicate_removed':lambda r:not r['duplicate_event'],
 'both_removed':lambda r:not r['session_in_replay_run'] and not r['duplicate_event'],
}
COMPARISONS=[
 ('desktop oldest primary 299 → laptop old primary 300',('desktop','null/missing','null/missing','primary',299),('laptop','codex','prolite','primary',300),'near-window; identifiers/scope differ'),
 ('desktop oldest secondary 10079 → laptop old secondary 10080',('desktop','null/missing','null/missing','secondary',10079),('laptop','codex','prolite','secondary',10080),'near-week; identifiers/scope differ'),
 ('desktop oldest primary 299 → laptop new primary 10080',('desktop','null/missing','null/missing','primary',299),('laptop','codex','prolite','primary',10080),'pre/post topology; windows/identifiers differ'),
 ('desktop oldest secondary 10079 → laptop new primary 10080',('desktop','null/missing','null/missing','secondary',10079),('laptop','codex','prolite','primary',10080),'requested relation; role/scope equivalence unestablished'),
]
def sha(p):
 d=hashlib.sha256();
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):d.update(b)
 return d.hexdigest()
def rows(path):
 with path.open() as f:
  for n,l in enumerate(f,1):
   try:yield json.loads(l)
   except Exception as e:raise SystemExit(f'FATAL {path}:{n}: {e}')
def writecsv(p,rs):
 ks=sorted({k for r in rs for k in r})
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=ks);w.writeheader();w.writerows(rs)
def q(xs,p):
 if not xs:return None
 xs=sorted(xs);return xs[round((len(xs)-1)*p)]
def calc(rs):
 t=sum(r['tokens'] for r in rs);d=sum(r['dpct'] for r in rs)
 return {'intervals':len(rs),'tokens':t,'delta_pct':d,'tokens_per_pct':t/d if d else None,'x100_diagnostic':t/d*100 if d else None,'median_interval_tokens_per_pct':statistics.median([r['tokens_per_pct'] for r in rs]) if rs else None,'p10_interval_tokens_per_pct':q([r['tokens_per_pct'] for r in rs],.1),'p90_interval_tokens_per_pct':q([r['tokens_per_pct'] for r in rs],.9)}
def band(old,new,seed):
 # Bootstrap candidate session/reset fragments, not adjacent rows.
 def cs(rs):
  d=defaultdict(lambda:[0.,0.])
  for r in rs:
   x=d[(r['session_id'],r['reset_epoch'])];x[0]+=r['tokens'];x[1]+=r['dpct']
  return list(d.values())
 a,b=cs(old),cs(new)
 if not a or not b:return None,None,None,len(a),len(b)
 rng=random.Random(seed);out=[]
 for _ in range(1000):
  at=sum(rng.choice(a)[0] for _ in a);ad=sum(rng.choice(a)[1] for _ in a)
  bt=sum(rng.choice(b)[0] for _ in b);bd=sum(rng.choice(b)[1] for _ in b)
  if ad and bd:out.append((bt/bd)/(at/ad))
 return q(out,.05),q(out,.5),q(out,.95),len(a),len(b)
def svg(p,rs):
 w,left,top=1300,520,75;h=top+34*len(rs)+65;mx=max((r['p95_ratio'] or 0) for r in rs) or 1
 x=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><style>text{{font-family:system-ui;font-size:11px;fill:#172033}}.t{{font-size:18px;font-weight:700}}.s{{font-size:10px}}</style><text x="20" y="28" class="t">Old/new workload-per-displayed-percent ratio — four contamination views</text><text x="20" y="48" class="s">Point = aggregate local interval ratio; whisker = 90% cluster bootstrap band. Not entitlement or scope equivalence.</text>']
 colors={'inclusive':'#2563eb','replay_removed':'#7c3aed','duplicate_removed':'#b45309','both_removed':'#dc2626'}
 for i,r in enumerate(rs):
  y=top+i*34;lab=f"{r['comparison'][:38]} | {r['view']}";a=left+720*(r['p05_ratio'] or 0)/mx;b=left+720*(r['p95_ratio'] or 0)/mx;c=left+720*(r['ratio'] or 0)/mx
  x+= [f'<text x="15" y="{y+11}" class="s">{lab}</text>',f'<line x1="{a:.1f}" y1="{y+7}" x2="{b:.1f}" y2="{y+7}" stroke="{colors[r["view"]]}" stroke-width="3"/>',f'<circle cx="{c:.1f}" cy="{y+7}" r="4" fill="{colors[r["view"]]}"/>',f'<text x="{b+8:.1f}" y="{y+11}">{r["ratio"]:.2f}× [{r["p05_ratio"]:.2f}–{r["p95_ratio"]:.2f}]</text>']
 x.append('</svg>');p.write_text(''.join(x))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',default=str(ROOT));ap.add_argument('--run-id',default='forensic-pass8-contamination-sensitivity-20260821');a=ap.parse_args();root=Path(a.root).resolve();out=root/'outputs'/a.run_id;out.mkdir(parents=True,exist_ok=True)
 data=list(rows(root/'outputs/forensic-pass4-20260821/local_intervals.jsonl'))
 # Audit classification preserves every interval and class without deleting it.
 audit=[]
 for r in data:audit.append({**{k:r[k] for k in ('lane','limit_id','plan_type','role','window_minutes','session_id','reset_epoch','tokens','dpct','tokens_per_pct','session_in_replay_run','duplicate_event')},'contamination_class':'both' if r['session_in_replay_run'] and r['duplicate_event'] else 'replay_only' if r['session_in_replay_run'] else 'duplicate_only' if r['duplicate_event'] else 'neither'})
 writecsv(out/'interval_contamination_classification.csv',audit)
 by=defaultdict(list)
 for r in data:by[tuple(r[k] for k in ('lane','limit_id','plan_type','role','window_minutes'))].append(r)
 strata=[]
 for key,rs in sorted(by.items()):
  for name,pred in VIEWS.items():strata.append(dict(zip(('lane','limit_id','plan_type','role','window_minutes'),key),view=name,**calc([r for r in rs if pred(r)]),replay_exposed_intervals=sum(r['session_in_replay_run'] for r in rs),duplicate_exposed_intervals=sum(r['duplicate_event'] for r in rs)))
 writecsv(out/'strata_sensitivity_ladder.csv',strata)
 comp=[]
 for cname,ok,nk,boundary in COMPARISONS:
  for view,pred in VIEWS.items():
   old=[r for r in by[ok] if pred(r)];new=[r for r in by[nk] if pred(r)];o=calc(old);n=calc(new);ratio=(n['tokens_per_pct']/o['tokens_per_pct']) if o['tokens_per_pct'] and n['tokens_per_pct'] else None
   seed=int(hashlib.sha256((cname+'|'+view).encode()).hexdigest()[:16],16);lo,mid,hi,oc,nc=band(old,new,seed)
   comp.append({'comparison':cname,'boundary':boundary,'view':view,'old_tokens_per_pct':o['tokens_per_pct'],'new_tokens_per_pct':n['tokens_per_pct'],'ratio':ratio,'p05_ratio':lo,'p50_ratio':mid,'p95_ratio':hi,'old_intervals':o['intervals'],'new_intervals':n['intervals'],'old_clusters':oc,'new_clusters':nc})
 writecsv(out/'comparison_sensitivity_ladder.csv',comp);svg(out/'comparison_sensitivity_bands.svg',comp)
 md=['# Project Neuter — Pass 8 Contamination Sensitivity Ladder','','## What this adds','','Pass 4 published an inclusive view and a combined replay/duplicate-filtered view. This pass decomposes that binary sensitivity into four visible calculations: **inclusive**, **replay-run sessions removed only**, **exact duplicate events removed only**, and **both conditions removed**. No view is declared privileged or clean. All values remain workload per locally observed displayed-percent movement, not quota capacity.','','## Old/new ratios with 90% session/reset-cluster bands','','| comparison | view | old tokens/% | new tokens/% | ratio | 90% band | old/new intervals | old/new clusters |','|---|---|---:|---:|---:|---|---:|---:|']
 for r in comp:md.append(f"| {r['comparison']} | {r['view']} | {r['old_tokens_per_pct'] or 0:,.0f} | {r['new_tokens_per_pct'] or 0:,.0f} | {r['ratio'] or 0:.2f}× | {(f'{r["p05_ratio"]:.2f}–{r["p95_ratio"]:.2f}×' if r['p05_ratio'] is not None else '—')} | {r['old_intervals']}/{r['new_intervals']} | {r['old_clusters']}/{r['new_clusters']} |")
 req=[r for r in comp if r['comparison'].startswith('desktop oldest secondary') and r['comparison'].endswith('laptop new primary 10080')]
 md+=['','## Requested desktop-old secondary → laptop-new primary relation','','The four numbers below are the answer under each named contamination view. Their spread is itself a measurement of sensitivity, not uncertainty to be hidden.','']
 for r in req:md.append(f"- **{r['view']}:** {r['old_tokens_per_pct']:,.0f} → {r['new_tokens_per_pct']:,.0f} tokens/% = **{r['ratio']:.2f}×**; 90% cluster band {r['p05_ratio']:.2f}–{r['p95_ratio']:.2f}×; {r['old_intervals']}/{r['new_intervals']} intervals.")
 md+=['','## Interpretation boundary','','Removing replay-run exposure drives most of the ladder movement where laptop rows are heavily replay-exposed; removing only exact duplicate events measures a different, narrower signal. The ladder quantifies filter dependence without adopting any filter as truth. It cannot establish that the two roles, windows, plans, or server-side scopes are equivalent, and therefore cannot translate any ratio into a subscription entitlement change.','','## Files','','- `interval_contamination_classification.csv` — every Pass 4 local interval with neither/replay-only/duplicate-only/both class.','- `strata_sensitivity_ladder.csv` — all observed strata under all four views.','- `comparison_sensitivity_ladder.csv` + `comparison_sensitivity_bands.svg` — old/new comparisons and deterministic 1,000-resample cluster bands.']
 (out/'contamination_sensitivity_findings.md').write_text('\n'.join(md)+'\n')
 sources={'pass4_intervals':root/'outputs/forensic-pass4-20260821/local_intervals.jsonl','pass4_comparisons':root/'outputs/forensic-pass4-20260821/cross_regime_comparisons.csv','pass5_envelopes':root/'outputs/forensic-pass5-trajectory-envelopes-20260821/trajectory_envelopes.csv'}
 man={'sources':{k:{'sha256':sha(p),'bytes':p.stat().st_size} for k,p in sources.items()},'counts':{'local_intervals':len(data),'strata_rows':len(strata),'comparison_rows':len(comp)},'outputs':sorted(p.name for p in out.iterdir() if p.name!='manifest.json')};(out/'manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n');print(json.dumps(man['counts']))
if __name__=='__main__':main()
