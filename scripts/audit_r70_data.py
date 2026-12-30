#!/usr/bin/env python3
"""Independent structural/label audit for one R70 split; oracle is audit-only."""
import argparse, hashlib, json
from collections import Counter
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def oracle(seed):
    rng=np.random.default_rng(seed); pairs=[(a,b) for a in range(4) for b in range(4)]; order=np.asarray(pairs,dtype=object)[rng.permutation(16)]
    return {tuple(map(int,p)):4+i//4 for i,p in enumerate(order)}
def closure(edges,rules):
    out={}
    for s,r,t in edges: out.setdefault((s,int(r)),set()).add(t)
    derived=set()
    for s,r1,m in edges:
        for r2 in range(4):
            for t in out.get((m,r2),()): derived.add((s,rules[(int(r1),r2)],t))
    return derived
def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',required=True); p.add_argument('--manifest',required=True); p.add_argument('--program-seed',type=int,required=True); p.add_argument('--stage',choices=['train','fit_development','development','confirmation'],required=True); p.add_argument('--query-count',type=int); p.add_argument('--report',required=True); a=p.parse_args()
    data=Path(a.data); manifest=json.loads(Path(a.manifest).read_text()); rows=[json.loads(x) for x in data.read_text().splitlines() if x]; rules=oracle(a.program_seed); errors=[]; counts=Counter(); ids=set(); entids=set()
    q=a.query_count or 8; expected_clusters={'train':6000,'fit_development':1200,'development':300,'confirmation':600}[a.stage]
    if len(rows)!=expected_clusters: errors.append('cluster_count')
    offset={'train':1,'fit_development':2,'development':92,'confirmation':93}[a.stage]
    expected_seed=a.program_seed*10+offset if a.stage in ('train','fit_development') else a.program_seed*100+offset
    if manifest.get('study_id')!='R70' or manifest.get('stage')!=a.stage or manifest.get('program_seed')!=a.program_seed or manifest.get('clusters')!=expected_clusters or manifest.get('seed')!=expected_seed or manifest.get('data_sha256')!=sha(data) or manifest.get('config_sha256')!=sha(ROOT/'experiments/r70_new_program/config.json') or manifest.get('generator_sha256')!=sha(ROOT/'experiments/r70_new_program/generate.py') or manifest.get('source_generator_sha256')!=sha(ROOT/'experiments/r65_neural_to_rule/generate_data_v3.py'): errors.append('manifest_identity_hash_or_source')
    if a.stage=='train':
        oracle_path=Path(a.manifest).parent/'oracle_rule_table.json'
        if not oracle_path.is_file() or manifest.get('oracle_rule_table_sha256')!=sha(oracle_path): errors.append('oracle_manifest_hash')
        else:
            oracle_rows=json.loads(oracle_path.read_text()).get('rules',[]); got={(int(x['body1']),int(x['body2'])):int(x['head']) for x in oracle_rows}
            if got!=rules: errors.append('oracle_table_mismatch')
    if manifest.get('data_file')!=data.name or (a.stage in ('train','fit_development') and manifest.get('queries_per_cluster')!=8) or (a.stage in ('development','confirmation') and (manifest.get('query_count')!=q or manifest.get('entities_per_graph')!=62 or manifest.get('edges_per_graph')!=132)): errors.append('manifest_query_or_graph_shape')
    for i,row in enumerate(rows):
        entities=row.get('entities',[]); eset=set(entities); edges=[tuple(e) for e in row.get('edges',[])]; queries=row.get('queries',[])
        if len(eset)!=len(entities): errors.append(f'duplicate_entities:{i}')
        if a.stage in ('train','fit_development'):
            lo,hi=([16,24] if a.stage=='train' else [24,40])
            if len(entities) not in range(lo,hi,2): errors.append(f'fit_entity_count:{i}')
            if len(edges)!=2*len(entities)+8: errors.append(f'train_edge_count:{i}')
        elif len(entities)!=62 or len(edges)!=132: errors.append(f'fixed_graph_shape:{i}')
        if len(set(edges))!=len(edges) or any(s not in eset or t not in eset or s==t or r not in range(4) for s,r,t in edges): errors.append(f'bad_edges:{i}')
        cid=row.get('cluster_id')
        expected_cid=f"r70_p{a.program_seed}_{a.stage}"+(f"_q{q}" if a.stage not in ('train','fit_development') else '')+f"_{i:05d}"
        if cid!=expected_cid: errors.append(f'cluster_id:{i}')
        if cid in ids: errors.append(f'duplicate_cluster:{i}')
        ids.add(cid)
        if any(e in entids for e in entities): errors.append(f'entity_namespace_overlap:{i}')
        entids.update(entities)
        if len(queries)!=q: errors.append(f'query_count:{i}')
        bal=Counter(); seen=set(); truth=closure(edges,rules)
        seen_qids=set()
        for x in queries:
            key=(x.get('source'),x.get('relation'),x.get('target')); label=x.get('answer')
            if key in seen: errors.append(f'duplicate_query:{i}')
            seen.add(key)
            qid=x.get('query_id')
            if not isinstance(qid,str) or qid in seen_qids or not qid.startswith(str(cid)+'_'): errors.append(f'duplicate_or_invalid_query_id:{i}')
            seen_qids.add(qid)
            if key[0] not in eset or key[2] not in eset or key[0]==key[2] or key[1] not in range(4,8) or label not in ('TRUE','FALSE'): errors.append(f'bad_query:{i}')
            if (key in truth)!=(label=='TRUE'): errors.append(f'label_mismatch:{i}')
            bal[(key[1],label)]+=1; counts[(key[1],label)]+=1
        for r in range(4,8):
            if a.stage in ('train','fit_development'): expected={'TRUE':1,'FALSE':1}
            else: expected={'TRUE':q//8,'FALSE':q//8}
            if bal[(r,'TRUE')]!=expected['TRUE'] or bal[(r,'FALSE')]!=expected['FALSE']: errors.append(f'imbalance:{i}:{r}')
    out={'study_id':'R70','stage':a.stage,'program_seed':a.program_seed,'query_count':q,'clusters':len(rows),'data_sha256':sha(data),'manifest_sha256':sha(a.manifest),'status':'PASS' if not errors else 'FAIL','error_count':len(errors),'first_errors':errors[:100],'label_counts':{f'{r}:{l}':n for (r,l),n in sorted(counts.items())},'oracle_use':'independent seed-reconstructed truth used only for audit'}
    dest=Path(a.report)
    if dest.exists(): raise FileExistsError(dest)
    dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n'); print(json.dumps({k:out[k] for k in ('study_id','stage','program_seed','query_count','status','error_count')},sort_keys=True))
    if errors: raise SystemExit(1)
if __name__=='__main__': main()
