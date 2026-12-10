#!/usr/bin/env python3
"""Data-free parser/executor/decoder wiring smoke; no model predictions or metrics."""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for p in (ROOT,ROOT/'scripts'):
 if str(p) not in sys.path:sys.path.insert(0,str(p))
from experiments.r104_role_aware_pooling.generate_fit import build_cluster
from experiments.r104_role_aware_pooling.score_development import compile_parsers,parse_rule,parse_query,execute,edges_from_predictions,answer_strata

def main():
 manifest=json.loads((ROOT/'experiments/r104_role_aware_pooling/template_manifest_v3.json').read_text());rules,queries=compile_parsers(manifest);checks=[]
 for index in (0,24):
  row=build_cluster(index,manifest);body1,body2,head=row['schema'];row['rule']['text']=manifest['rule_templates'][8].format(p1=body1,p2=body2,p3=head);row['rule']['template_id']=8;rule=parse_rule(row['rule']['text'],rules);expected=(body1,body2,head)
  assert rule==expected
  for q in row['queries']:
   q['template_id']=8 if q['answer']=='TRUE' else 9;q['text']=manifest['query_templates'][q['template_id']].format(p=q['predicate'],a=q['source'],b=q['target'])
  parsed=[parse_query(q['text'],queries) for q in row['queries']]
  for q,p in zip(row['queries'],parsed):assert p==(q['predicate'],q['source'],q['target'])
  edges=[(f['relation'],f['source'],f['target']) for f in row['facts']]
  answers=execute(edges,rule,parsed);truth={q['answer']:a for q,a in zip(row['queries'],answers)}
  assert truth=={'TRUE':True,'UNKNOWN':False}
  predicted=[{'relation':f['relation'],'source_first':f['source_first']} for f in row['facts']]
  decoded=edges_from_predictions(row,predicted)
  assert set(decoded)==set(edges)
  checks.append({'index':index,'orientation':row['orientation'],'facts':len(edges),'answers':truth})
 strata=answer_strata([build_cluster(0,manifest)],{'fixture':{'seed': [1.0]}})
 assert 'fixture' in strata
 print(json.dumps({'status':'PASS_SCORING_MECHANICS_ONLY','fixtures':checks,'decoder_gold_edges_used_only_as_static_fixture':True,'predictions_produced':False,'fit_or_dev_metrics_computed':False,'model_inference':False},indent=2,sort_keys=True))
if __name__=='__main__':main()
