#!/usr/bin/env python3
"""Independent audit for R86 inputs/gold/checkpoint isolation; no model imports."""
from __future__ import annotations
import argparse,hashlib,json,random,sys
from collections import defaultdict,deque
from pathlib import Path
import networkx as nx
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'experiments'))
from common import ROOT,sha,verify_lock,verify_checkpoint_set
from r85_gnn_adequacy.generate_fit_dev import make_graph
SEEDS=(186111,186113,186117,186119,186129)
STRATA=('negative','positive_depth_5','positive_depth_6','positive_depth_7','positive_depth_8')
def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def read_rows(p): return [json.loads(x) for x in p.read_text().splitlines()]
def graph(edges):
 g=nx.DiGraph(); g.add_nodes_from(range(16)); g.add_edges_from((a,b) for a,b in edges); return g
def whash(g): return nx.weisfeiler_lehman_graph_hash(g,iterations=4,digest_size=16)
def bfs(edges,facts):
 adj=[[] for _ in range(16)]
 for a,b in edges: adj[a].append(b)
 d=[None]*16; q=deque()
 for f in facts:
  if d[f] is None: d[f]=0;q.append(f)
 while q:
  x=q.popleft()
  for y in adj[x]:
   if d[y] is None: d[y]=d[x]+1;q.append(y)
 return d
def query_identity(tid,facts,target):
 body={'facts':sorted(facts),'target':target};qh=hashlib.sha256(canonical(body)).hexdigest()
 return hashlib.sha256(f'{tid}:{qh}'.encode()).hexdigest(),qh

def expected_query_ids(tid,edges,perm):
 groups={}
 for depth in range(5,9):
  candidates=[]
  for source_index in range(9-depth):
   target=perm[source_index+depth]
   for mask in range(128):
    facts=sorted([perm[source_index]]+[perm[9+k] for k in range(7) if mask&(1<<k)])
    if bfs(edges,facts)[target]==depth:
     qid,qh=query_identity(tid,facts,target);candidates.append((qh,qid))
  groups[f'positive_depth_{depth}']=[qid for _,qid in sorted(candidates)[:32]]
  if len(candidates)<32:raise ValueError(f'insufficient reconstructed depth-{depth} queries {tid}')
 negatives=[]
 for mask in range(1,128):
  facts=sorted(perm[9+k] for k in range(7) if mask&(1<<k))
  for target_index in range(9):
   target=perm[target_index]
   if bfs(edges,facts)[target] is None:
    qid,qh=query_identity(tid,facts,target);negatives.append((qh,qid))
 if len(negatives)<128:raise ValueError(f'insufficient reconstructed negative queries {tid}')
 groups['negative']=[qid for _,qid in sorted(negatives)[:128]]
 return groups

def marker(edges,facts,target):
 reach=[1<<i for i in range(16)]
 for a,b in edges: reach[a]|=1<<b
 changed=True
 while changed:
  changed=False
  for a in range(16):
   expanded=reach[a]; pending=reach[a]
   while pending:
    bit=pending&-pending; pending^=bit; expanded|=reach[bit.bit_length()-1]
   if expanded!=reach[a]: reach[a]=expanded;changed=True
 return int(any(reach[f]&(1<<target) for f in facts))
def prior(root):
 sums=root/'SHA256SUMS'
 if not sums.is_file(): raise ValueError(f'missing topology reference checksums: {root}')
 for line in sums.read_text().splitlines():
  h,n=line.split('  ',1);p=root/n
  if not p.is_file() or sha(p)!=h: raise ValueError(f'topology reference checksum mismatch {root}/{n}')
 if any(not (root/name).is_file() for name in ('fit.jsonl','dev.jsonl')): raise ValueError(f'missing fit/dev topology reference: {root}')
 out=[]
 for name in ('fit.jsonl','dev.jsonl'):
  p=root/name
  if p.exists():
   for line in p.read_text().splitlines():
    r=json.loads(line);out.append((r['theory_id'],graph(r['edges'])))
 return out
