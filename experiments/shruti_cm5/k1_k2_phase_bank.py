#!/usr/bin/env python3
"""Finite SHRUTI-inspired entity-phase and predicate-bank diagnostic."""
from __future__ import annotations
import argparse, hashlib, itertools, json, os, platform, resource, subprocess, time
from collections import defaultdict, deque
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SEEDS=(13,29,47,71,101); K1S=(2,4,6); K2S=(1,2,3,4,6)

def digest(p):
 h=hashlib.sha256(); h.update(p.read_bytes()); return h.hexdigest()

def theory(seed,k1):
 entities=[f'e{i}' for i in range(k1)]
 # A deterministic cycle guarantees each entity participates in one multi-premise derivation.
 edges=[[entities[i],entities[(i+1)%k1]] for i in range(k1)]
 return {'seed':seed,'k1':k1,'entities':entities,'seed_facts':entities[:], 'edges':edges,
         'rules':[{'id':'copy','form':'seed(x)->answer(x)'},
                  {'id':'edge_join','form':'edge(x,y)&seed(x)->answer(y)'}]}

def execute(t,k2):
 phase={e:i+1 for i,e in enumerate(t['entities'])}
 # phase-coded tuples are the execution state; phase decoding is explicit.
 entity={v:k for k,v in phase.items()}; banks=defaultdict(list); ignored=[]; duplicates=[]; firings=[]
 q=deque()
 for e in t['seed_facts']: q.append(('seed',(phase[e],),{'source':'fact'}))
 edges={(phase[x],phase[y]) for x,y in t['edges']}
 while q:
  pred,args,src=q.popleft(); binding=tuple(entity[x] for x in args)
  if binding in banks[pred]: duplicates.append({'predicate':pred,'binding':list(binding),'source':src}); continue
  if len(banks[pred])>=k2:
   ignored.append({'predicate':pred,'binding':list(binding),'source':src}); continue
  banks[pred].append(binding)
  if pred=='seed':
   e=binding[0]
   q.append(('answer',(phase[e],),{'rule':'copy','antecedent':[('seed',e)]}))
   for x,y in t['edges']:
    if x==e: q.append(('answer',(phase[y],),{'rule':'edge_join','antecedent':[('edge',x,y),('seed',x)]}))
   # Log reverse join derivation if the current seed fact closes an edge from a prior seed.
   for x,y in t['edges']:
    if y==e and x in [b[0] for b in banks['seed']]:
     q.append(('answer',(phase[e],),{'rule':'edge_join','antecedent':[('edge',x,y),('seed',x)]}))
  else:
   firings.append({'predicate':pred,'binding':list(binding),'source':src})
 # query answers are derived from retained banks; phase identity is independently auditable.
 answers={e:e in banks['answer'] for e in t['entities']}
 return {'phase_map':phase,'phase_bindings':{p:[list(entity[x] for x in a) for a in v] for p,v in banks.items()},
         'answers':answers,'ignored':ignored,'duplicates':duplicates,'answer_events':firings,
         'peak_active_by_predicate':{p:len(v) for p,v in banks.items()}}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);ap.add_argument('commit');a=ap.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.commit or dirty: raise RuntimeError(f'clean frozen commit required; head={head} dirty={bool(dirty)}')
 if a.run.exists() and any(a.run.iterdir()): raise FileExistsError(a.run)
 a.run.mkdir(parents=True,exist_ok=True); start=time.perf_counter(); rows=[]; theories=[]
 for seed,k1,k2 in itertools.product(SEEDS,K1S,K2S):
  t=theory(seed,k1); theories.append(t); out=execute(t,k2)
  rows.append({'seed':seed,'k1':k1,'k2':k2,'theory':t,'execution':out})
 (a.run/'cells.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
 (a.run/'summary.json').write_text(json.dumps({'status':'EXECUTED_PENDING_INDEPENDENT_VERIFICATION','scope':'synthetic finite phase identity × predicate bank capacity; no performance/H1/H2/H3 claim','cells':len(rows),'seeds':list(SEEDS),'k1':list(K1S),'k2':list(K2S),'wall_seconds_descriptive':time.perf_counter()-start,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'environment':{'python':platform.python_version(),'platform':platform.platform(),'cpu':platform.processor(),'logical_cpus':os.cpu_count(),'backend':'single-process Python standard library'}},indent=2)+'\n')
 (a.run/'environment.json').write_text(json.dumps({'commit':head,'runner':'experiments/shruti_cm5/k1_k2_phase_bank.py','source':'Shastri 1993 IJCAI §§3.1, 4.1; Mani & Shastri 1992 §§3, 6'},indent=2)+'\n')
 files=sorted(p for p in a.run.iterdir() if p.is_file() and p.name!='SHA256SUMS')
 (a.run/'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.name}\n' for p in files))
 print(json.dumps({'status':'EXECUTED_PENDING_INDEPENDENT_VERIFICATION','cells':len(rows),'wall_seconds':time.perf_counter()-start}))
if __name__=='__main__': main()
