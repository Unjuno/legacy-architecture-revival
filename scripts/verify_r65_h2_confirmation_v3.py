#!/usr/bin/env python3
"""Independent replay audit for R65 v3 dev extraction and student comparison."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r65_neural_to_rule'))
from model_v3 import QueryMarkedRGCN,collate_queries
from runtime import answer_queries

def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def rules(xs):return [(int(x['body1']),int(x['body2']),int(x['head'])) for x in xs]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--confirmation',required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--extraction',required=True);p.add_argument('--metrics',required=True);p.add_argument('--predictions',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--config',default='experiments/r65_neural_to_rule/configuration_v3.json');p.add_argument('--report',required=True);a=p.parse_args()
 dev=read(a.confirmation);saved=read(a.predictions);metric=json.loads(Path(a.metrics).read_text());ext=json.loads(Path(a.extraction).read_text());boot=json.loads(Path(a.bootstrap).read_text());oracle_rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads((Path(a.confirmation).parent/'oracle_rule_table.json').read_text())['rules']]
 cfg=json.loads(Path(a.config).read_text());errors=[];lookup={(int(x['seed']),x['cluster_id'],x['query_id']):x for x in saved};torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 if len(saved)!=len(dev)*8*len(cfg['teacher']['seeds']):errors.append('prediction_row_count')
 for seed in cfg['teacher']['seeds']:
  key=str(seed);rr=rules(ext['seeds'][key]['rules']);
  if rr!=oracle_rules:errors.append(f'extracted_table_not_oracle:{seed}')
  model=QueryMarkedRGCN(hidden=cfg['teacher']['width']);model.load_state_dict(torch.load(Path(a.teacher_dir)/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));model.eval();tc=sc=oc=total=0;clusters=[]
  for row in dev:
   with torch.no_grad():logits=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
   tp=[bool(float(z)>=0) for z in logits];qs=[(q['source'],q['relation'],q['target']) for q in row['queries']];sp=answer_queries(row['edges'],rr,qs);op=answer_queries(row['edges'],oracle_rules,qs);gold=[q['answer']=='TRUE' for q in row['queries']];ca=[0,0,0]
   for q,t,s,o,g in zip(row['queries'],tp,sp,op,gold):
    x=lookup.get((seed,row['cluster_id'],q['query_id']))
    if x is None:errors.append(f'missing_prediction:{seed}:{q["query_id"]}');continue
    if x['teacher']!=('TRUE' if t else 'FALSE') or x['student']!=('TRUE' if s else 'FALSE') or x['oracle']!=('TRUE' if o else 'FALSE') or x['gold']!=q['answer']:errors.append(f'prediction_mismatch:{seed}:{q["query_id"]}')
    ca[0]+=int(t==g);ca[1]+=int(s==g);ca[2]+=int(o==g)
   tc+=ca[0];sc+=ca[1];oc+=ca[2];total+=len(row['queries']);clusters.append([z/len(row['queries']) for z in ca])
  got=metric['per_seed'][key]
  for name,val in [('teacher_accuracy',tc/total),('student_accuracy',sc/total),('oracle_accuracy',oc/total)]:
   if not np.isclose(got[name],val,atol=1e-12):errors.append(f'metric_mismatch:{seed}:{name}')
  if oc!=total:errors.append(f'oracle_not_perfect:{seed}')
  if not got['rule_table_matches_oracle']:errors.append(f'rule_oracle_flag:{seed}')
  b=boot['per_seed'][key]
  if not np.allclose(got['teacher_minus_student_ci95'],b['ci95_percentile'],atol=1e-12):errors.append(f'bootstrap_ci:{seed}')
  for route in ('teacher','student','oracle'):
   tm=metric['timing'][key][route];samples=tm['latency_samples_ms']
   if len(samples)!=len(dev)*metric['timing'][key][route]['repeats']:errors.append(f'timing_sample_count:{seed}:{route}')
   if not np.isclose(tm['throughput_clusters_s'],1000/np.mean(samples),rtol=1e-10):errors.append(f'timing_throughput:{seed}:{route}')
   if not np.isclose(tm['p50_ms_per_cluster'],np.quantile(samples,.5),rtol=1e-10):errors.append(f'timing_p50:{seed}:{route}')
 out={'status':'PASS' if not errors else 'FAIL','errors':len(errors),'first_errors':errors[:50],'clusters_replayed':len(dev),'prediction_rows':len(saved),'teacher_seeds':cfg['teacher']['seeds'],'oracle_perfect':all(metric['per_seed'][str(s)]['oracle_accuracy']==1 for s in cfg['teacher']['seeds']),'source_sha256':sha(Path(__file__))};Path(a.report).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True));
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
