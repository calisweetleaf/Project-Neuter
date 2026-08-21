#!/usr/bin/env python3
"""Pass 12: raw-reset-independent session/nominal continuity sensitivity."""
from __future__ import annotations
import argparse,csv,hashlib,json,random,statistics
from collections import defaultdict,Counter
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC={'laptop':'outputs/laptop-20260820-221938/accounting_events.jsonl','desktop':'outputs/desktop-20260821-124639/accounting_events.jsonl','laptop_replay':'outputs/laptop-replay-runs-20260821/replay_runs.jsonl','desktop_replay':'outputs/desktop-replay-runs-20260821/replay_runs.jsonl'}
def sha(p):
 d=hashlib.sha256();
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):d.update(b)
 return d.hexdigest()
def label(v):return 'null/missing' if v is None else str(v)
def read(p):
 with p.open() as f:
  for n,l in enumerate(f,1):
   try:yield n,json.loads(l)
   except Exception as e:raise SystemExit(f'FATAL {p}:{n}: {e}')
def replay(p):
 s=set()
 for _,r in read(p):s|={r['left_session_id'],r['right_session_id']}
 return s
def write(p,rs):
 ks=sorted({k for r in rs for k in r})
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=ks);w.writeheader();w.writerows(rs)
def q(a,p):
 if not a:return None
 a=sorted(a);return a[round((len(a)-1)*p)]
def stat(rs):
 t=sum(x['tokens'] for x in rs);d=sum(x['dpct'] for x in rs)
 return {'intervals':len(rs),'tokens':t,'delta_pct':d,'tokens_per_pct':t/d if d else None,'p10':q([x['tokens_per_pct'] for x in rs],.1),'p90':q([x['tokens_per_pct'] for x in rs],.9)}