def check_archive_sums(root):
 names=set()
 for line in (root/'SHA256SUMS').read_text().splitlines():
  h,n=line.split('  ',1)
  if n in names or n=='SHA256SUMS': raise ValueError('bad checksum manifest')
  names.add(n);p=root/n
  if not p.is_file() or sha(p)!=h: raise ValueError(f'archive checksum mismatch {n}')
 actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.name!='SHA256SUMS'}
 if names!=actual: raise ValueError('archive checksum coverage mismatch')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--code-lock',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args()
 lock=verify_lock(a.code_lock); paths=verify_checkpoint_set(lock); check_archive_sums(a.archive)
 m=json.loads((a.archive/'generation_manifest.json').read_text())
 if m['status']!='GENERATED_UNVERIFIED' or m['code_lock_sha256']!=sha(a.code_lock) or m['protocol_sha256']!=lock['research/R86_MARKER_GNN_H3_CONFIRMATION_PLAN.md'] or m['confirmation_generation_supported'] is not True: raise ValueError('generation manifest mismatch')
 if m.get('license')!='CC0-1.0' or m.get('theories')!=1000 or m.get('queries_per_theory')!=256 or m.get('cluster_seeds')!=list(SEEDS) or m.get('code_lock')!=lock: raise ValueError('generation manifest study/lock metadata mismatch')
 if set(m.get('files',{}))!={'confirm_inputs.jsonl','confirm_gold.jsonl','timing_subsets.jsonl'}: raise ValueError('generation manifest file set mismatch')
 for name,record in m.get('files',{}).items():
  p=a.archive/name
  if not p.is_file() or p.stat().st_size!=record.get('bytes') or sha(p)!=record.get('sha256'): raise ValueError(f'generation manifest file mismatch {name}')
 for s,p in paths.items():
  if m['checkpoint_sha256'].get(str(s))!=sha(p): raise ValueError(f'checkpoint mismatch seed {s}')
 inputs=read_rows(a.archive/'confirm_inputs.jsonl');gold=read_rows(a.archive/'confirm_gold.jsonl');subsets=read_rows(a.archive/'timing_subsets.jsonl')
 if not (len(inputs)==len(gold)==len(subsets)==1000): raise ValueError('theory count mismatch')
 priors=prior(ROOT/'results/r84_fit_dev_20261207_r1')+prior(ROOT/'results/r85_graph_equivariant_adequacy_20261207_r1')
 buckets=defaultdict(list); exact={}
 for tid,g in priors:
  buckets[whash(g)].append((tid,g));exact.setdefault(tuple(sorted(g.edges())),tid)
 counts={s:0 for s in STRATA}; ids=set(); query_total=0; compared=0
 for idx,(row,goldrow,subset) in enumerate(zip(inputs,gold,subsets)):
  ci,gi=divmod(idx,200); tid=f'r86_confirm_c{ci}_g{gi:04d}'
  if row.get('theory_id')!=tid or goldrow.get('theory_id')!=tid or subset.get('theory_id')!=tid: raise ValueError(f'id/order mismatch row {idx}')
  if set(row)!={'theory_id','seed_cluster_index','cluster_seed','graph_index','trial','rng_seed','n_nodes','edges','queries'} or set(goldrow)!={'theory_id','input_sha256','generation_permutation','queries'}: raise ValueError(f'input/gold schema contains unexpected fields {tid}')
  if row.get('seed_cluster_index')!=ci or row.get('cluster_seed')!=SEEDS[ci] or row.get('graph_index')!=gi or row.get('n_nodes')!=16: raise ValueError(f'cluster metadata mismatch {tid}')
  trial=row.get('trial')
  if not isinstance(trial,int) or not 0<=trial<1000 or row.get('rng_seed')!=SEEDS[ci]*2_000_003+gi*10_000+trial: raise ValueError(f'rng seed mismatch {tid}')
  edges=row.get('edges'); perm=goldrow.get('generation_permutation')
  expected_edges,expected_perm=make_graph(random.Random(row['rng_seed']))
  if edges!=expected_edges or perm!=expected_perm or sorted(perm)!=list(range(16)): raise ValueError(f'graph/seed/permutation reproduction mismatch {tid}')
  g=graph(edges)
  if edges!=sorted(edges) or len(edges)!=len({tuple(e) for e in edges}) or any(a==b or a not in range(16) or b not in range(16) for a,b in edges): raise ValueError(f'edge contract {tid}')
  sig=tuple(sorted(g.edges()))
  if sig in exact: raise ValueError(f'exact duplicate topology {tid}/{exact[sig]}')
  for oldid,old in buckets[whash(g)]:
   compared+=1
   if nx.is_isomorphic(g,old): raise ValueError(f'isomorphic topology {tid}/{oldid}')
  buckets[whash(g)].append((tid,g));exact[sig]=tid
  qs=row.get('queries',[]); gs=goldrow.get('queries',[])
  if len(qs)!=256 or len(gs)!=256: raise ValueError(f'query count {tid}')
  if hashlib.sha256(canonical(row)).hexdigest()!=goldrow.get('input_sha256'): raise ValueError(f'input hash mismatch {tid}')
  qids=set(); bystratum=defaultdict(list)
  for q,z in zip(qs,gs):
   if q.get('query_id')!=z.get('query_id') or set(q)!={'query_id','query_sha256','facts','target'} or set(z)!={'query_id','label','shortest_depth','stratum'}: raise ValueError(f'input/gold identity mismatch {tid}')
   if q['query_id'] in ids or q['query_id'] in qids: raise ValueError(f'duplicate query id {tid}')
   qids.add(q['query_id']);facts=q['facts'];target=q['target']
   if not facts or facts!=sorted(set(facts)) or target not in range(16) or any(n not in range(16) for n in facts): raise ValueError(f'query input invalid {tid}')
   body={'facts':facts,'target':target};qh=hashlib.sha256(canonical(body)).hexdigest()
   if q['query_sha256']!=qh or q['query_id']!=hashlib.sha256(f'{tid}:{qh}'.encode()).hexdigest(): raise ValueError(f'query hash mismatch {tid}')
   depth=bfs(edges,facts)[target];label=int(depth is not None);stratum='negative' if depth is None else f'positive_depth_{depth}'
   if z.get('label')!=label or z.get('shortest_depth')!=depth or z.get('stratum')!=stratum or marker(edges,facts,target)!=label: raise ValueError(f'BFS/gold/marker mismatch {tid}/{q["query_id"]}')
   if stratum not in STRATA: raise ValueError(f'unexpected stratum {stratum}')
   bystratum[stratum].append(q['query_id']);counts[stratum]+=1;query_total+=1
  if {s:len(v) for s,v in bystratum.items()}!={'positive_depth_5':32,'positive_depth_6':32,'positive_depth_7':32,'positive_depth_8':32,'negative':128}: raise ValueError(f'stratum balance mismatch {tid}')
  reconstructed=expected_query_ids(tid,edges,perm)
  if {name:set(values) for name,values in bystratum.items()}!={name:set(values) for name,values in reconstructed.items()}: raise ValueError(f'candidate enumeration/hash selection mismatch {tid}')
  for name,ordered_ids in bystratum.items():
   hashes=[next(q['query_sha256'] for q in qs if q['query_id']==qid) for qid in ordered_ids]
   if hashes!=sorted(hashes): raise ValueError(f'query hash order mismatch {tid}/{name}')
  if set(subset)!={'theory_id','query_ids_by_q'}: raise ValueError(f'timing subset schema mismatch {tid}')
  allowed=subset.get('query_ids_by_q',{})
  if set(allowed)!={'1','16','64','256'}: raise ValueError(f'timing subset keys mismatch {tid}')
  for q in (16,64):
   cells=defaultdict(int)
   for qid in allowed[str(q)]:
    if qid not in qids: raise ValueError('subset contains unknown query')
    z=next(z for z in gs if z['query_id']==qid);cells[z['stratum']]+=1
   per=q//8
   if cells!={'positive_depth_5':per,'positive_depth_6':per,'positive_depth_7':per,'positive_depth_8':per,'negative':q//2}: raise ValueError(f'Q{q} balance mismatch {tid}')
   expected_ids=[qid for name in ('positive_depth_5','positive_depth_6','positive_depth_7','positive_depth_8') for qid in bystratum[name][:per]]+bystratum['negative'][:q//2]
   if allowed[str(q)]!=expected_ids: raise ValueError(f'Q{q} subset ordering/selection mismatch {tid}')
  expected_256=[qid for name in ('positive_depth_5','positive_depth_6','positive_depth_7','positive_depth_8') for qid in bystratum[name]]+bystratum['negative']
  if allowed['256']!=expected_256: raise ValueError(f'Q256 subset mismatch {tid}')
  q1_strata=('positive_depth_5','positive_depth_6','positive_depth_7','positive_depth_8','negative')
  expected_q1=q1_strata[gi%5]
  q1=next((z['stratum'] for z in gs if z['query_id'] in set(allowed['1'])),None)
  if len(allowed['1'])!=1 or allowed['1'][0]!=bystratum[expected_q1][0] or q1!=expected_q1: raise ValueError(f'Q1 subset invalid {tid}')
  ids.update(qids)
 report={'status':'PASS_R86_CONFIRM_DATA_AUDIT','theories':len(inputs),'queries':query_total,'stratum_counts':counts,'r84_r85_topology_reference_count':len(priors),'isomorphism_same_wl_bucket_comparisons':compared,'checkpoint_sha256':{str(s):sha(p) for s,p in paths.items()},'data_hashes':{n:sha(a.archive/n) for n in ('confirm_inputs.jsonl','confirm_gold.jsonl','timing_subsets.jsonl')},'code_lock_sha256':sha(a.code_lock),'oracle':'independent stdlib BFS plus independent integer-bitset fixed-point closure','status_note':'No route predictions or confirmation outcomes inspected.'}
 a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('data_hashes',)},indent=2))
if __name__=='__main__':main()
