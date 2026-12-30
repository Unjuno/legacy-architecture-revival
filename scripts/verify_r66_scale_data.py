#!/usr/bin/env python3
"""Independent R66 data/label audit (uses quadratic closure work, not quadratic allocation)."""
import argparse,collections,hashlib,json
from pathlib import Path
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def closure(edges,rules):
    by={}
    for s,r,t in edges: by.setdefault((s,int(r)),[]).append(t)
    out=set()
    for s,r,m in edges:
        for r2 in range(4):
            for t in by.get((m,r2),()): out.add((s,rules[(int(r),r2)],t))
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--data-dir',required=True);p.add_argument('--config',default='experiments/r65_neural_to_rule/r66_scale_config.json');p.add_argument('--generator',default='experiments/r65_neural_to_rule/generate_r66_scale.py');p.add_argument('--report',required=True);a=p.parse_args();root=Path(a.data_dir);cfg=json.loads(Path(a.config).read_text());m=json.loads((root/'manifest.json').read_text());errs=[]
    for k,v in [('config_sha256',sha(a.config)),('generator_sha256',sha(a.generator)),('data_sha256',sha(root/'scale.jsonl')),('oracle_sha256',sha(root/'oracle_rule_table.json'))]:
        if m.get(k)!=v: errs.append(k+'_mismatch')
    if m.get('study_id')!='R66' or m.get('stage')!='scale_data' or m.get('data_seed')!=cfg['data_seed'] or m.get('hidden_program_seed')!=cfg['hidden_program_seed'] or m.get('entity_counts')!=cfg['entity_counts'] or m.get('rows')!=cfg['rows_per_size']*len(cfg['entity_counts']):errs.append('manifest_specification')
    rows=read(root/'scale.jsonl'); oracle=json.loads((root/'oracle_rule_table.json').read_text());rules={(int(x['body1']),int(x['body2'])):int(x['head']) for x in oracle['rules']};expected={(a,b) for a in range(4) for b in range(4)}
    if set(rules)!=expected or collections.Counter(rules.values())!={4:4,5:4,6:4,7:4}: errs.append('oracle_structure')
    per=collections.Counter();ids=set();entities=set();queries=set(); prior=set()
    for i,row in enumerate(rows):
        n=len(row['entities']);per[n]+=1;cid=row['cluster_id'];es=set(row['entities']);edges=[tuple(x) for x in row['edges']];edge_set=set(edges);qs=row['queries']
        if cid in ids:errs.append(f'duplicate_cluster:{i}')
        ids.add(cid)
        if row.get('split')!='scale' or n not in cfg['entity_counts'] or len(es)!=n:errs.append(f'row_shape:{i}')
        if entities.intersection(es) or any(not e.startswith('r66scale_') for e in es):errs.append(f'entity_isolation:{i}')
        entities.update(es)
        if len(edges)!=2*n+8 or len(edge_set)!=len(edges):errs.append(f'edge_count:{i}')
        if any(s not in es or t not in es or s==t or int(r) not in range(4) for s,r,t in edges):errs.append(f'edge_value:{i}')
        # All four derived heads must have a visibly disjoint witness path.
        witnesses=row.get('witnesses',[]);used=set();witness_edges=set()
        if len(witnesses)!=4:errs.append(f'witness_count:{i}')
        for w in witnesses:
            s,m,t=w['source'],w['middle'],w['target'];r1=int(w['body1']);r2=int(w['body2']);h=int(w['head'])
            if h not in range(4,8) or rules.get((r1,r2))!=h or len({s,m,t})!=3 or used.intersection({s,m,t}):errs.append(f'witness_shape:{i}:{h}')
            if (s,r1,m) not in edge_set or (m,r2,t) not in edge_set:errs.append(f'witness_edges:{i}:{h}')
            used.update((s,m,t));witness_edges.update(((s,r1,m),(m,r2,t)))
        if {int(w['head']) for w in witnesses}!=set(range(4,8)):errs.append(f'witness_heads:{i}')
        distractors=[e for e in edge_set if e not in witness_edges]
        dc=collections.Counter(int(e[1]) for e in distractors)
        if dc!={r:n//2 for r in range(4)}:errs.append(f'distractor_balance:{i}')
        truth=closure(edge_set,rules);balance=collections.Counter((int(q['relation']),q['answer']) for q in qs)
        for h in range(4,8):
            if not any(r==h and s!=t for s,r,t in truth):errs.append(f'missing_witness:{i}:{h}')
        if len(qs)!=8:errs.append(f'query_count:{i}')
        for q in qs:
            if q['query_id'] in queries:errs.append(f'duplicate_query:{i}')
            queries.add(q['query_id']);rel=int(q['relation']);actual=(q['source'],rel,q['target']) in truth
            if q['source'] not in es or q['target'] not in es or q['source']==q['target'] or rel not in range(4,8):errs.append(f'query_value:{i}')
            if actual!=(q['answer']=='TRUE'):errs.append(f'label:{i}:{q["query_id"]}')
        if any(balance[(r,a)]!=1 for r in range(4,8) for a in ('TRUE','FALSE')):errs.append(f'query_balance:{i}')
    if any(per[n]!=cfg['rows_per_size'] for n in cfg['entity_counts']):errs.append('size_strata')
    out={'study_id':'R66','status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:100],'rows':len(rows),'clusters_by_entity_count':dict(sorted(per.items())),'queries':sum(len(x['queries']) for x in rows),'unique_entities':len(entities),'source_sha256':sha(a.generator),'data_sha256':sha(root/'scale.jsonl')};Path(a.report).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
    if errs:raise SystemExit(1)
if __name__=='__main__':main()
