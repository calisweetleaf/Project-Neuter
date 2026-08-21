#!/usr/bin/env python3
"""Pass 14: derived-ledger field inventory and active-tool cross-reference."""
from __future__ import annotations
import argparse,csv,hashlib,json,re
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LEDGERS={'laptop':'outputs/laptop-20260820-221938/accounting_events.jsonl','desktop':'outputs/desktop-20260821-124639/accounting_events.jsonl'}
TOOLS=['codex_forensics.py','pass4_forensic_findings.py','pass5_trajectory_envelopes.py','pass6_full_span_fragment_topology.py','pass7_cross_session_coherence.py','pass8_contamination_sensitivity.py','pass9_topology_sensitivity.py','pass10_reset_restamping.py','pass11_interval_reset_dynamics.py','pass12_session_continuity.py','pass13_consolidate_findings.py']
def h(p):
 d=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):d.update(b)
 return d.hexdigest()
def flat(x,p=''):
 if isinstance(x,dict):
  for k,v in x.items():yield from flat(v,f'{p}.{k}' if p else k)
 else:yield p,x
def write(p,rows):
 ks=sorted({k for r in rows for k in r})
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=ks);w.writeheader();w.writerows(rows)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',default=str(ROOT));ap.add_argument('--run-id',default='forensic-pass14-field-coverage-20260821');a=ap.parse_args();root=Path(a.root).resolve();out=root/'outputs'/a.run_id;out.mkdir(parents=True,exist_ok=True)
 stats=defaultdict(lambda:Counter());total=Counter()
 for lane,rel in LEDGERS.items():
  with (root/rel).open() as f:
   for n,l in enumerate(f,1):
    try:r=json.loads(l)
    except Exception as e:raise SystemExit(f'FATAL {rel}:{n}: {e}')
    total[lane]+=1
    for k,v in flat(r):
     q=stats[(lane,k)];q['present']+=1;q['null']+=v is None;q[f'type:{type(v).__name__}']+=1
 # source-reference crossref is lexical and labeled as such; it establishes
 # field touchpoints, not semantic adequacy.
 sources={name:(root/'tools'/name).read_text() for name in TOOLS}
 rows=[];gaps=[]
 for (lane,k),q in sorted(stats.items()):
  token=k.split('.')[-1]
  refs=[name for name,text in sources.items() if re.search(rf"['\"]{re.escape(token)}['\"]",text)]
  row={'lane':lane,'field':k,'events':total[lane],'present':q['present'],'missing':total[lane]-q['present'],'null':q['null'],'types':';'.join(x[5:] for x in q if x.startswith('type:')),'lexically_referenced_by':';'.join(refs) or 'none'};rows.append(row)
  if not refs:gaps.append(row)
 write(out/'ledger_field_inventory.csv',rows);write(out/'lexical_analysis_gaps.csv',gaps)
 trows=[]
 for name,text in sources.items():
  hits=[]
  for r in rows:
   token=r['field'].split('.')[-1]
   if re.search(rf"['\"]{re.escape(token)}['\"]",text):hits.append(r['field'])
  trows.append({'tool':name,'ledger_fields_lexically_referenced':';'.join(sorted(set(hits))),'field_count':len(set(hits))})
 write(out/'tool_field_cross_reference.csv',trows)
 md=['# Project Neuter — Pass 14 Derived-Ledger Field Coverage','','## Scope','','This is a deterministic **coverage inventory**, not an analytical finding about quota semantics. It inventories every flattened field present in the two derived Pass 1 accounting ledgers and cross-references field-token use in active scripts. Lexical reference proves a tool touches a named field; it does not prove semantic adequacy.','','## Result','','| lane | derived ledger events | flattened field paths | fields with no active-tool lexical reference |','|---|---:|---:|---:|']
 for lane in sorted(total):md.append(f'| {lane} | {total[lane]:,} | {sum(r["lane"]==lane for r in rows)} | {sum(r["lane"]==lane for r in gaps)} |')
 md+=['','## Remaining internal analysis surfaces','','The inventory separates actual remaining field-level questions from presentation work. Fields with no lexical reference are candidates for scripted measurement; they are not automatically relevant to quota semantics. Before any final analytical visual layer, inspect `lexical_analysis_gaps.csv` and choose only fields that can discriminate an unresolved question.','','## Files','','- `ledger_field_inventory.csv` — completeness/null/type inventory plus tool touchpoints.','- `tool_field_cross_reference.csv` — active script × ledger-field lexical cross-reference.','- `lexical_analysis_gaps.csv` — unreferenced field candidates, not accusations of omission.']
 (out/'field_coverage_findings.md').write_text('\n'.join(md)+'\n')
 src={k:root/v for k,v in LEDGERS.items()};man={'sources':{k:{'sha256':h(v),'bytes':v.stat().st_size} for k,v in src.items()},'counts':{'laptop_events':total['laptop'],'desktop_events':total['desktop'],'field_rows':len(rows),'lexical_gap_rows':len(gaps),'active_tools':len(TOOLS)},'outputs':sorted(p.name for p in out.iterdir() if p.name!='manifest.json')};(out/'manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n');print(json.dumps(man['counts']))
if __name__=='__main__':main()
