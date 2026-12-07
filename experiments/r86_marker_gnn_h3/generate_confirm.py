#!/usr/bin/env python3
"""Generate fresh R86 confirmation inputs, gold and frozen Q subsets."""
from __future__ import annotations
import argparse, hashlib, json, platform, random, subprocess, traceback
from pathlib import Path
from typing import Any
import networkx as nx

ROOT=Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0,str(ROOT/'experiments'))
FIT_SEEDS=(186111,186113,186117,186119,186129)
THEORIES_PER_CLUSTER=200
MAX_TRIALS=1000
R85=ROOT/'results/r85_graph_equivariant_adequacy_20261207_r1'
R84=ROOT/'results/r84_fit_dev_20261207_r1'
PLAN=ROOT/'research/R86_MARKER_GNN_H3_CONFIRMATION_PLAN.md'

def sha(path:Path)->str:
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def canon(x:Any)->bytes: return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def graph(edges):
 g=nx.DiGraph(); g.add_nodes_from(range(16)); g.add_edges_from((int(a),int(b)) for a,b in edges); return g
def ghash(g): return nx.weisfeiler_lehman_graph_hash(g,iterations=4,digest_size=16)
def read_prior(path:Path):
 sums=path/'SHA256SUMS'
 if not sums.is_file(): raise ValueError(f'missing topology archive checksums: {path}')
 for line in sums.read_text().splitlines():
  expected,name=line.split('  ',1);p=path/name
  if not p.is_file() or sha(p)!=expected: raise ValueError(f'topology archive checksum mismatch: {path}/{name}')
 rows=[]
 if any(not (path/name).is_file() for name in ('fit.jsonl','dev.jsonl')): raise ValueError(f'missing fit/dev topology split: {path}')
 for name in ('fit.jsonl','dev.jsonl'):
  p=path/name
  if p.is_file():
   for line in p.read_text().splitlines():
    r=json.loads(line); rows.append((r['theory_id'],graph(r['edges'])))
 if not rows: raise ValueError(f'no topology archive at {path}')
 return rows
def make_query(tid,facts,target,label,depth,stratum):
 facts=sorted(facts); body={'facts':facts,'target':target}; qh=hashlib.sha256(canon(body)).hexdigest()
 return {**body,'label':label,'shortest_depth':depth,'stratum':stratum,'query_sha256':qh,'query_id':hashlib.sha256(f'{tid}:{qh}'.encode()).hexdigest()}
def bfs(edges,facts):
 adj=[[] for _ in range(16)]
 for a,b in edges: adj[a].append(b)
 dist=[None]*16; queue=[]
 for f in facts:
  if dist[f] is None: dist[f]=0; queue.append(f)
 pos=0
 while pos<len(queue):
  n=queue[pos]; pos+=1
  for v in adj[n]:
   if dist[v] is None: dist[v]=dist[n]+1; queue.append(v)
 return dist
def query_groups(tid,edges,perm):
 groups={}
 for d in range(5,9):
  c=[]
  for i in range(9-d):
   target=perm[i+d]
   for mask in range(128):
    facts=[perm[i]]+[perm[9+k] for k in range(7) if mask&(1<<k)]
    depth=bfs(edges,facts)[target]
    if depth==d: c.append(make_query(tid,facts,target,1,d,f'positive_depth_{d}'))
  c.sort(key=lambda q:q['query_sha256'])
  if len(c)<32: raise RuntimeError(f'insufficient depth-{d} positives: {tid}/{len(c)}')
  groups[f'positive_depth_{d}']=c[:32]
 neg=[]
 for mask in range(1,128):
  facts=[perm[9+k] for k in range(7) if mask&(1<<k)]
  for i in range(9):
   target=perm[i]
   if bfs(edges,facts)[target] is None: neg.append(make_query(tid,facts,target,0,None,'negative'))
 neg.sort(key=lambda q:q['query_sha256'])
 if len(neg)<128: raise RuntimeError(f'insufficient negative queries: {tid}/{len(neg)}')
 groups['negative']=neg[:128]
 return groups
