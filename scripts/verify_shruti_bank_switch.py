#!/usr/bin/env python3
"""Independent semantic and archive audit for the finite SHRUTI bank screen."""
from __future__ import annotations
import hashlib,json,platform,sys
from collections import deque
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; ARCH=ROOT/'results/shruti_bank_switch_20261204_r1'
SEEDS={17,29,43}; KS={1,2,4,8}; ENTITIES=[f'e{i}' for i in range(6)]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def closure(t):
 active={tuple(f) for f in t['facts']}; changed=True
 while changed:
  changed=False
  for r in t['rules']:
   lp,lv=r['left']; rp,rv=r['right']; op,ov=r['out']
   for x in ENTITIES:
    for y in ENTITIES:
     env={lv:x,rv:y}
     if (lp,x) in active and (rp,y) in active:
      out=(op,env[ov] if ov.startswith('?') else ov)
      if out not in active: active.add(out); changed=True
 return active
def bounded(t,k):
 banks={p:[] for p in t['predicates']}; active=set(); ignored=[];duplicates=0;queue=deque();joins=0;firings=[]
 def insert(atom,source):
  nonlocal duplicates
  p,e=atom
  if atom in active: duplicates+=1; return
  if len(banks[p])>=k: ignored.append((atom,source)); return
  active.add(atom);banks[p].append(e);queue.append((atom,source))
 for i,f in enumerate(t['facts']):insert(tuple(f),f'fact:{i}')
 while queue:
  (p,e),source=queue.popleft()
  # Deliberately use direct finite-domain joins rather than runner's nested comprehension path.
  for r in t['rules']:
   lp,lv=r['left'];rp,rv=r['right'];op,ov=r['out']
   left=[x for x in ENTITIES if (lp,x) in active]
   right=[y for y in ENTITIES if (rp,y) in active]
   joins += len(ENTITIES) * len(ENTITIES)
   for x in left:
    for y in right:
     env={lv:x,rv:y}
     out=(op,env[ov] if ov.startswith('?') else ov)
     if (lp,x) in active and (rp,y) in active and out not in active:
      firings.append((r['id'],(lp,x),(rp,y),out));insert(out,f"rule:{r['id']}")
 return active,banks,ignored,duplicates,joins,firings
def main():
 theories=json.loads((ARCH/'theories.json').read_text()); rows=[json.loads(x) for x in (ARCH/'query_results.jsonl').read_text().splitlines()];summary=json.loads((ARCH/'summary.json').read_text())
 checks={}
 for line in (ARCH/'SHA256SUMS').read_text().splitlines():
  h,name=line.split('  ',1);checks[name]=sha(ARCH/name)==h
 failures=[]; seen=set()
 for t in theories:
  if t['seed'] not in SEEDS: failures.append(('seed',t['seed']));continue
  full=closure(t)
  for k in sorted(KS):
   active,banks,ignored,dups,joins,firings=bounded(t,k)
   expected_predictions={(p,e):((p,e) in full if k==8 else None) for p in t['predicates'] for e in ENTITIES}
   for row in [r for r in rows if r['seed']==t['seed'] and r['k']==k]:
    key=(row['seed'],row['k'],row['query_id']);seen.add(key); atom=tuple(row['query'])
    if row['prediction'] != (atom in active): failures.append((key,'bounded_prediction'))
    if k==8 and row['oracle'] != (atom in full): failures.append((key,'full_oracle_prediction'))
   if k==8 and active != full: failures.append(((t['seed'],k),'capacity_full_closure'))
   if any(len(v)>k for v in banks.values()): failures.append(((t['seed'],k),'bank_overflow'))
   ss=next(x for x in summary['seed_summaries'] if x['seed']==t['seed']); ks=next(x for x in ss['k_summaries'] if x['k']==k)
   if (len(active),len(ignored),dups,joins,len(firings)) != (ks['active'],ks['ignored'],ks['duplicates_collapsed'],ks['join_checks'],ks['rule_firings']): failures.append(((t['seed'],k),'aggregate_mismatch'))
   if {p:len(banks[p]) for p in t['predicates']} != ks['active_by_predicate']: failures.append(((t['seed'],k),'bank_occupancy'))
 if len(rows)!=576 or len(seen)!=576: failures.append(('coverage',len(rows),len(seen)))
 if set(t['seed'] for t in theories)!=SEEDS or not all(checks.values()): failures.append(('checksum_or_seeds',checks))
 status='BANK_AUDIT_PASS' if not failures else 'BANK_AUDIT_FAIL'
 print(json.dumps({'status':status,'rows':len(rows),'distinct_rows':len(seen),'checksum_checks':checks,'failure_count':len(failures),'first_failures':failures[:20],'python':platform.python_version(),'platform':platform.platform()},indent=2))
 return 0 if not failures else 1
SEEDS_ORDER=[17,29,43]
if __name__=='__main__':sys.exit(main())
