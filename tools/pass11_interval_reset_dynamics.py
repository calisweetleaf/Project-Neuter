#!/usr/bin/env python3
"""Pass 11: attach measured reset-field dynamics to existing local intervals."""
from __future__ import annotations
import argparse,csv,hashlib,json,random,statistics
from bisect import bisect_left,bisect_right
from collections import defaultdict,Counter
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 d=hashlib.sha256();
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):d.update(b)
 return d.hexdigest()
def epoch(s):return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def rjson(p):
 with p.open() as f:
  for n,l in enumerate(f,1):
   try:yield json.loads(l)
   except Exception as e:raise SystemExit(f'FATAL {p}:{n}: {e}')
def write(p,rs):
 ks=sorted({k for r in rs for k in r})
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=ks);w.writeheader();w.writerows(rs)
def q(a,p):
 if not a:return None
 a=sorted(a);return a[round((len(a)-1)*p)]
def calc(rs):
 t=sum(r['tokens'] for r in rs);d=sum(r['dpct'] for r in rs)
 return {'intervals':len(rs),'tokens':t,'delta_pct':d,'tokens_per_pct':t/d if d else None}
def band(a,b,key):
 def c(rs):
  d=defaultdict(lambda:[0.,0.])
  for r in rs:d[(r['session_id'],r['reset_epoch'])][0]+=r['tokens'];d[(r['session_id'],r['reset_epoch'])][1]+=r['dpct']
  return list(d.values())
 a,b=c(a),c(b)
 if not a or not b:return None,None,None,len(a),len(b)
 rng=random.Random(int(hashlib.sha256(key.encode()).hexdigest()[:16],16));v=[]
 for _ in range(1000):
  x=sum(rng.choice(a)[0] for _ in a)/sum(rng.choice(a)[1] for _ in a)
  y=sum(rng.choice(b)[0] for _ in b)/sum(rng.choice(b)[1] for _ in b)
  v.append(y/x)
 return q(v,.05),q(v,.5),q(v,.95),len(a),len(b)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',default=str(ROOT));ap.add_argument('--run-id',default='forensic-pass11-interval-reset-dynamics-20260821');a=ap.parse_args();root=Path(a.root).resolve();out=root/'outputs'/a.run_id;out.mkdir(parents=True,exist_ok=True)
 ints=list(rjson(root/'outputs/forensic-pass4-20260821/local_intervals.jsonl'))
 aud=list(csv.DictReader((root/'outputs/forensic-pass10-reset-restamping-20260821/reset_transition_audit.csv').open()))
 by=defaultdict(list)
 for x in aud:by[tuple(x[k] for k in ('lane','limit_id','plan_type','role','window_minutes','session_id'))].append(x)
 for x in by.values():x.sort(key=lambda z:float(z['from_ts_epoch']))
 annotated=[]
 for r in ints:
  k=tuple(str(r[x]) for x in ('lane','limit_id','plan_type','role','window_minutes','session_id')); lo,hi=epoch(r['from_ts']),epoch(r['to_ts']); xs=by.get(k,[]); modes=[x['mode'] for x in xs if float(x['from_ts_epoch'])>=lo and float(x['to_ts_epoch'])<=hi]
  ms=set(modes)
  if not modes:clazz='no_internal_transition'
  elif ms=={'fixed_reset'}:clazz='fixed_only'
  elif ms=={'restamped_remaining_stable'}:clazz='restamped_only'
  else:clazz='mixed_or_other'
  annotated.append({**r,'reset_dynamics_class':clazz,'internal_transitions':len(modes),'fixed_transitions':modes.count('fixed_reset'),'restamped_transitions':modes.count('restamped_remaining_stable'),'other_transitions':modes.count('other_transition')})
 write(out/'interval_reset_dynamics_classification.csv',annotated)
 key=lambda r:tuple(r[x] for x in ('lane','limit_id','plan_type','role','window_minutes'))
 strata=[]
 for sk in sorted(set(map(key,annotated))):
  for dc in ('fixed_only','restamped_only','mixed_or_other','no_internal_transition'):
   rs=[r for r in annotated if key(r)==sk and r['reset_dynamics_class']==dc]
   for cv,pred in [('inclusive',lambda r:True),('both_removed',lambda r:not r['session_in_replay_run'] and not r['duplicate_event'])]:
    strata.append(dict(zip(('lane','limit_id','plan_type','role','window_minutes'),sk),reset_dynamics_class=dc,contamination_view=cv,**calc([r for r in rs if pred(r)])))
 write(out/'dynamics_sensitivity_ladder.csv',strata)
 old=('desktop','null/missing','null/missing','secondary',10079);new=('laptop','codex','prolite','primary',10080);cmp=[]
 for dc in ('fixed_only','restamped_only','mixed_or_other','no_internal_transition'):
  for cv,pred in [('inclusive',lambda r:True),('both_removed',lambda r:not r['session_in_replay_run'] and not r['duplicate_event'])]:
   arows=[r for r in annotated if key(r)==old and r['reset_dynamics_class']==dc and pred(r)];brows=[r for r in annotated if key(r)==new and r['reset_dynamics_class']==dc and pred(r)];aa,bb=calc(arows),calc(brows);ratio=bb['tokens_per_pct']/aa['tokens_per_pct'] if aa['tokens_per_pct'] and bb['tokens_per_pct'] else None;lo,mid,hi,ac,bc=band(arows,brows,dc+cv);cmp.append({'reset_dynamics_class':dc,'contamination_view':cv,'old_tokens_per_pct':aa['tokens_per_pct'],'new_tokens_per_pct':bb['tokens_per_pct'],'ratio':ratio,'p05_ratio':lo,'p95_ratio':hi,'old_intervals':aa['intervals'],'new_intervals':bb['intervals'],'old_clusters':ac,'new_clusters':bc})
 write(out/'requested_relation_dynamics_sensitivity.csv',cmp)
 md=['# Project Neuter — Pass 11 Interval Reset-Dynamics Sensitivity','','## Scope','','Pass 10 showed that raw reset values can be fixed or restamped. This pass **does not rebuild or replace** Pass 4 local intervals. It attaches the directly observed consecutive-transition dynamics inside each existing interval, then splits the existing old-secondary → new-primary comparison by evidence class. A class describes the retained transitions inside an interval; it does not prove server counter identity.','','## Requested relation','','| dynamics evidence | contamination | old tokens/% | new tokens/% | ratio | 90% cluster band | old/new intervals |','|---|---|---:|---:|---:|---|---:|']
 def f(v):return f'{v:,.0f}' if v is not None else '—'
 for r in cmp:md.append(f"| {r['reset_dynamics_class']} | {r['contamination_view']} | {f(r['old_tokens_per_pct'])} | {f(r['new_tokens_per_pct'])} | {(f'{r["ratio"]:.2f}×' if r['ratio'] else '—')} | {(f'{r["p05_ratio"]:.2f}–{r["p95_ratio"]:.2f}×' if r['p05_ratio'] else '—')} | {r['old_intervals']}/{r['new_intervals']} |")
 counts=Counter(r['reset_dynamics_class'] for r in annotated);md+=['','## Boundary','',f"Interval evidence classes: {dict(sorted(counts.items()))}. This pass makes reset dynamics visible alongside prior numerical results; it does not retroactively bless the raw-reset partition or create a new trajectory merge rule.",'','## Files','','- `interval_reset_dynamics_classification.csv` — every existing local interval plus its contained reset transition evidence.','- `dynamics_sensitivity_ladder.csv` — stratum measurements for four dynamics classes and inclusive/both-removed views.','- `requested_relation_dynamics_sensitivity.csv` — the requested comparison with deterministic cluster bands.']
 (out/'interval_reset_dynamics_findings.md').write_text('\n'.join(md)+'\n')
 src={'pass4_intervals':root/'outputs/forensic-pass4-20260821/local_intervals.jsonl','pass10_audit':root/'outputs/forensic-pass10-reset-restamping-20260821/reset_transition_audit.csv'};man={'sources':{k:{'sha256':sha(v),'bytes':v.stat().st_size} for k,v in src.items()},'counts':{'intervals':len(annotated),'classes':dict(counts),'strata_rows':len(strata),'requested_rows':len(cmp)},'outputs':sorted(p.name for p in out.iterdir() if p.name!='manifest.json')};(out/'manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n');print(json.dumps(man['counts']))
if __name__=='__main__':main()
