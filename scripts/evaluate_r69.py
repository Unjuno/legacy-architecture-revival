#!/usr/bin/env python3
"""Score one registered R69 program/stage/query-count split with full route timing."""
import argparse,hashlib,json,os,platform,sys,time
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r69_query_density'))
from routes import load_table,marker,load_mlp,mlp_predict
CFG=ROOT/'experiments/r69_query_density/config.json';ART=ROOT/'results/r68_classical_mlp_h3_20261206_r1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',choices=['development','confirmation'],required=True);p.add_argument('--program-seed',type=int,choices=[6713,6733,6761],required=True);p.add_argument('--query-count',type=int,choices=[8,32,128,256],required=True);p.add_argument('--data',required=True);p.add_argument('--audit',required=True);p.add_argument('--output-dir',required=True);a=p.parse_args();cfg=json.loads(CFG.read_text());data=Path(a.data);audit=json.loads(Path(a.audit).read_text());out=Path(a.output_dir)
 if any(out.glob('*')):raise FileExistsError(f'refusing overwrite {out}')
 if audit.get('status')!='PASS' or audit.get('data_sha256')!=sha(data) or audit.get('program_seed')!=a.program_seed or audit.get('query_count')!=a.query_count or audit.get('stage')!=a.stage:raise RuntimeError('requires passing exact R69 data audit')
 rows=[json.loads(x) for x in data.read_text().splitlines() if x];raw=data.read_text().splitlines();out.mkdir(parents=True,exist_ok=True)
 artifact=cfg['r68_artifacts'][str(a.program_seed)]; seed_metrics={};prediction_files={};all_timing={}; torch_version=None
 for si,seed in enumerate(cfg['model_seeds']):
  table_path=ART/f'extraction/program_{a.program_seed}/runtime_tables/rules_seed{seed}.json';mlp_path=ART/f'mlp/program_{a.program_seed}/models/mlp_seed{seed}.pt'
  if sha(table_path)!=artifact['table_sha256'] or sha(mlp_path)!=artifact['mlp_sha256'][str(seed)]:raise RuntimeError(f'R68 artifact hash mismatch: program {a.program_seed}, seed {seed}')
  load_t0=time.perf_counter_ns();rules=load_table(table_path);marker_load_ms=(time.perf_counter_ns()-load_t0)/1e6
  load_t0=time.perf_counter_ns();model=load_mlp(mlp_path);mlp_load_ms=(time.perf_counter_ns()-load_t0)/1e6
  try:
   import torch;torch_version=torch.__version__
  except Exception:torch_version='unavailable'
  seed_predictions=[];preds_by_route={'marker':[],'mlp':[]};cluster_acc={'marker':[],'mlp':[]}; timing={r:[] for r in ('marker','mlp')}; cluster_timing={r:[[] for _ in rows] for r in ('marker','mlp')}
  def call(route,line):
   row=json.loads(line)
   return marker(row['edges'],row['queries'],rules) if route=='marker' else mlp_predict(row,model)
  for line in raw[:min(cfg['runtime']['warmup_requests'],len(raw))]:
   call('marker',line);call('mlp',line)
  order=('marker','mlp')
  for rep in range(cfg['runtime']['timing_repeats']):
   for i,line in enumerate(raw):
    first=(i+rep)%2; routes=(order[first],order[1-first]); vals={}
    for route in routes:
     t0=time.perf_counter_ns();vals[route]=call(route,line);elapsed=(time.perf_counter_ns()-t0)/1e6
     timing[route].append(elapsed);cluster_timing[route][i].append(elapsed)
    if rep==0:
     row=json.loads(line);gold=[q['answer']=='TRUE' for q in row['queries']]
     for route in order:
      pred=vals[route];preds_by_route[route].extend(pred);cluster_acc[route].append(float(np.mean(np.asarray(pred)==np.asarray(gold))))
      for q,y in zip(row['queries'],pred):seed_predictions.append({'seed':seed,'cluster_id':row['cluster_id'],'query_id':q['query_id'],'gold':q['answer'],'route':route,'prediction':'TRUE' if y else 'FALSE'})
  # timing includes JSON parse + graph/entity/feature preparation + executor + answers for every query
  seed_metrics[str(seed)]={}
  for route in order:
   acc=float(np.mean(np.asarray(preds_by_route[route])==np.asarray([q['answer']=='TRUE' for row in rows for q in row['queries']])))
   xs=timing[route];seed_metrics[str(seed)][route]={'accuracy':acc,'cluster_accuracy':cluster_acc[route],'artifact_bytes':table_path.stat().st_size if route=='marker' else mlp_path.stat().st_size,'artifact_sha256':sha(table_path if route=='marker' else mlp_path),'artifact_load_ms':marker_load_ms if route=='marker' else mlp_load_ms,'timing_ms':{'samples':xs,'mean':float(np.mean(xs)),'p50':float(np.median(xs)),'p95':float(np.quantile(xs,.95)),'throughput_graphs_s':1000/float(np.mean(xs)),'cluster_samples_ms':cluster_timing[route]}}
  all_timing[str(seed)]={r:seed_metrics[str(seed)][r]['timing_ms'] for r in order}
  pred_path=out/f'route_predictions_seed{seed}.jsonl'
  if pred_path.exists():raise FileExistsError(pred_path)
  pred_path.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in seed_predictions))
  prediction_files[str(seed)]={'path':pred_path.name,'rows':len(seed_predictions),'sha256':sha(pred_path)}
 # Raw per-seed predictions are flushed before advancing to the next seed.
 report={'study_id':'R69','stage':a.stage,'program_seed':a.program_seed,'query_count':a.query_count,'data_sha256':sha(data),'audit_sha256':sha(a.audit),'config_sha256':sha(CFG),'evaluation_source_sha256':sha(Path(__file__)),'routes_source_sha256':sha(Path(__file__).parents[1]/'experiments/r69_query_density/routes.py'),'artifact_hashes':{str(s):{'table':cfg['r68_artifacts'][str(a.program_seed)]['table_sha256'],'mlp':cfg['r68_artifacts'][str(a.program_seed)]['mlp_sha256'][str(s)]} for s in cfg['model_seeds']},'rows':len(rows),'queries_per_graph':a.query_count,'predictions_per_route':len(rows)*a.query_count,'prediction_shards':prediction_files,'total_prediction_rows':sum(x['rows'] for x in prediction_files.values()),'per_seed':seed_metrics,'timing_definition':'Per graph request with batch size one; JSON deserialization, graph indexing and full one-step closure plus answer materialization for marker; JSON deserialization, entity/query/path feature computation, MLP execution and answer materialization for MLP. Three alternating-order repeats, first 20 requests warmup excluded. Artifact loading time and bytes reported separately; no amortization of offline extraction/training cost.','python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'torch':torch_version,'threads':1,'precision':'FP32','energy':'NOT_MEASURED'}
 (out/'metrics.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R69','stage':a.stage,'program_seed':a.program_seed,'query_count':a.query_count,'scored_queries_per_model_seed':len(rows)*a.query_count,'total_prediction_rows':report['total_prediction_rows'],'accuracy':{s:{r:round(v[r]['accuracy'],6) for r in v} for s,v in seed_metrics.items()}},sort_keys=True))
if __name__=='__main__':main()
