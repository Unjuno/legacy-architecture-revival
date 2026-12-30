#!/usr/bin/env python3
"""R70 full-path three-route evaluator (teacher, compiled marker, path-feature MLP)."""
import argparse, hashlib, json, os, platform, resource, sys, time
from pathlib import Path
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[key]='1'
import numpy as np, torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r68_classical_mlp'))
from model_v1 import QueryMarkedRGCN, collate_queries
from runtime import answer_queries
from model import PathQueryMLP
from path_features import row_features

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--split',choices=['development','confirmation'],required=True);p.add_argument('--data-audit',required=True);p.add_argument('--extraction-audit',required=True);p.add_argument('--environment',required=True);p.add_argument('--program-seed',type=int,required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--mlp-dir',required=True);p.add_argument('--extraction',required=True);p.add_argument('--runtime-table-dir',required=True);p.add_argument('--config',required=True);p.add_argument('--teacher-config',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 data=Path(a.data);out=Path(a.output);pred_paths=[out.with_name(f'route_predictions_seed{s}.jsonl') for s in (41,53,67)]
 if out.exists() or any(p.exists() for p in pred_paths): raise FileExistsError('refusing to overwrite evaluation artifacts')
 cfg=json.loads(Path(a.config).read_text());tcfg=json.loads(Path(a.teacher_config).read_text());audit=json.loads(Path(a.data_audit).read_text());xa=json.loads(Path(a.extraction_audit).read_text());environment=json.loads(Path(a.environment).read_text());rows=read(data);raw=data.read_text().splitlines()
 if audit.get('study_id')!='R70' or audit.get('status')!='PASS' or audit.get('program_seed')!=a.program_seed or audit.get('stage')!=a.split or audit.get('data_sha256')!=sha(data):raise RuntimeError('requires passing exact data audit')
 if xa.get('study_id')!='R70' or xa.get('program_seed')!=a.program_seed or xa.get('status')!='PASS' or xa.get('extraction_sha256')!=sha(a.extraction):raise RuntimeError('requires passing exact extraction audit')
 if tcfg['oracle_program']['seed']!=a.program_seed or len(rows)!=cfg['split_clusters'][a.split]:raise RuntimeError('program/split mismatch')
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 out.parent.mkdir(parents=True,exist_ok=True)
 per_seed={};timing={};loads={};prediction_hashes={};prediction_counts={};routes=('teacher','marker','mlp')
 for seed in cfg['teacher_seeds']:
  sk=str(seed)
  model=QueryMarkedRGCN(hidden=tcfg['teacher']['width']);t0=time.perf_counter();ckpt=Path(a.teacher_dir)/'models'/f'rgcn_seed{seed}.pt';model.load_state_dict(torch.load(ckpt,map_location='cpu',weights_only=True));model.eval();teacher_load=(time.perf_counter()-t0)*1000
  rulefile=Path(a.runtime_table_dir)/f'rules_seed{seed}.json';t0=time.perf_counter();rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads(rulefile.read_text())];marker_load=(time.perf_counter()-t0)*1000
  mlpfile=Path(a.mlp_dir)/'models'/f'mlp_seed{seed}.pt';mlp=PathQueryMLP(cfg['mlp']['hidden_width']);t0=time.perf_counter();mlp.load_state_dict(torch.load(mlpfile,map_location='cpu',weights_only=True));mlp.eval();mlp_load=(time.perf_counter()-t0)*1000
  def invoke(name,row):
   if name=='teacher':
    with torch.no_grad(): return [bool(float(v)>=0) for v in model(*collate_queries([row])[:-1]).detach().cpu().tolist()]
   if name=='marker': return answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']])
   feats=torch.from_numpy(row_features(row))
   with torch.no_grad(): return [bool(float(v)>=0) for v in mlp(feats).detach().cpu().tolist()]
  per={name:{'pred':[],'gold':[],'cluster_accuracy':[]} for name in routes};predout=[]
  for row in rows:
   gold=[q['answer']=='TRUE' for q in row['queries']]
   for name in routes:
    pred=invoke(name,row);per[name]['pred'].extend(pred);per[name]['gold'].extend(gold);per[name]['cluster_accuracy'].append(float(np.mean(np.asarray(pred)==np.asarray(gold))))
   for qi,q in enumerate(row['queries']):
    item={'seed':seed,'cluster_id':row['cluster_id'],'query_id':q['query_id'],'gold':q['answer']}
    for name in routes:item[name]='TRUE' if per[name]['pred'][-len(row['queries'])+qi] else 'FALSE'
    predout.append(item)
  pred_path=out.with_name(f'route_predictions_seed{seed}.jsonl');tmp=pred_path.with_suffix('.jsonl.tmp');payload=''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in predout);tmp.write_text(payload);tmp.replace(pred_path);prediction_hashes[str(seed)]=sha(pred_path);prediction_counts[str(seed)]=len(predout)
  per_seed[sk]={}
  for name in routes: per_seed[sk][name]={'accuracy':float(np.mean(np.asarray(per[name]['pred'])==np.asarray(per[name]['gold']))),'cluster_accuracy':per[name]['cluster_accuracy']}
  def call_line(name,line): return invoke(name,json.loads(line))
  for line in raw[:cfg['runtime']['warmup_requests']]:
   for name in routes: call_line(name,line)
  samples={name:[] for name in routes}
  order=routes
  for rep in range(cfg['runtime']['timing_repeats']):
   for i,line in enumerate(raw):
    names=order[(i+rep)%3:]+order[:(i+rep)%3]
    for name in names:
     t0=time.perf_counter_ns();call_line(name,line);samples[name].append((time.perf_counter_ns()-t0)/1e6)
  loads[sk]={'teacher_ms':teacher_load,'marker_ms':marker_load,'mlp_ms':mlp_load}
  timing[sk]={}
  for name,xs in samples.items():timing[sk][name]={'samples_ms':xs,'p50_ms':float(np.quantile(xs,.5)),'p95_ms':float(np.quantile(xs,.95)),'throughput_clusters_s':1000/float(np.mean(xs))}
  per_seed[sk]['teacher_checkpoint_bytes']=ckpt.stat().st_size;per_seed[sk]['marker_table_bytes']=rulefile.stat().st_size;per_seed[sk]['mlp_checkpoint_bytes']=mlpfile.stat().st_size
 report={'study_id':'R70','split':a.split,'program_seed':a.program_seed,'query_count':len(rows[0]['queries']) if rows else 0,'data_sha256':sha(data),'data_audit_sha256':sha(a.data_audit),'extraction_audit_sha256':sha(a.extraction_audit),'environment_sha256':sha(a.environment),'environment':environment,'config_sha256':sha(a.config),'teacher_config_sha256':sha(a.teacher_config),'evaluation_source_sha256':sha(Path(__file__)),'prediction_files':{str(s):f'route_predictions_seed{s}.jsonl' for s in cfg['teacher_seeds']},'prediction_sha256':prediction_hashes,'prediction_rows':prediction_counts,'path_feature_source_sha256':sha(Path(__file__).parents[1]/'experiments/r68_classical_mlp/path_features.py'),'extraction_sha256':sha(a.extraction),'teacher_training_sha256':sha(Path(a.teacher_dir)/'teacher_training.json'),'mlp_training_sha256':sha(Path(a.mlp_dir)/'mlp_training.json'),'teacher_checkpoint_hashes':{str(s):sha(Path(a.teacher_dir)/'models'/f'rgcn_seed{s}.pt') for s in cfg['teacher_seeds']},'mlp_checkpoint_hashes':{str(s):sha(Path(a.mlp_dir)/'models'/f'mlp_seed{s}.pt') for s in cfg['mlp_seeds']},'runtime_table_hashes':{str(s):sha(Path(a.runtime_table_dir)/f'rules_seed{s}.json') for s in cfg['teacher_seeds']},'loads_ms':loads,'per_seed':per_seed,'timing':timing,'python':sys.version,'platform':platform.platform(),'torch':torch.__version__,'numpy':np.__version__,'thread_count':torch.get_num_threads(),'precision':'FP32','batch_size':1,'timing_definition':'per graph cluster; JSON deserialization plus complete route: teacher graph tensorization/R-GCN/answers; marker edge indexing/one-step closure/answers; MLP ID/path-feature generation/model/answers. Artifact loads timed separately, warmup excluded, route order rotated. Isolated RSS measured in route-specific workers.','shared_process_peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'energy':'NOT_MEASURED'}
 out.parent.mkdir(parents=True,exist_ok=True);ot=out.with_suffix('.json.tmp');ot.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');ot.replace(out);print(json.dumps({'study_id':'R70','status':a.split.upper()+'_SCORED','program_seed':a.program_seed,'prediction_rows':prediction_counts,'accuracy':{s:{r:v[r]['accuracy'] for r in routes} for s,v in per_seed.items()}},sort_keys=True))
if __name__=='__main__':main()
