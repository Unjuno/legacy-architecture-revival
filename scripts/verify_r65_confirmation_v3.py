#!/usr/bin/env python3
"""Independent structural/label audit for sealed R65 v3 confirmation data."""
import argparse,collections,hashlib,json
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def closure(edges,rules):
 out=set()
 for s,r1,m in edges:
  for m2,r2,t in edges:
   if m==m2:out.add((s,rules[(int(r1),int(r2))],t))
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--data-dir',required=True);p.add_argument('--prior-data',required=True);p.add_argument('--config',default='experiments/r65_neural_to_rule/configuration_v3.json');p.add_argument('--generator',default='experiments/r65_neural_to_rule/generate_confirmation_v3.py');p.add_argument('--report',required=True);a=p.parse_args();root=Path(a.data_dir);cfg=json.loads(Path(a.config).read_text());man=json.loads((root/'data_manifest.json').read_text());errs=[]
 if cfg['version']!=3 or man.get('protocol_version')!=3:errs.append('version')
 if man.get('stage')!='confirmation' or not man.get('confirmation_generated'):errs.append('manifest_stage')
 if man.get('config_sha256')!=sha(a.config):errs.append('config_hash')
 if man.get('generator_sha256')!=sha(a.generator):errs.append('generator_hash')
 oracle=json.loads((root/'oracle_rule_table.json').read_text());rl=oracle['rules'];rules={(int(x['body1']),int(x['body2'])):int(x['head']) for x in rl}
 if set(rules)!= {(x,y) for x in range(4) for y in range(4)}:errs.append('oracle_pairs')
 if collections.Counter(rules.values())!={4:4,5:4,6:4,7:4}:errs.append('oracle_head_balance')
 rows=read(root/'confirmation.jsonl');prior=Path(a.prior_data); prior_entities=set()
 for splitfile in ('train.jsonl','development.jsonl'):
  for prior_row in read(prior/splitfile): prior_entities.update(prior_row['entities'])
 spec=cfg['splits']['confirmation_reserved'];summary={'clusters':len(rows),'queries':0,'labels':collections.Counter(),'entity_min':99,'entity_max':0,'facts_min':999,'facts_max':0};seen_ids=set();seen_entities=set();seen_queries=set()
 if len(rows)!=spec['clusters']:errs.append('cluster_count')
 if man.get('splits',{}).get('confirmation',{}).get('sha256')!=sha(root/'confirmation.jsonl'):errs.append('data_hash')
 if man.get('oracle_rule_table_sha256')!=sha(root/'oracle_rule_table.json'):errs.append('oracle_hash')
 for i,row in enumerate(rows):
  cid=row['cluster_id'];ents=row['entities'];es=set(ents);edge_set=set(tuple(x) for x in row['edges']);qs=row['queries'];summary['queries']+=len(qs);summary['entity_min']=min(summary['entity_min'],len(ents));summary['entity_max']=max(summary['entity_max'],len(ents));summary['facts_min']=min(summary['facts_min'],len(edge_set));summary['facts_max']=max(summary['facts_max'],len(edge_set))
  if cid in seen_ids:errs.append(f'duplicate_cluster:{i}')
  seen_ids.add(cid)
  if row.get('split')!='confirmation':errs.append(f'split:{i}')
  if not int(spec['entities_half_open'][0])<=len(ents)<int(spec['entities_half_open'][1]) or len(ents)%2 or len(set(ents))!=len(ents):errs.append(f'entity_count:{i}')
  if any(not str(e).startswith('r65v3cf_') for e in ents):errs.append(f'namespace:{i}')
  if seen_entities.intersection(ents):errs.append(f'entity_reuse:{i}')
  if prior_entities.intersection(ents):errs.append(f'prior_split_entity_reuse:{i}')
  seen_entities.update(ents)
  if any(s not in es or t not in es or s==t or int(r) not in range(4) for s,r,t in edge_set):errs.append(f'edge_value:{i}')
  if len(edge_set)!=len(row['edges']) or len(edge_set)!=2*len(ents)+8:errs.append(f'edge_count:{i}')
  truth=closure(edge_set,rules);byrel=collections.Counter();labels=collections.Counter()
  if len(qs)!=8:errs.append(f'query_count:{i}')
  for q in qs:
   qid=q['query_id'];rel=int(q['relation']);answer=q['answer'];summary['labels'][answer]+=1;labels[(rel,answer)]+=1;byrel[rel]+=1
   if qid in seen_queries:errs.append(f'duplicate_query:{i}')
   seen_queries.add(qid)
   if q['source'] not in es or q['target'] not in es or q['source']==q['target'] or rel not in range(4,8):errs.append(f'query_value:{i}')
   expected=(q['source'],rel,q['target']) in truth
   if expected!=(answer=='TRUE'):errs.append(f'closure_label:{i}:{qid}')
  if any(byrel[r]!=2 or labels[(r,'TRUE')]!=1 or labels[(r,'FALSE')]!=1 for r in range(4,8)):errs.append(f'query_balance:{i}')
 summary['labels']=dict(summary['labels']);summary['entity_ids']=len(seen_entities)
 out={'status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:50],'stage':'confirmation','confirmation_generated':True,'config_sha256':sha(a.config),'generator_sha256':sha(a.generator),'oracle_rule_table_sha256':sha(root/'oracle_rule_table.json'),'data_sha256':sha(root/'confirmation.jsonl'),'summary':summary,'prior_train_development_entity_overlap':len(prior_entities.intersection(seen_entities))}
 Path(a.report).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True));
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
