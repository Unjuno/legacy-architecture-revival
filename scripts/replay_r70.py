#!/usr/bin/env python3
"""Independently recompute route predictions, accuracy, and CI draws for R70."""
import argparse,hashlib,json,os,sys
from pathlib import Path
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[key]='1'
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r68_classical_mlp'))
from model_v1 import QueryMarkedRGCN,collate_queries
from runtime import answer_queries
from model import PathQueryMLP
from path_features import row_features
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',default='experiments/r70_new_program/config.json');p.add_argument('--program-seed',type=int,required=True);p.add_argument('--query-count',type=int,choices=[128,256],required=True);p.add_argument('--data',required=True);p.add_argument('--metrics',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--prediction-dir',required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--mlp-dir',required=True);p.add_argument('--runtime-table-dir',required=True);p.add_argument('--teacher-config',required=True);p.add_argument('--report',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());m=json.loads(Path(a.metrics).read_text());b=json.loads(Path(a.bootstrap).read_text());rows=[json.loads(x) for x in Path(a.data).read_text().splitlines() if x];errs=[];summary={};torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 if m.get('study_id')!='R70' or m.get('program_seed')!=a.program_seed or m.get('query_count')!=a.query_count or m.get('data_sha256')!=sha(a.data):errs.append('metrics_or_data_identity')
 for si,seed in enumerate(cfg['teacher_seeds']):
  sk=str(seed); teacher=QueryMarkedRGCN(hidden=json.loads(Path(a.teacher_config).read_text())['teacher']['width']);teacher.load_state_dict(torch.load(Path(a.teacher_dir)/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));teacher.eval();mlp=PathQueryMLP(cfg['mlp']['hidden_width']);mlp.load_state_dict(torch.load(Path(a.mlp_dir)/'models'/f'mlp_seed{seed}.pt',map_location='cpu',weights_only=True));mlp.eval();rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads((Path(a.runtime_table_dir)/f'rules_seed{seed}.json').read_text())]
  predfile=Path(a.prediction_dir)/f'route_predictions_seed{seed}.jsonl';saved=[json.loads(x) for x in predfile.read_text().splitlines() if x]
  if sha(predfile)!=m.get('prediction_sha256',{}).get(sk) or len(saved)!=len(rows)*a.query_count:errs.append(f'prediction_file:{seed}')
  correct={r:[] for r in ('teacher','marker','mlp')};raw_correct={r:[] for r in correct};cluster_ids=[];idx=0
  for row in rows:
   gold=[q['answer']=='TRUE' for q in row['queries']]
   with torch.no_grad(): tp=[bool(float(v)>=0) for v in teacher(*collate_queries([row])[:-1]).tolist()]; mp=[bool(float(v)>=0) for v in mlp(torch.from_numpy(row_features(row))).tolist()]
   cp=answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']]); outputs={'teacher':tp,'marker':cp,'mlp':mp};cluster_ids.append(row['cluster_id'])
   for qi,q in enumerate(row['queries']):
    if idx>=len(saved):errs.append(f'prediction_truncated:{seed}');break
    rec=saved[idx];idx+=1
    if (rec.get('seed'),rec.get('cluster_id'),rec.get('query_id'),rec.get('gold'))!=(seed,row['cluster_id'],q['query_id'],q['answer']):errs.append(f'prediction_identity:{seed}:{idx}')
    for route,pred in outputs.items():
     if rec.get(route)!=('TRUE' if pred[qi] else 'FALSE'):errs.append(f'prediction_mismatch:{seed}:{route}:{idx}')
     correct[route].append(pred[qi]==gold[qi])
   for route,pred in outputs.items():raw_correct[route].append(float(np.mean(np.asarray(pred)==np.asarray(gold))))
  for route in correct:
   acc=float(np.mean(correct[route]));saved_acc=float(m['per_seed'][sk][route]['accuracy']);
   if abs(acc-saved_acc)>1e-12:errs.append(f'accuracy_replay:{seed}:{route}')
  summary[sk]={'accuracy':{r:float(np.mean(correct[r])) for r in correct},'replayed_clusters':len(cluster_ids),'replayed_predictions':idx}
  N=len(rows);pi=cfg['program_seeds'].index(a.program_seed);qi=[128,256].index(a.query_count)
  for compare,other in (('teacher_minus_marker_pp','teacher'),('mlp_minus_marker_pp','mlp')):
   si_acc=cfg['bootstrap']['accuracy_base_seed']+1000*pi+100*qi+si;rng=np.random.default_rng(si_acc);ix=rng.integers(0,N,size=(cfg['bootstrap']['resamples'],N));diff=(np.asarray(raw_correct[other])-np.asarray(raw_correct['marker']))[ix].mean(axis=1)*100;expected=b['per_seed'][sk][compare]['ci95'];actual=[float(np.quantile(diff,.025)),float(np.quantile(diff,.975))]
   if actual!=expected:errs.append(f'accuracy_ci_replay:{seed}:{compare}')
  timings=m['timing'][sk];drawseed=cfg['bootstrap']['latency_base_seed']+1000*pi+100*qi+si;rng=np.random.default_rng(drawseed);ix=rng.integers(0,N,size=(cfg['bootstrap']['resamples'],N));means={}
  for route in ('teacher','marker','mlp'):
   samples=np.asarray(timings[route]['samples_ms'],dtype=float)
   if samples.size!=N*cfg['runtime']['timing_repeats'] or np.any(samples<=0):errs.append(f'timing_raw_coverage:{seed}:{route}')
   means[route]=samples.reshape(cfg['runtime']['timing_repeats'],N).mean(axis=0)
   if abs(float(np.median(samples))-float(timings[route]['p50_ms']))>1e-9:errs.append(f'timing_p50:{seed}:{route}')
  for key,num,den in (('marker_speedup_vs_teacher','teacher','marker'),('marker_speedup_vs_mlp','mlp','marker')):
   ratio=means[num][ix].mean(axis=1)/means[den][ix].mean(axis=1);ci=[float(np.quantile(ratio,.025)),float(np.quantile(ratio,.975))]
   if ci!=b['per_seed'][sk][key]['ci95']:errs.append(f'latency_ci_replay:{seed}:{key}')
 out={'study_id':'R70','program_seed':a.program_seed,'query_count':a.query_count,'status':'PASS' if not errs else 'FAIL','errors':errs[:200],'error_count':len(errs),'metrics_sha256':sha(a.metrics),'bootstrap_sha256':sha(a.bootstrap),'data_sha256':sha(a.data),'per_seed':summary};dest=Path(a.report)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R70','program_seed':a.program_seed,'Q':a.query_count,'status':out['status'],'errors':len(errs)},sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
