#!/usr/bin/env python3
"""Pass 10: measure whether reported reset timestamps are fixed or restamped."""
from __future__ import annotations
import argparse,csv,hashlib,json,statistics
from collections import defaultdict,Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC={'laptop':'outputs/laptop-20260820-221938/accounting_events.jsonl','desktop':'outputs/desktop-20260821-124639/accounting_events.jsonl'}
def sha(p):
 d=hashlib.sha256();
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):d.update(b)
 return d.hexdigest()
def label(x):return 'null/missing' if x is None else str(x)
def write(p,rs):
 ks=sorted({k for r in rs for k in r})
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=ks);w.writeheader();w.writerows(rs)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',default=str(ROOT));ap.add_argument('--run-id',default='forensic-pass10-reset-restamping-20260821');a=ap.parse_args();root=Path(a.root).resolve();out=root/'outputs'/a.run_id;out.mkdir(parents=True,exist_ok=True)
 data=[]
 for lane,rel in SRC.items():
  with (root/rel).open() as f:
   for n,l in enumerate(f,1):
    try:e=json.loads(l)
    except Exception as x:raise SystemExit(f'FATAL {rel}:{n}: {x}')
    for role in ('primary','secondary'):
     reset=e.get(role+'_reset');win=e.get(role+'_window');pct=e.get(role+'_pct')
     if reset is None or win is None or pct is None:continue
     data.append({'lane':lane,'limit_id':label(e.get('limit_id')),'plan_type':label(e.get('plan_type')),'role':role,'window_minutes':int(win),'session_id':e['session_id'],'ts_epoch':float(e['ts_epoch']),'reset_epoch':float(reset),'remaining_seconds':float(reset)-float(e['ts_epoch']),'pct':float(pct),'file':e['file'],'line':e['line']})
 # Dynamics are assessed only between retained consecutive observations of the
 # same session/stratum. eps=.01 captures millisecond serialization noise.
 grp=defaultdict(list)
 for r in data:grp[tuple(r[k] for k in ('lane','limit_id','plan_type','role','window_minutes','session_id'))].append(r)
 audit=[];by=defaultdict(list)
 for k,rs in grp.items():
  rs.sort(key=lambda r:(r['ts_epoch'],r['file'],r['line']))
  for x,y in zip(rs,rs[1:]):
   dt=y['ts_epoch']-x['ts_epoch'];dr=y['reset_epoch']-x['reset_epoch'];drem=y['remaining_seconds']-x['remaining_seconds']
   if abs(dr-dt)<=.01:mode='restamped_remaining_stable'
   elif abs(dr)<=.01:mode='fixed_reset'
   else:mode='other_transition'
   row={k:v for k,v in zip(('lane','limit_id','plan_type','role','window_minutes','session_id'),k)}|{'from_ts_epoch':x['ts_epoch'],'to_ts_epoch':y['ts_epoch'],'delta_observation_seconds':dt,'delta_reported_reset_seconds':dr,'delta_remaining_seconds':drem,'mode':mode,'from_remaining_seconds':x['remaining_seconds'],'to_remaining_seconds':y['remaining_seconds']}
   audit.append(row);by[k[:-1]].append(row)
 write(out/'reset_transition_audit.csv',audit)
 summary=[]
 for k,rs in sorted(by.items()):
  modes=Counter(r['mode'] for r in rs);absrem=[abs(r['delta_remaining_seconds']) for r in rs]
  summary.append(dict(zip(('lane','limit_id','plan_type','role','window_minutes'),k),transitions=len(rs),restamped_remaining_stable=modes['restamped_remaining_stable'],fixed_reset=modes['fixed_reset'],other_transition=modes['other_transition'],restamped_fraction=modes['restamped_remaining_stable']/len(rs) if rs else None,fixed_fraction=modes['fixed_reset']/len(rs) if rs else None,median_abs_remaining_change=statistics.median(absrem) if absrem else None,p90_abs_remaining_change=sorted(absrem)[round((len(absrem)-1)*.9)] if absrem else None))
 write(out/'reset_dynamics_summary.csv',summary)
 # High-value comparison rows only.
 high=[r for r in summary if (r['lane'],r['limit_id'],r['plan_type'],r['role'],r['window_minutes']) in {('desktop','null/missing','null/missing','primary',299),('desktop','null/missing','null/missing','secondary',10079),('laptop','codex','prolite','primary',300),('laptop','codex','prolite','primary',10080),('laptop','codex','prolite','secondary',10080)}]
 md=['# Project Neuter — Pass 10 Reported Reset Restamping Dynamics','','## Question','','Earlier passes used exact reported reset values as a conservative observation key. This pass asks whether the client reports a fixed reset epoch or repeatedly restamps a reset value as observations occur. It does not infer server behavior; it measures the serialized client field.','','## Consecutive same-session transitions','','A transition is **restamped/remaining-stable** when reported-reset change matches observation-time change within 0.01 seconds. It is **fixed-reset** when reported reset itself remains within 0.01 seconds. All remaining transitions are kept as `other_transition`.','','| lane | limit | plan | role/window | transitions | restamped stable | fixed reset | other | restamped % | fixed % | median |Δremaining| | p90 |Δremaining| |','|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for r in high:md.append(f"| {r['lane']} | {r['limit_id']} | {r['plan_type']} | {r['role']}/{r['window_minutes']}m | {r['transitions']:,} | {r['restamped_remaining_stable']:,} | {r['fixed_reset']:,} | {r['other_transition']:,} | {r['restamped_fraction']:.1%} | {r['fixed_fraction']:.1%} | {r['median_abs_remaining_change']:.3f} | {r['p90_abs_remaining_change']:.3f} |")
 md+=['','## What this changes','','A reported reset value that advances with the observation timestamp while remaining time is stable is not a fixed raw epoch suitable for unqualified trajectory identity. It is evidence of client-field restamping or recomputation. This does not erase previous local interval measurements; it narrows their reset-key interpretation. Future clustering must use measured remaining-time dynamics and report any grouping as sensitivity, rather than calling raw reset-value equality or inequality server identity.','','## Files','','- `reset_transition_audit.csv` — every consecutive same-session derived-ledger reset transition.','- `reset_dynamics_summary.csv` — all observed strata.']
 (out/'reset_restamping_findings.md').write_text('\n'.join(md)+'\n')
 man={'sources':{k:{'sha256':sha(root/v),'bytes':(root/v).stat().st_size} for k,v in SRC.items()},'counts':{'role_observations':len(data),'same_session_transitions':len(audit),'strata':len(summary)},'outputs':sorted(p.name for p in out.iterdir() if p.name!='manifest.json')};(out/'manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n');print(json.dumps(man['counts']))
if __name__=='__main__':main()
