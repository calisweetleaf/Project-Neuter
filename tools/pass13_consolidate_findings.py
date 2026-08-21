#!/usr/bin/env python3
"""Pass 13: consolidate incompatible local accounting sensitivities."""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 d=hashlib.sha256();
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):d.update(b)
 return d.hexdigest()
def one(p,match):
 for r in csv.DictReader(p.open()):
  if match(r):return r
 raise SystemExit(f'Missing required row {p}')
def write(p,rs):
 ks=list(rs[0])
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=ks);w.writeheader();w.writerows(rs)
def svg(p,rows):
 w,h=1280,420;x=['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="420"><style>text{font-family:system-ui;fill:#172033;font-size:13px}.t{font-size:22px;font-weight:700}.s{font-size:11px}.pos{fill:#dc2626}.neg{fill:#2563eb}.unk{fill:#6b7280}</style><text class="t" x="20" y="32">Project Neuter — local-accounting sign matrix</text><text class="s" x="20" y="53">Each bar is a workload-per-displayed-percent sensitivity, not entitlement. Red = laptop-new higher; blue = desktop-old higher; gray = undefined.</text>']
 for i,r in enumerate(rows):
  y=90+i*65;ratio=r['ratio'];x.append(f'<text x="20" y="{y}">{r["family"]}</text><text class="s" x="20" y="{y+17}">{r["partition"]}</text>')
  if ratio is None:x.append(f'<text class="unk" x="490" y="{y+7}">undefined — {r["blocker"]}</text>');continue
  mag=min(360,70*abs(__import__('math').log10(ratio)));col='pos' if ratio>1 else 'neg';start=490 if ratio>=1 else 490-mag
  x.append(f'<line x1="490" y1="{y}" x2="490" y2="{y+24}" stroke="#6b7280"/><rect class="{col}" x="{start:.1f}" y="{y-10}" width="{mag:.1f}" height="20"/><text x="{start+mag+8:.1f}" y="{y+5}">{ratio:.2f}× {r["direction"]}</text><text class="s" x="900" y="{y+5}">band: {r["band"]}</text>')
 x.append('</svg>');p.write_text(''.join(x))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',default=str(ROOT));ap.add_argument('--run-id',default='forensic-pass13-consolidated-findings-20260821');a=ap.parse_args();root=Path(a.root).resolve();out=root/'outputs'/a.run_id;out.mkdir(parents=True,exist_ok=True)
 p4=root/'outputs/forensic-pass4-20260821/cross_regime_comparisons.csv';p11=root/'outputs/forensic-pass11-interval-reset-dynamics-20260821/requested_relation_dynamics_sensitivity.csv';p12=root/'outputs/forensic-pass12-session-continuity-20260821/requested_relation_continuity.csv'
 p4i=one(p4,lambda r:r['comparison']=='desktop oldest secondary 10079 → laptop new primary 10080' and r['view']=='inclusive');p4f=one(p4,lambda r:r['comparison']=='desktop oldest secondary 10079 → laptop new primary 10080' and r['view']=='filtered');m11i=one(p11,lambda r:r['reset_dynamics_class']=='mixed_or_other' and r['contamination_view']=='inclusive');m11f=one(p11,lambda r:r['reset_dynamics_class']=='mixed_or_other' and r['contamination_view']=='both_removed');m12i=one(p12,lambda r:r['view']=='inclusive');m12f=one(p12,lambda r:r['view']=='both_removed')
 def row(fam,part,r,ratio,band,obs,block):return {'family':fam,'partition':part,'contamination_view':r,'ratio':ratio,'direction':'laptop-new higher' if ratio and ratio>1 else 'desktop-old higher' if ratio else 'undefined','band':band,'observations':obs,'blocker':block}
 rows=[row('Pass 4 raw-reset keyed','raw reported reset field','inclusive',float(p4i['new_over_old_ratio']),'Pass 5: 17.24–25.08×','150 / 3,940 intervals','raw reset field can restamp'),row('Pass 4 raw-reset keyed','raw reported reset field','replay+duplicate removed',float(p4f['new_over_old_ratio']),'Pass 5: 12.40–21.72×','150 / 671 intervals','raw reset field can restamp'),row('Pass 11 matched reset dynamics','mixed/other transitions only','inclusive',float(m11i['ratio']),f"{float(m11i['p05_ratio']):.2f}–{float(m11i['p95_ratio']):.2f}×",f"{m11i['old_intervals']} / {m11i['new_intervals']} intervals",'does not establish server scope'),row('Pass 11 matched reset dynamics','mixed/other transitions only','replay+duplicate removed',float(m11f['ratio']),f"{float(m11f['p05_ratio']):.2f}–{float(m11f['p95_ratio']):.2f}×",f"{m11f['old_intervals']} / {m11f['new_intervals']} intervals",'does not establish server scope'),row('Pass 12 session continuity','no raw reset partition','inclusive',float(m12i['ratio']),f"{float(m12i['p05_ratio']):.2f}–{float(m12i['p95_ratio']):.2f}×",f"{m12i['old_intervals']} / {m12i['new_intervals']} intervals",'can bridge unobserved reset'),row('Pass 12 session continuity','no raw reset partition','replay+duplicate removed',float(m12f['ratio']),f"{float(m12f['p05_ratio']):.2f}–{float(m12f['p95_ratio']):.2f}×",f"{m12f['old_intervals']} / {m12f['new_intervals']} intervals",'can bridge unobserved reset')]
 write(out/'findings_sign_matrix.csv',rows);svg(out/'findings_sign_matrix.svg',rows)
 md=['# Project Neuter — Consolidated Local-Accounting Findings','','## Executive result','','The local telemetry supports many structural and workload findings. It does **not** support a numerical old-vs-new entitlement direction: two direct, deterministic local accounting partitions produce opposite signs for the requested desktop-old-secondary → laptop-new-primary workload-per-displayed-percent relation.','','## Signed sensitivity matrix','','| family | partition | contamination view | ratio | direction | band | retained observations | exact blocker |','|---|---|---|---:|---|---|---|---|']
 for r in rows:md.append(f"| {r['family']} | {r['partition']} | {r['contamination_view']} | {r['ratio']:.2f}× | {r['direction']} | {r['band']} | {r['observations']} | {r['blocker']} |")
 md+=['','## What is established','','1. Historical desktop and later laptop rate-limit configurations differ structurally.','2. Old desktop contains substantial measured work; that fact does not depend on an entitlement estimator.','3. Replay/restamp exposure and cross-session overlap are real, measured, and materially affect local calculations.','4. The reported reset timestamp is a mixed fixed/restamped client field, not a default server trajectory ID.','5. The local numerical sign is partition-dependent: raw-reset-keyed rows place laptop-new above desktop-old; reset-independent session continuity places desktop-old above laptop-new.','','## Exact resolution requirements','','A numerical entitlement conclusion requires evidence that resolves at least one missing mapping, rather than another local rekeying:','- authoritative server/account scope for primary vs secondary counters and historical/later plans;','- authoritative semantics for reported reset timestamp and remaining-time field;','- controlled same-account workload experiment with known counter/reset boundary; or','- a server-side usage/quota record that joins displayed percent to the charged work.','','## Files','','- `findings_sign_matrix.csv` and `.svg` — compact machine/human view of the contradiction.']
 (out/'consolidated_findings.md').write_text('\n'.join(md)+'\n')
 src={'pass4_comparisons':p4,'pass11_dynamics':p11,'pass12_continuity':p12};man={'sources':{k:{'sha256':sha(v),'bytes':v.stat().st_size} for k,v in src.items()},'counts':{'matrix_rows':len(rows)},'outputs':sorted(x.name for x in out.iterdir() if x.name!='manifest.json')};(out/'manifest.json').write_text(json.dumps(man,indent=2,sort_keys=True)+'\n');print(json.dumps(man['counts']))
if __name__=='__main__':main()