def band(a,b,key):
 def c(x):
  d=defaultdict(lambda:[0.,0.])
  for r in x:d[r['session_id']][0]+=r['tokens'];d[r['session_id']][1]+=r['dpct']
  return list(d.values())
 a,b=c(a),c(b)
 if not a or not b:return None,None,None,len(a),len(b)
 rng=random.Random(int(hashlib.sha256(key.encode()).hexdigest()[:16],16));z=[]
 for _ in range(1000):
  x=sum(rng.choice(a)[0] for _ in a)/sum(rng.choice(a)[1] for _ in a);y=sum(rng.choice(b)[0] for _ in b)/sum(rng.choice(b)[1] for _ in b);z.append(y/x)
 return q(z,.05),q(z,.5),q(z,.95),len(a),len(b)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',default=str(ROOT));ap.add_argument('--run-id',default='forensic-pass12-session-continuity-20260821');a=ap.parse_args();root=Path(a.root).resolve();out=root/'outputs'/a.run_id;out.mkdir(parents=True,exist_ok=True)
 rep={'laptop':replay(root/SRC['laptop_replay']),'desktop':replay(root/SRC['desktop_replay'])};ev=[]
 for lane,k in [('laptop','laptop'),('desktop','desktop')]:
  for _,e in read(root/SRC[k]):
   for role in ('primary','secondary'):
    pct=e.get(role+'_pct');win=e.get(role+'_window')
    if pct is None or win is None:continue
    ev.append({'lane':lane,'session_id':e['session_id'],'ts':float(e['ts_epoch']),'limit_id':label(e.get('limit_id')),'plan_type':label(e.get('plan_type')),'role':role,'window_minutes':int(win),'pct':float(pct),'tokens':float((e.get('last_usage')or{}).get('total_tokens')or 0),'file':e['file'],'line':e['line'],'replay':e['session_id'] in rep[lane]})
 sig=Counter((r['file'],r['ts'],r['tokens'],r['pct'],r['role']) for r in ev)
 for r in ev:r['duplicate']=sig[(r['file'],r['ts'],r['tokens'],r['pct'],r['role'])]>1
 g=defaultdict(list)
 for r in ev:g[tuple(r[k] for k in ('lane','session_id','limit_id','plan_type','role','window_minutes'))].append(r)
 ints=[];reject=[]
 for k,rs in g.items():
  rs.sort(key=lambda r:(r['ts'],r['file'],r['line']));start=prev=rs[0];acc=start['tokens'];dup=start['duplicate']
  for cur in rs[1:]:
   dup|=cur['duplicate']
   if cur['pct']<prev['pct']:
    reject.append({'kind':'pct_decrease_break','lane':cur['lane'],'session_id':cur['session_id'],'role':cur['role'],'from_pct':prev['pct'],'to_pct':cur['pct'],'ts':cur['ts']});start=prev=cur;acc=cur['tokens'];dup=cur['duplicate'];continue
   if cur['pct']==prev['pct']:acc+=cur['tokens'];prev=cur;continue
   dp=cur['pct']-start['pct'];tok=acc+cur['tokens']
   if tok>0:ints.append({'lane':cur['lane'],'session_id':cur['session_id'],'limit_id':cur['limit_id'],'plan_type':cur['plan_type'],'role':cur['role'],'window_minutes':cur['window_minutes'],'from_ts':start['ts'],'to_ts':cur['ts'],'pct_from':start['pct'],'pct_to':cur['pct'],'dpct':dp,'tokens':tok,'tokens_per_pct':tok/dp,'session_in_replay_run':cur['replay'],'duplicate_event':dup})
   start=prev=cur;acc=0;dup=False
 write(out/'session_continuity_intervals.csv',ints);write(out/'continuity_rejections.csv',reject)
 key=lambda r:tuple(r[x] for x in ('lane','limit_id','plan_type','role','window_minutes'));by=defaultdict(list)
 for r in ints:by[key(r)].append(r)
 ladd=[]
 for k,rs in sorted(by.items()):
  for v,p in [('inclusive',lambda r:True),('both_removed',lambda r:not r['session_in_replay_run'] and not r['duplicate_event'])]:ladd.append(dict(zip(('lane','limit_id','plan_type','role','window_minutes'),k),view=v,**stat([r for r in rs if p(r)])))
 write(out/'continuity_strata_ladder.csv',ladd)
 old=('desktop','null/missing','null/missing','secondary',10079);new=('laptop','codex','prolite','primary',10080);cmp=[]
 for v,p in [('inclusive',lambda r:True),('both_removed',lambda r:not r['session_in_replay_run'] and not r['duplicate_event'])]:
  x=[r for r in by[old] if p(r)];y=[r for r in by[new] if p(r)];xx,yy=stat(x),stat(y);ratio=yy['tokens_per_pct']/xx['tokens_per_pct'] if xx['tokens_per_pct'] and yy['tokens_per_pct'] else None;lo,mid,hi,xc,yc=band(x,y,v);cmp.append({'view':v,'old_tokens_per_pct':xx['tokens_per_pct'],'new_tokens_per_pct':yy['tokens_per_pct'],'ratio':ratio,'p05_ratio':lo,'p95_ratio':hi,'old_intervals':xx['intervals'],'new_intervals':yy['intervals'],'old_sessions':xc,'new_sessions':yc})
 write(out/'requested_relation_continuity.csv',cmp)
 md=['# Project Neuter — Pass 12 Session-Nominal Continuity Sensitivity','','## Method','','This pass reconstructs local monotonic displayed-percent intervals **within one retained session and nominal stratum without using raw reset epoch as a partition key**. It breaks on visible percentage decreases, preserves those breaks, and reports inclusive plus the existing replay/duplicate-both-removed sensitivity. It can bridge an unobserved reset if no percentage decrease was retained, so it is explicitly a continuity sensitivity, not a trajectory/capacity estimator.','','## Requested old-secondary → new-primary relation','','| view | old tokens/% | new tokens/% | ratio | 90% session-cluster band | old/new intervals | old/new sessions |','|---|---:|---:|---:|---|---:|---:|']
 for r in cmp:md.append(f"| {r['view']} | {r['old_tokens_per_pct']:,.0f} | {r['new_tokens_per_pct']:,.0f} | {r['ratio']:.2f}× | {r['p05_ratio']:.2f}–{r['p95_ratio']:.2f}× | {r['old_intervals']}/{r['new_intervals']} | {r['old_sessions']}/{r['new_sessions']} |")
 md+=['','## Boundary','','This is the raw-reset-independent companion to Pass 4, not a replacement. Agreement or disagreement with reset-keyed values is measured sensitivity evidence. It does not identify a server counter or entitlement.','','## Files','','- `session_continuity_intervals.csv` — all locally monotonic session/nominal intervals without reset partition.','- `continuity_rejections.csv` — every retained percent-decrease break.','- `continuity_strata_ladder.csv`, `requested_relation_continuity.csv` — machine-readable results.']
 (out/'session_continuity_findings.md').write_text('\n'.join(md)+'\n')
 src={k:root/v for k,v in SRC.items()};man={'sources':{k:{'sha256':sha(v),'bytes':v.stat().st_size} for k,v in src.items()},'counts':{'role_observations':len(ev),'continuity_intervals':len(ints),'decrease_breaks':len(reject),'comparison_rows':len(cmp)},'outputs':sorted(x.name for x in out.iterdir() if x.name!='manifest.json')};(out/'manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n');print(json.dumps(man['counts']))
if __name__=='__main__':main()
