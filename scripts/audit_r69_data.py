#!/usr/bin/env python3
"""Independent structural and semantic audit of one R69 graph/query split."""
import argparse,hashlib,json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(ROOT))
from experiments.r65_neural_to_rule.generate_data_v3 import make_rule_table
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit_closure(edges,rules):
    outgoing={}
    for source,relation,target in edges: outgoing.setdefault((source,int(relation)),set()).add(target)
    compiled=dict(rules); result=set()
    for source,r1,middle in edges:
        for r2 in (0,1,2,3):
            for target in outgoing.get((middle,r2),()): result.add((source,compiled[(int(r1),r2)],target))
    return result
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--manifest',required=True);p.add_argument('--program-seed',type=int,choices=[6713,6733,6761],required=True);p.add_argument('--query-count',type=int,choices=[8,32,128,256],required=True);p.add_argument('--stage',choices=['development','confirmation'],required=True);p.add_argument('--output',required=True);a=p.parse_args(); data=Path(a.data); rows=[json.loads(x) for x in data.read_text().splitlines() if x]; manifest=json.loads(Path(a.manifest).read_text()); cfg=json.loads((ROOT/'experiments/r69_query_density/config.json').read_text()); errs=[]; seen_clusters=set(); entity_owner={}; counts=Counter(); pool_min={}
 expected_n=cfg['clusters'][a.stage]; q=a.query_count; per=q//8; rules=make_rule_table(a.program_seed)
 if manifest.get('data_sha256')!=sha(data) or manifest.get('stage')!=a.stage or manifest.get('program_seed')!=a.program_seed or manifest.get('query_count')!=q or manifest.get('seed')!=a.program_seed*100+cfg['split_seed_offsets'][a.stage] or manifest.get('config_sha256')!=sha(ROOT/'experiments/r69_query_density/config.json') or manifest.get('generator_sha256')!=sha(ROOT/'experiments/r69_query_density/generate_data.py') or manifest.get('data_file')!=data.name:errs.append('manifest_mismatch')
 if len(rows)!=expected_n:errs.append(f'cluster_count:{len(rows)}')
 for i,row in enumerate(rows):
  cid=row.get('cluster_id'); prefix=f'r69_p{a.program_seed}_{a.stage}_q{q}_{i:05d}'
  if cid!=prefix:errs.append(f'cluster_id:{i}')
  if cid in seen_clusters:errs.append(f'duplicate_cluster:{cid}')
  seen_clusters.add(cid)
  ents=row.get('entities',[]); es=set(ents)
  if len(ents)!=62 or len(es)!=62:errs.append(f'entity_count:{i}')
  for e in es:
   if e in entity_owner and entity_owner[e]!=cid:errs.append(f'entity_overlap:{e}')
   entity_owner[e]=cid
  edges=[tuple(e) for e in row.get('edges',[])]
  if len(edges)!=132 or len(set(edges))!=132:errs.append(f'edge_count_or_duplicates:{i}')
  if any(s not in es or t not in es or r not in range(4) or s==t for s,r,t in edges):errs.append(f'bad_edge:{i}')
  qs=row.get('queries',[])
  if len(qs)!=q:errs.append(f'query_count:{i}')
  pairs=set(); qids=set(); bal=Counter(); closure=audit_closure(edges,rules)
  for x in qs:
   s,r,t=x.get('source'),x.get('relation'),x.get('target'); key=(s,r,t)
   if s not in es or t not in es or s==t or r not in range(4,8):errs.append(f'bad_query:{i}')
   if key in pairs:errs.append(f'duplicate_pair:{i}:{key}')
   pairs.add(key)
   expected_qid=f'r69_p{a.program_seed}_{a.stage}_q{q}_{i:05d}_r{r}_q'
   qid=x.get('query_id')
   if qid in qids:errs.append(f'duplicate_qid:{i}')
   qids.add(qid)
   if not isinstance(qid,str) or not qid.startswith(expected_qid) or not qid[len(expected_qid):].isdigit():errs.append(f'bad_qid:{i}:{qid}')
   truth=key in closure; gold=x.get('answer')=='TRUE'
   if x.get('answer') not in ('TRUE','FALSE'):errs.append(f'bad_label:{i}:{key}')
   if truth!=gold:errs.append(f'label_mismatch:{i}:{key}')
   bal[(r,x.get('answer'))]+=1;counts[(r,x.get('answer'))]+=1
  for r in range(4,8):
   if bal[(r,'TRUE')]!=per or bal[(r,'FALSE')]!=per:errs.append(f'unbalanced:{i}:{r}:{dict(bal)}')
   pos=sum(1 for s,rr,t in closure if rr==r and s!=t); neg=62*61-pos; pool_min[f'{r}_positive']=min(pool_min.get(f'{r}_positive',10**9),pos);pool_min[f'{r}_negative']=min(pool_min.get(f'{r}_negative',10**9),neg)
 out={'study_id':'R69','stage':a.stage,'program_seed':a.program_seed,'query_count':q,'clusters':len(rows),'data_sha256':sha(data),'manifest_sha256':sha(a.manifest),'status':'PASS' if not errs else 'FAIL','error_count':len(errs),'first_errors':errs[:100],'label_counts':{f'{r}:{l}':v for (r,l),v in sorted(counts.items())},'minimum_pool_coverage':pool_min,'entity_namespaces_disjoint_within_split':len(entity_owner)==len(rows)*62,'oracle_use':'audit-only rule generation from registered synthetic program seed'}
 dest=Path(a.output)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({k:out[k] for k in ['study_id','stage','program_seed','query_count','status','error_count']},sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
