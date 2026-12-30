#!/usr/bin/env python3
"""Single-host KB scaling diagnostic for a restricted Horn query path."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,random,resource,subprocess,time,statistics,pickle
from collections import defaultdict,deque
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SEEDS=(11,23,37); SIZES=(0,1024,8192,32768,131072); ENTITIES=tuple(f'e{i}' for i in range(8)); TARGETS=tuple(f't{i}' for i in range(5)); METHODS=('indexed_backward','scan_backward','bottom_up')

def make(seed,n,stratum):
 rng=random.Random(seed*1000003+n+(0 if stratum=='disjoint' else 1)); facts=[['t0','e0']]; rules=[]
 for i in range(4): rules.append({'id':i,'antecedent':[f't{i}','?x'],'consequent':[f't{i+1}','?x']})
 qid=4
 if stratum=='disjoint':
  for j in range(n//2):
   ent=f'd{j}_{rng.randrange(1<<30):08x}'; p=f'u{j}'; q=f'v{j}'
   facts.append([p,ent]); rules.append({'id':qid,'antecedent':[p,ent],'consequent':[q,ent]}); qid+=1
 else:
  for j in range(n//2):
   ent=f'd{j}_{rng.randrange(1<<30):08x}'
   facts.append(['t0',ent]); rules.append({'id':qid,'antecedent':['t0',ent],'consequent':['t1',ent]}); qid+=1
 queries=[[p,e] for p in TARGETS for e in ENTITIES]
 return {'seed':seed,'n_distractor_objects':n,'stratum':stratum,'entities':list(ENTITIES),'facts':facts,'rules':rules,'queries':queries}

def unify(term,value,env):
 if term.startswith('?'):
  if term in env and env[term]!=value:return None
  out=dict(env);out[term]=value;return out
 return env if term==value else None

def closure(kb):
 active={(p,a) for p,a in kb['facts']}; wildcard=defaultdict(list); exact=defaultdict(list)
 for r in kb['rules']:
  p,arg=r['antecedent']
  (wildcard if arg.startswith('?') else exact)[p,arg if not arg.startswith('?') else '*'].append(r)
 todo=deque(active); checks=0
 while todo:
  p,a=todo.popleft()
  for r in wildcard[(p,'*')]+exact[(p,a)]:
   checks+=1; env=unify(r['antecedent'][1],a,{})
   if env is None:continue
   q,b=r['consequent']; z=(q,env[b] if b.startswith('?') else b)
   if z not in active:active.add(z);todo.append(z)
 return active,checks

def backward(kb,query,indexed,index=None,facts=None):
 allrules=kb['rules']; idx=index if index is not None else defaultdict(list); factset=facts if facts is not None else {(p,a) for p,a in kb['facts']}
 if indexed and index is None:
  for r in allrules:idx[r['consequent'][0]].append(r)
 exams=0; expansions=0; memo={}
 def prove(goal,depth):
  nonlocal exams,expansions
  if goal in factset:return True
  if depth==0:return False
  key=(goal,depth)
  if key in memo:return memo[key]
  expansions+=1
  candidates=idx[goal[0]] if indexed else allrules
  for r in candidates:
   exams+=1
   if r['consequent'][0]!=goal[0]:continue
   env=unify(r['consequent'][1],goal[1],{})
   if env is None:continue
   p,a=r['antecedent']; ant=(p,env[a] if a.startswith('?') else a)
   if prove(ant,depth-1):memo[key]=True;return True
  memo[key]=False;return False
 return prove(tuple(query),4),{'candidate_examinations':exams,'goal_expansions':expansions}

def bottom_query(active,query):return tuple(query) in active

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--run',type=Path,required=True); ap.add_argument('commit'); a=ap.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.commit or dirty: raise RuntimeError(f'clean frozen commit required: head={head} dirty={bool(dirty)}')
 if a.run.exists() and any(a.run.iterdir()): raise FileExistsError(a.run)
 a.run.mkdir(parents=True,exist_ok=True); start=time.perf_counter()
 generated=[]; generation_by_key={}
 for seed in SEEDS:
  for stratum in ('disjoint','adjacent'):
   for n in SIZES:
    t0=time.perf_counter(); kb=make(seed,n,stratum); generation_by_key[(seed,stratum,n)]=time.perf_counter()-t0; generated.append(kb)
 theory_path=a.run/'theories.json'
 t0=time.perf_counter(); theory_path.write_text(json.dumps(generated,separators=(',',':'))+'\n'); theory_write_s=time.perf_counter()-t0
 t0=time.perf_counter(); theories=json.loads(theory_path.read_text()); theory_read_parse_s=time.perf_counter()-t0
 records=[]; summaries=[]
 for kb in theories:
  seed=kb['seed']; stratum=kb['stratum']; n=kb['n_distractor_objects']
  t0=time.perf_counter(); active,oracle_checks=closure(kb); closure_s=time.perf_counter()-t0
  t0=time.perf_counter(); factset={(p,a) for p,a in kb['facts']}; factset_s=time.perf_counter()-t0
  t0=time.perf_counter(); idx=defaultdict(list)
  for rule in kb['rules']: idx[rule['consequent'][0]].append(rule)
  rule_index_s=time.perf_counter()-t0
  index_s=factset_s+rule_index_s
  serialized_index_bytes=len(pickle.dumps({'rules_by_consequent':dict(idx),'factset':sorted(factset)},protocol=5))
  method_query_medians={m:[] for m in METHODS}; method_batch={m:0.0 for m in METHODS}; count_rows=[]
  for qi,q in enumerate(kb['queries']):
   expected=tuple(q) in active
   for method in METHODS:
    if method=='indexed_backward': pred,work=backward(kb,q,True,idx,factset)
    elif method=='scan_backward': pred,work=backward(kb,q,False,None,factset)
    else: pred,work=bottom_query(active,q),{'candidate_examinations':oracle_checks,'goal_expansions':len(active)}
    if pred!=expected: raise AssertionError((seed,stratum,n,qi,method,pred,expected))
    times=[]
    for rep in range(5):
     t0=time.perf_counter()
     if method=='indexed_backward': pred2=backward(kb,q,True,idx,factset)[0]
     elif method=='scan_backward': pred2=backward(kb,q,False,None,factset)[0]
     else: pred2=bottom_query(active,q)
     elapsed=time.perf_counter()-t0; times.append(elapsed)
     records.append({'seed':seed,'stratum':stratum,'n_distractor_objects':n,'query_id':qi,'query':q,'expected':expected,'prediction':pred2,'method':method,'rep':rep,'latency_seconds':elapsed,'candidate_examinations':work['candidate_examinations'],'goal_expansions':work['goal_expansions']})
    qmedian=statistics.median(times); method_query_medians[method].append(qmedian); method_batch[method]+=qmedian
    count_rows.append({'query_id':qi,'method':method,'candidate_examinations':work['candidate_examinations'],'goal_expansions':work['goal_expansions']})
  summaries.append({'seed':seed,'stratum':stratum,'n_distractor_objects':n,'facts':len(kb['facts']),'rules':len(kb['rules']),'queries':len(kb['queries']),'generation_seconds':generation_by_key[(seed,stratum,n)],'factset_build_seconds':factset_s,'rule_index_build_seconds':rule_index_s,'index_build_seconds':index_s,'serialized_index_bytes_protocol5':serialized_index_bytes,'closure_atoms':len(active),'oracle_rule_checks':oracle_checks,'closure_seconds':closure_s,'query_median_seconds_by_method':{m:statistics.median(v) for m,v in method_query_medians.items()},'query_batch_median_sum_seconds_by_method':method_batch,'candidate_examinations_by_method':{m:sum(x['candidate_examinations'] for x in count_rows if x['method']==m) for m in METHODS}})
 (a.run/'query_timings.jsonl').write_text('\n'.join(json.dumps(r,separators=(',',':')) for r in records)+'\n')
 route={m:(sum(generation_by_key.values())+theory_write_s+theory_read_parse_s+sum(x['query_batch_median_sum_seconds_by_method'][m]+(x['index_build_seconds'] if m=='indexed_backward' else x['factset_build_seconds'] if m=='scan_backward' else x['closure_seconds']) for x in summaries)) for m in METHODS}
 summary={'status':'EXECUTED_PENDING_INDEPENDENT_VERIFICATION','seeds':list(SEEDS),'sizes':list(SIZES),'query_count_per_kb':40,'methods':list(METHODS),'repetitions':5,'warmup':'one correctness evaluation per query/method before timing','overall_wall_seconds':time.perf_counter()-start,'theory_file_bytes':theory_path.stat().st_size,'theory_file_write_seconds':theory_write_s,'theory_file_read_parse_seconds':theory_read_parse_s,'generation_seconds_total':sum(generation_by_key.values()),'end_to_end_route_seconds_by_method':route,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'environment':{'python':platform.python_version(),'platform':platform.platform(),'cpu':platform.processor(),'logical_cpus':os.cpu_count(),'affinity':sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else None},'summaries':summaries}
 (a.run/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 (a.run/'environment.json').write_text(json.dumps({'commit':head,'python':platform.python_version(),'platform':platform.platform(),'backend':'CPython single process; no accelerator'},indent=2)+'\n')
 files=[f'{digest(p)}  {p.name}' for p in sorted(a.run.iterdir()) if p.is_file() and p.name!='SHA256SUMS']
 (a.run/'SHA256SUMS').write_text('\n'.join(files)+'\n'); print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
