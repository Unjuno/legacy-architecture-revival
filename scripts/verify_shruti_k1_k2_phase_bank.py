#!/usr/bin/env python3
"""Independent audit for the archived finite SHRUTI k1/k2 screen."""
import argparse, hashlib, itertools, json
from collections import deque
from pathlib import Path

SEEDS=(13,29,47,71,101); K1=(2,4,6); K2=(1,2,3,4,6)

def hash_file(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def reconstruct(seed,n):
 names=[f'e{i}' for i in range(n)]
 return {'seed':seed,'k1':n,'entities':names,'seed_facts':names[:],
         'edges':[[names[i],names[(i+1)%n]] for i in range(n)],
         'rules':[{'id':'copy','form':'seed(x)->answer(x)'},{'id':'edge_join','form':'edge(x,y)&seed(x)->answer(y)'}]}

def symbolic_bounded(kb,cap):
 active={'seed':[],'answer':[]}; ignored=[]; duplicates=[]; event=[]; fifo=deque()
 for ent in kb['seed_facts']: fifo.append(('seed',ent,{'source':'fact'}))
 while fifo:
  pred,ent,why=fifo.popleft()
  if ent in active[pred]: duplicates.append({'predicate':pred,'binding':[ent],'source':why}); continue
  if len(active[pred])==cap:
   ignored.append({'predicate':pred,'binding':[ent],'source':why}); continue
  active[pred].append(ent)
  if pred=='seed':
   fifo.append(('answer',ent,{'rule':'copy','antecedent':[['seed',ent]]}))
   for x,y in kb['edges']:
    if x==ent: fifo.append(('answer',y,{'rule':'edge_join','antecedent':[['edge',x,y],['seed',x]]}))
   for x,y in kb['edges']:
    if y==ent and x in active['seed']:
     fifo.append(('answer',ent,{'rule':'edge_join','antecedent':[['edge',x,y],['seed',x]]}))
  else: event.append({'predicate':pred,'binding':[ent],'source':why})
 return {'phase_bindings':{k:[[x] for x in v] for k,v in active.items()},
         'answers':{e:e in active['answer'] for e in kb['entities']},'ignored':ignored,
         'duplicates':duplicates,'answer_events':event,
         'peak_active_by_predicate':{k:len(v) for k,v in active.items()}}

def unbounded(kb):
 # Independent set-based least fixed point, with no bank state or event queue.
 closure={('seed',e) for e in kb['seed_facts']}; changed=True
 while changed:
  changed=False
  for _,e in tuple(closure):
   for x,y in kb['edges']:
    if x==e and ('answer',e) not in closure: closure.add(('answer',e)); changed=True
    if x==e and ('answer',y) not in closure: closure.add(('answer',y)); changed=True
 return {e:('answer',e) in closure for e in kb['entities']}

def main():
 ap=argparse.ArgumentParser(); ap.add_argument('archive',type=Path); ap.add_argument('--output',default='verification.json'); a=ap.parse_args()
 root=a.archive; failures=[]; phase_checks=sem_checks=causal_checks=0; nrows=0
 expected_files={'cells.jsonl','summary.json','environment.json'}
 manifest={line.split('  ',1)[1]:line.split('  ',1)[0] for line in (root/'SHA256SUMS').read_text().splitlines()}
 for name,dig in manifest.items():
  p=root/name
  if not p.exists() or hash_file(p)!=dig: failures.append('checksum:'+name)
 if set(manifest)!=expected_files: failures.append('manifest_file_set')
 rows=[json.loads(x) for x in (root/'cells.jsonl').read_text().splitlines()]
 keys=set()
 for row in rows:
  nrows+=1; s,n,c=row['seed'],row['k1'],row['k2']; key=(s,n,c)
  if key in keys: failures.append(f'duplicate_cell:{key}')
  keys.add(key); kb=reconstruct(s,n); out=row['execution']; phases=out['phase_map']
  phase_checks+=1
  if phases!={e:i+1 for i,e in enumerate(kb['entities'])} or len(set(phases.values()))!=n:
   failures.append(f'phase_identity:{key}')
  ref=symbolic_bounded(kb,c)
  sem_checks+=1
  for field,value in ref.items():
   if out.get(field)!=value: failures.append(f'bounded_{field}:{key}')
  full=unbounded(kb)
  for ent,truth in full.items():
   if truth and not out['answers'].get(ent,False):
    # Demand an event-level overflow explanation for this lost target.
    cause=any(ev['binding']==[ent] and ev['predicate'] in ('seed','answer') for ev in out['ignored'])
    if not cause: failures.append(f'unexplained_capacity_loss:{key}:{ent}')
    else: causal_checks+=1
 if keys!={(s,n,c) for s,n,c in itertools.product(SEEDS,K1,K2)}: failures.append('coverage')
 result={'status':'PHASE_IDENTITY_PASS' if not failures else 'AUDIT_FAIL',
         'bounded_status':'BANK_SEMANTICS_PASS' if not failures else 'AUDIT_FAIL',
         'capacity_explanation_status':'PASS' if not failures else 'AUDIT_FAIL',
         'rows':nrows,'phase_cells_checked':phase_checks,'bounded_cells_checked':sem_checks,
         'capacity_loss_witnesses_checked':causal_checks,'failures':failures}
 (root/a.output).write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
 if failures: raise SystemExit(1)
if __name__=='__main__': main()
