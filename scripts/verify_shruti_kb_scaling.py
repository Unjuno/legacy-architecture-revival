#!/usr/bin/env python3
"""Independent correctness/count audit for the SHRUTI KB scaling diagnostic."""
from __future__ import annotations
import argparse,hashlib,json,platform,sys,random,pickle
from collections import defaultdict,deque
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; DEFAULT_ARCH='results/shruti_kb_scaling_20261204_r1'
SEEDS=(11,23,37); SIZES=(0,1024,8192,32768,131072); ENTITIES=tuple(f'e{i}' for i in range(8)); TARGETS=tuple(f't{i}' for i in range(5)); METHODS=('indexed_backward','scan_backward','bottom_up')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def gen(seed,n,stratum):
 rng=random.Random(seed*1000003+n+(0 if stratum=='disjoint' else 1));facts=[['t0','e0']];rules=[]
 for i in range(4):rules.append({'id':i,'antecedent':[f't{i}','?x'],'consequent':[f't{i+1}','?x']})
 rid=4
 if stratum=='disjoint':
  for j in range(n//2):
   e=f'd{j}_{rng.randrange(1<<30):08x}';p=f'u{j}';q=f'v{j}';facts.append([p,e]);rules.append({'id':rid,'antecedent':[p,e],'consequent':[q,e]});rid+=1
 else:
  for j in range(n//2):
   e=f'd{j}_{rng.randrange(1<<30):08x}';facts.append(['t0',e]);rules.append({'id':rid,'antecedent':['t0',e],'consequent':['t1',e]});rid+=1
 return {'seed':seed,'n_distractor_objects':n,'stratum':stratum,'entities':list(ENTITIES),'facts':facts,'rules':rules,'queries':[[p,e] for p in TARGETS for e in ENTITIES]}
def bind(term,value,env):
 if term.startswith('?'):
  if term in env and env[term]!=value:return None
  z=dict(env);z[term]=value;return z
 return env if term==value else None
def oracle(kb):
 active={(p,a) for p,a in kb['facts']}; wild=defaultdict(list); exact=defaultdict(list)
 for r in kb['rules']:
  p,arg=r['antecedent']; (wild if arg.startswith('?') else exact)[p,arg if not arg.startswith('?') else '*'].append(r)
 checks=0;queue=deque(active)
 while queue:
  p,a=queue.popleft()
  for r in wild[(p,'*')]+exact[(p,a)]:
   checks+=1;env=bind(r['antecedent'][1],a,{})
   if env is None:continue
   q,b=r['consequent'];out=(q,env[b] if b.startswith('?') else b)
   if out not in active:active.add(out);queue.append(out)
 return active,checks
def count_query(kb,q,indexed):
 idx=defaultdict(list)
 if indexed:
  for r in kb['rules']:idx[r['consequent'][0]].append(r)
 facts={(p,a) for p,a in kb['facts']}; exams=exp=0;memo={}
 def go(goal,d):
  nonlocal exams,exp
  if goal in facts:return True
  if d<=0:return False
  key=(goal,d)
  if key in memo:return memo[key]
  exp+=1; candidates=idx[goal[0]] if indexed else kb['rules']
  for r in candidates:
   exams+=1
   if r['consequent'][0]!=goal[0]:continue
   env=bind(r['consequent'][1],goal[1],{})
   if env is None:continue
   p,a=r['antecedent'];ant=(p,env[a] if a.startswith('?') else a)
   if go(ant,d-1):memo[key]=True;return True
  memo[key]=False;return False
 return go(tuple(q),4),exams,exp
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--run',default=DEFAULT_ARCH); args=ap.parse_args(); ARCH=ROOT/args.run
 theories=json.loads((ARCH/'theories.json').read_text()); records=[json.loads(x) for x in (ARCH/'query_timings.jsonl').read_text().splitlines()]; summary=json.loads((ARCH/'summary.json').read_text());checks={}
 for line in (ARCH/'SHA256SUMS').read_text().splitlines():h,name=line.split('  ',1);checks[name]=digest(ARCH/name)==h
 failures=[]; keyseen=set(); gen_by={(t['seed'],t['stratum'],t['n_distractor_objects']):t for t in theories}
 if len(theories)!=30:failures.append(('theory_count',len(theories)))
 for seed in SEEDS:
  for st in ('disjoint','adjacent'):
   for n in SIZES:
    kb=gen(seed,n,st); saved=gen_by.get((seed,st,n))
    if saved!=kb:failures.append(((seed,st,n),'generator_mismatch'))
    gold,oracle_checks=oracle(kb)
    # Pickle protocol 5 memoizes object aliases. Rebuild from the exact parsed
    # archived theory graph used by the runner for a meaningful byte-count check.
    archived=saved
    idx=defaultdict(list)
    for rule in archived['rules']:idx[rule['consequent'][0]].append(rule)
    factset={(p,a) for p,a in archived['facts']}
    expected_index_bytes=len(pickle.dumps({'rules_by_consequent':dict(idx),'factset':sorted(factset)},protocol=5))
    sm=next((x for x in summary['summaries'] if (x['seed'],x['stratum'],x['n_distractor_objects'])==(seed,st,n)),None)
    if sm is None or sm.get('serialized_index_bytes_protocol5')!=expected_index_bytes:failures.append(((seed,st,n),'serialized_index_size_mismatch'))
    by={(r['query_id'],r['method'],r['rep']):r for r in records if (r['seed'],r['stratum'],r['n_distractor_objects'])==(seed,st,n)}
    if len(by)!=40*3*5:failures.append(((seed,st,n),'row_coverage',len(by)))
    for qi,q in enumerate(kb['queries']):
     for method in METHODS:
      if method=='bottom_up':pred=tuple(q) in gold;exams=oracle_checks;exp=len(gold)
      else:pred,exams,exp=count_query(kb,q,method=='indexed_backward')
      for rep in range(5):
       row=by.get((qi,method,rep))
       if row is None:continue
       key=(seed,st,n,qi,method,rep);keyseen.add(key)
       if row['query']!=q or row['expected']!=(tuple(q) in gold) or row['prediction']!=pred or row['expected']!=row['prediction']:failures.append((key,'answer_or_query_mismatch'))
       if (row['candidate_examinations'],row['goal_expansions'])!=(exams,exp):failures.append((key,'operation_count_mismatch'))
 # Check primary registered operation-count gates for each seed.
 ratios=[]
 for seed in SEEDS:
  sums={}
  for n in (0,131072):
   rows=[r for r in records if r['seed']==seed and r['stratum']=='disjoint' and r['n_distractor_objects']==n and r['rep']==0]
   sums[n]={m:sum(r['candidate_examinations'] for r in rows if r['method']==m) for m in METHODS}
  ir=sums[131072]['indexed_backward']/max(1,sums[0]['indexed_backward']); sr=sums[131072]['scan_backward']/max(1,sums[0]['scan_backward']);ratios.append({'seed':seed,'indexed_ratio':ir,'scan_ratio':sr})
  if ir>1.25 or sr<10:failures.append((seed,'registered_scaling_gate',ir,sr))
 if len(keyseen)!=30*40*3*5:failures.append(('global_coverage',len(keyseen)))
 if not all(checks.values()):failures.append(('checksums',checks))
 if summary.get('theory_file_bytes')!=(ARCH/'theories.json').stat().st_size or summary.get('theory_file_write_seconds',0)<=0 or summary.get('theory_file_read_parse_seconds',0)<=0:failures.append(('input_io_metrics',None))
 expected_gen=sum(x['generation_seconds'] for x in summary['summaries'])
 if abs(expected_gen-summary.get('generation_seconds_total',-1))>1e-6:failures.append(('generation_total',None))
 expected_routes={m:(expected_gen+summary['theory_file_write_seconds']+summary['theory_file_read_parse_seconds']+sum(x['query_batch_median_sum_seconds_by_method'][m]+(x['index_build_seconds'] if m=='indexed_backward' else x['factset_build_seconds'] if m=='scan_backward' else x['closure_seconds']) for x in summary['summaries'])) for m in METHODS}
 for m,v in expected_routes.items():
  if abs(v-summary['end_to_end_route_seconds_by_method'][m])>1e-6:failures.append((m,'route_total_mismatch'))
 status='SCALING_AUDIT_PASS' if not failures else 'SCALING_AUDIT_FAIL'
 print(json.dumps({'status':status,'verified_theories':len(theories),'verified_records':len(keyseen),'checksum_checks':checks,'registered_endpoint_ratios':ratios,'failure_count':len(failures),'first_failures':failures[:20],'python':platform.python_version(),'platform':platform.platform()},indent=2))
 return 0 if not failures else 1
if __name__=='__main__':sys.exit(main())
