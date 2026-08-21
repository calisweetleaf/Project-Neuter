#!/usr/bin/env python3
"""Pass 6: trace session fragments inside full observed displayed-percent spans."""
from __future__ import annotations
import csv, hashlib, json
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]; P4=ROOT/'outputs/forensic-pass4-20260821'; P5=ROOT/'outputs/forensic-pass5-trajectory-envelopes-20260821'; OUT=ROOT/'outputs/forensic-pass6-full-span-fragment-topology-20260821'
def h(p):
 d=hashlib.sha256();d.update(p.read_bytes());return d.hexdigest()
def csvout(p,rows):
 ks=sorted({k for r in rows for k in r})
 with p.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=ks);w.writeheader();w.writerows(rows)
def overlap(rows):
 pts=[]
 for r in rows:pts += [(r['start_epoch'],1),(r['end_epoch'],-1)]
 active=mx=pairs=0
 for _,d in sorted(pts,key=lambda x:(x[0],-x[1])):
  if d==1:pairs+=active;active+=1;mx=max(mx,active)
  else:active-=1
 return pairs,mx
def svg(p,by):
 w,left,top=1220,320,70; n=sum(len(x) for x in by.values());hh=top+28*n+100; allr=[r for x in by.values() for r in x];lo=min(r['start_epoch'] for r in allr);hi=max(r['end_epoch'] for r in allr);scale=lambda x:left+(w-left-40)*(x-lo)/(hi-lo)
 x=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{hh}"><style>text{{font-family:system-ui;font-size:11px;fill:#172033}}.t{{font-size:18px;font-weight:700}}.s{{font-size:10px}}</style><text x="20" y="28" class="t">Full observed-span exact-reset fragments — session overlap topology</text>']; y=top
 for reset,rs in sorted(by.items()):
  x.append(f'<text x="15" y="{y-6}">reset {reset:.0f}</text>');
  for r in sorted(rs,key=lambda z:z['start_epoch']):
   a=scale(r['start_epoch']);b=max(a+2,scale(r['end_epoch']));col='#dc2626' if r['is_full_observed_fragment'] else '#2563eb'
   x += [f'<text class="s" x="120" y="{y+10}">{r["session_id"][:8]} · {r["pct_min"]:.0f}→{r["pct_max"]:.0f}% · {r["tokens_per_pct"]:,.0f}/%</text>',f'<rect x="{a:.1f}" y="{y}" width="{b-a:.1f}" height="15" fill="{col}"/>'];y+=28
  y+=14
 x.append('</svg>');p.write_text(''.join(x),encoding='utf-8')
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 full=list(csv.DictReader((P4/'full_span_candidates.csv').open()))
 targets={float(x['reset_epoch']):x for x in full}
 rows=[json.loads(x) for x in (P4/'local_intervals.jsonl').read_text().splitlines()]
 groups=defaultdict(list)
 for r in rows:
  if r['reset_epoch'] in targets:groups[r['reset_epoch'],r['session_id']].append(r)
 frags=[]
 for (reset,sid),rs in groups.items():
  rs.sort(key=lambda x:x['from_ts']); tok=sum(x['tokens'] for x in rs);dp=sum(x['dpct'] for x in rs);t=targets[reset]
  # ISO timestamps remain in output; epoch is parsed from known UTC suffix.
  import datetime
  ep=lambda s:datetime.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
  frags.append({'reset_epoch':reset,'session_id':sid,'from_ts':rs[0]['from_ts'],'to_ts':rs[-1]['to_ts'],'start_epoch':ep(rs[0]['from_ts']),'end_epoch':ep(rs[-1]['to_ts']),'pct_min':min(x['pct_from'] for x in rs),'pct_max':max(x['pct_to'] for x in rs),'delta_pct':dp,'workload_tokens':tok,'tokens_per_pct':tok/dp if dp else None,'intervals':len(rs),'session_in_replay_run':any(x['session_in_replay_run'] for x in rs),'duplicate_event':any(x['duplicate_event'] for x in rs),'is_full_observed_fragment':sid==t['session_id']})
 by=defaultdict(list)
 for r in frags:by[r['reset_epoch']].append(r)
 summaries=[]
 for reset,rs in by.items():
  pairs,mx=overlap(rs); core=[r for r in rs if r['is_full_observed_fragment']][0]; others=[r for r in rs if not r['is_full_observed_fragment']]
  summaries.append({'reset_epoch':reset,'fragments':len(rs),'fragment_overlap_pairs':pairs,'fragment_max_concurrent':mx,'core_session_id':core['session_id'],'core_workload_tokens':core['workload_tokens'],'core_tokens_per_pct':core['tokens_per_pct'],'parallel_fragment_workload_tokens':sum(r['workload_tokens'] for r in others),'parallel_vs_core_workload_ratio':sum(r['workload_tokens'] for r in others)/core['workload_tokens'],'all_nonreplay_nonduplicate':not any(r['session_in_replay_run'] or r['duplicate_event'] for r in rs)})
 csvout(OUT/'fragment_traces.csv',frags);csvout(OUT/'full_span_topology_summary.csv',summaries);svg(OUT/'full_span_fragments.svg',by)
 md=['# Project Neuter — Pass 6 Full-Span Fragment Topology','', '## Question','', 'Pass 4 found three individual monotonic 0→100 displayed-percent fragments. Pass 5 showed that each exact reset envelope may include other session fragments. This pass traces those fragments directly to quantify the parallelism rather than treating an envelope aggregate as a subscription capacity.','','## Exact-reset fragment summaries','','| reset | fragments | overlap pairs | max concurrent | core 0→100 workload | parallel fragment workload | parallel/core | all non-replay/non-duplicate |','|---:|---:|---:|---:|---:|---:|---:|---|']
 for s in sorted(summaries,key=lambda x:x['reset_epoch']):md.append(f'| {s["reset_epoch"]:.0f} | {s["fragments"]} | {s["fragment_overlap_pairs"]} | {s["fragment_max_concurrent"]} | {s["core_workload_tokens"]:,.0f} | {s["parallel_fragment_workload_tokens"]:,.0f} | {s["parallel_vs_core_workload_ratio"]:.2f}× | {s["all_nonreplay_nonduplicate"]} |')
 md += ['','## What this establishes','','Each core 0→100 observation is a real measured local fragment. It is not enough to identify a unique global capacity: the same exact reset is concurrently observed across additional sessions, with substantial additional measured workload. This is direct topology evidence for why core-fragment workload, exact-reset envelope workload, and account entitlement must remain distinct columns. No replay/duplicate filter triggered on these fragments; the remaining issue is parallel observation/scope, not an absence of numerical work.','','## Files','','- `fragment_traces.csv` — every same-reset session fragment.','- `full_span_topology_summary.csv` — concurrency and parallel-workload measurements.','- `full_span_fragments.svg` — Gantt-like temporal trace.']
 (OUT/'full_span_fragment_findings.md').write_text('\n'.join(md)+'\n')
 sources={'pass4_intervals':P4/'local_intervals.jsonl','pass4_full_spans':P4/'full_span_candidates.csv','pass5_envelopes':P5/'trajectory_envelopes.csv'}
 man={'sources':{k:{'sha256':h(v),'bytes':v.stat().st_size} for k,v in sources.items()},'counts':{'target_resets':len(targets),'session_fragments':len(frags),'summaries':len(summaries)},'outputs':[p.name for p in OUT.iterdir() if p.name!='manifest.json']}
 (OUT/'manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n');print(json.dumps(man['counts']))
if __name__=='__main__':main()