def timing_ids(tid,groups,index):
 selected={}
 strata=[f'positive_depth_{d}' for d in range(5,9)]+['negative']
 for q in (16,64,256):
  per=q//8
  take={name:(per if name!='negative' else q//2) for name in strata}
  selected[str(q)]=[r['query_id'] for name in strata for r in groups[name][:take[name]]]
 name=strata[index%5]
 selected['1']=[groups[name][0]['query_id']]
 return {'theory_id':tid,'query_ids_by_q':selected}
def accept_graph(g,buckets):
 for old in buckets.get(ghash(g),[]):
  if set(old.edges())==set(g.edges()) or nx.is_isomorphic(g,old): return False
 return True
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True); ap.add_argument('--code-lock',type=Path,required=True); a=ap.parse_args()
 if a.out.exists(): raise SystemExit(f'refusing existing output path: {a.out}')
 from common import verify_lock
 locked=verify_lock(a.code_lock)
 if subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip(): raise SystemExit('generation requires clean frozen checkout')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 a.out.mkdir(parents=True)
 partial=a.out/'generation_partial.json'
 partial.write_text(json.dumps({'status':'GENERATION_IN_PROGRESS','source_commit':commit,'code_lock_sha256':sha(a.code_lock),'warning':'Partial confirmation outputs are unusable; do not resume or score.'},indent=2,sort_keys=True)+'\n')
 try:
  from r85_gnn_adequacy.generate_fit_dev import make_graph
  from r85_gnn_adequacy.common import sha_file as r85_sha
  checkpoint_hashes={str(s):r85_sha(R85/'models'/f'seed_{s}.pt') for s in (8517,8529,8543)}
  priors=read_prior(R84)+read_prior(R85)
  exact={tuple(sorted(g.edges())) for _,g in priors}; buckets={}
  for _,g in priors: buckets.setdefault(ghash(g),[]).append(g)
  inputs_path=a.out/'confirm_inputs.jsonl'; gold_path=a.out/'confirm_gold.jsonl'; subset_path=a.out/'timing_subsets.jsonl'
  with inputs_path.open('x') as inputs,gold_path.open('x') as gold,subset_path.open('x') as subsets:
   for ci,seed in enumerate(FIT_SEEDS):
    for gi in range(THEORIES_PER_CLUSTER):
     tid=f'r86_confirm_c{ci}_g{gi:04d}'; chosen=None
     for trial in range(MAX_TRIALS):
      rng_seed=seed*2_000_003+gi*10_000+trial
      edges,perm=make_graph(random.Random(rng_seed)); g=graph(edges); sig=tuple(sorted(g.edges()))
      if sig in exact or not accept_graph(g,buckets): continue
      groups=query_groups(tid,edges,perm); chosen=(rng_seed,trial,edges,groups); exact.add(sig); buckets.setdefault(ghash(g),[]).append(g); break
     if chosen is None: raise RuntimeError(f'no fresh graph within {MAX_TRIALS} trials: {tid}')
     rng_seed,trial,edges,groups=chosen
     queries=[q for k in sorted(groups) for q in groups[k]]
     inrow={'theory_id':tid,'seed_cluster_index':ci,'cluster_seed':seed,'graph_index':gi,'trial':trial,'rng_seed':rng_seed,'n_nodes':16,'edges':edges,'queries':[{'query_id':q['query_id'],'query_sha256':q['query_sha256'],'facts':q['facts'],'target':q['target']} for q in queries]}
     inhash=hashlib.sha256(canon(inrow)).hexdigest()
     goldrow={'theory_id':tid,'input_sha256':inhash,'generation_permutation':perm,'queries':[{'query_id':q['query_id'],'label':q['label'],'shortest_depth':q['shortest_depth'],'stratum':q['stratum']} for q in queries]}
     inputs.write(json.dumps(inrow,sort_keys=True,separators=(',',':'))+'\n'); gold.write(json.dumps(goldrow,sort_keys=True,separators=(',',':'))+'\n')
     subsets.write(json.dumps(timing_ids(tid,groups,gi),sort_keys=True,separators=(',',':'))+'\n')
  manifest={'status':'GENERATED_UNVERIFIED','study':'R86 marker vs frozen R85 GNN H3 confirmation','source_commit':commit,'license':'CC0-1.0','python':platform.python_version(),'networkx':nx.__version__,'protocol_path':'research/R86_MARKER_GNN_H3_CONFIRMATION_PLAN.md','protocol_sha256':sha(PLAN),'code_lock_sha256':sha(a.code_lock),'code_lock':locked,'checkpoint_sha256':checkpoint_hashes,'cluster_seeds':list(FIT_SEEDS),'theories':1000,'queries_per_theory':256,'confirmation_generation_supported':True,'files':{}}
  for name in ('confirm_inputs.jsonl','confirm_gold.jsonl','timing_subsets.jsonl'):
   p=a.out/name; manifest['files'][name]={'bytes':p.stat().st_size,'sha256':sha(p)}
  (a.out/'generation_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n'); partial.unlink()
  files=sorted(p for p in a.out.rglob('*') if p.is_file() and p.name!='SHA256SUMS')
  (a.out/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(a.out).as_posix()}\n' for p in files))
  print(json.dumps({'status':manifest['status'],'files':manifest['files']},indent=2))
 except BaseException as e:
  d={'status':'GENERATION_FAILED_PARTIAL_DO_NOT_USE','source_commit':commit,'code_lock_sha256':sha(a.code_lock),'error_type':type(e).__name__,'error':str(e),'traceback':traceback.format_exc(),'partial_files':{}}
  for p in sorted(a.out.rglob('*')):
   if p.is_file() and p!=partial: d['partial_files'][p.relative_to(a.out).as_posix()]={'bytes':p.stat().st_size,'sha256':sha(p)}
  partial.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n'); raise
if __name__=='__main__': main()
