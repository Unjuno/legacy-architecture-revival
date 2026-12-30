#!/usr/bin/env python3
"""Score R67 teacher/table routes on one audited program split; oracle stays unread."""
import argparse,hashlib,json,os,platform,sys,time,resource
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r67_multi_program'))
from model_v1 import QueryMarkedRGCN,collate_queries
from runtime import answer_queries
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--split',choices=['development','confirmation'],required=True);p.add_argument('--data-audit',required=True);p.add_argument('--extraction-audit',required=True);p.add_argument('--environment',required=True);p.add_argument('--program-seed',type=int,required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--extraction',required=True);p.add_argument('--runtime-table-dir',required=True);p.add_argument('--config',required=True);p.add_argument('--runtime-config',default=str(ROOT/'experiments/r67_multi_program/config.json'));p.add_argument('--output',required=True);a=p.parse_args()
 data=Path(a.data);audit=json.loads(Path(a.data_audit).read_text());xa=json.loads(Path(a.extraction_audit).read_text());environment=json.loads(Path(a.environment).read_text());cfg=json.loads(Path(a.config).read_text());runtime_cfg=json.loads(Path(a.runtime_config).read_text());training=json.loads((Path(a.teacher_dir)/'teacher_training.json').read_text());ex=json.loads(Path(a.extraction).read_text());rows=read(data);raw=data.read_text().splitlines();out=Path(a.output);pred_path=out.with_name('route_predictions.jsonl')
 if out.exists() or pred_path.exists():raise FileExistsError('refusing to overwrite evaluation outputs')
 if audit.get('study_id')!='R67' or audit.get('status')!='PASS' or audit.get('data_hashes',{}).get(str(a.program_seed),{}).get(a.split)!=sha(data):raise RuntimeError('evaluation requires a passing audit for this exact program data')
 if xa.get('study_id')!='R67' or xa.get('program_seed')!=a.program_seed or xa.get('status')!='PASS' or xa.get('extraction_sha256')!=sha(a.extraction):raise RuntimeError('evaluation requires independently audited extracted rules')
 if cfg['oracle_program']['seed']!=a.program_seed or cfg['teacher']['seeds']!=[41,53,67] or len(rows)!=cfg['splits'][a.split]['clusters']:raise RuntimeError('program config or split coverage mismatch')
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);allpred=[];per_seed={};timings={}
 for seed in cfg['teacher']['seeds']:
  ckpt=Path(a.teacher_dir)/'models'/f'rgcn_seed{seed}.pt';tload=time.perf_counter();model=QueryMarkedRGCN(hidden=cfg['teacher']['width']);model.load_state_dict(torch.load(ckpt,map_location='cpu',weights_only=True));model.eval();teacher_load_ms=(time.perf_counter()-tload)*1000;runtime_file=Path(a.runtime_table_dir)/f'rules_seed{seed}.json';tload=time.perf_counter();rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads(runtime_file.read_text())];student_load_ms=(time.perf_counter()-tload)*1000
  if len(rules)!=16:raise RuntimeError(f'wrong rule count for seed {seed}')
  tp=[];sp=[];tc=[];sc=[]
  for row in rows:
   with torch.no_grad(): logits=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
   pt=[bool(float(x)>=0) for x in logits];qs=[(q['source'],q['relation'],q['target']) for q in row['queries']];ps=answer_queries(row['edges'],rules,qs);gold=[q['answer']=='TRUE' for q in row['queries']]
   tp.extend(pt);sp.extend(ps);tc.append(sum(x==y for x,y in zip(pt,gold))/len(gold));sc.append(sum(x==y for x,y in zip(ps,gold))/len(gold))
   for q,t,s in zip(row['queries'],pt,ps):allpred.append({'seed':seed,'cluster_id':row['cluster_id'],'query_id':q['query_id'],'gold':q['answer'],'teacher':'TRUE' if t else 'FALSE','student':'TRUE' if s else 'FALSE'})
  goldall=[q['answer']=='TRUE' for row in rows for q in row['queries']]
  per_seed[str(seed)]={'teacher_accuracy':float(np.mean(np.asarray(tp)==np.asarray(goldall))),'student_accuracy':float(np.mean(np.asarray(sp)==np.asarray(goldall))),'teacher_cluster_accuracy':tc,'student_cluster_accuracy':sc,'rule_count':len(rules)}
  def teacher_req(line):
   row=json.loads(line)
   with torch.no_grad():z=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
   return [bool(float(x)>=0) for x in z]
  def student_req(line):
   row=json.loads(line);return answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']])
  for line in raw[:runtime_cfg['runtime']['warmup_requests']]:teacher_req(line);student_req(line)
  samples={'teacher':[],'student':[]}
  for rep in range(runtime_cfg['runtime']['timing_repeats']):
   for i,line in enumerate(raw):
    names=('teacher','student') if (i+rep)%2==0 else ('student','teacher')
    for name in names:
     t0=time.perf_counter_ns();(teacher_req if name=='teacher' else student_req)(line);samples[name].append((time.perf_counter_ns()-t0)/1e6)
  timings[str(seed)]={'cold_load_ms':{'teacher':teacher_load_ms,'student':student_load_ms}}
  for name,xs in samples.items():timings[str(seed)][name]={'samples_ms':xs,'p50_ms':float(np.quantile(xs,.5)),'p95_ms':float(np.quantile(xs,.95)),'throughput_clusters_s':1000/float(np.mean(xs))}
 checkpoints={str(s):{'sha256':sha(Path(a.teacher_dir)/'models'/f'rgcn_seed{s}.pt'),'bytes':(Path(a.teacher_dir)/'models'/f'rgcn_seed{s}.pt').stat().st_size} for s in cfg['teacher']['seeds']}
 table_sizes={str(s):(Path(a.runtime_table_dir)/f'rules_seed{s}.json').stat().st_size for s in cfg['teacher']['seeds']};table_hashes={str(s):sha(Path(a.runtime_table_dir)/f'rules_seed{s}.json') for s in cfg['teacher']['seeds']}
 report={'study_id':'R67','split':a.split,'program_seed':a.program_seed,'data_sha256':sha(data),'data_audit_sha256':sha(a.data_audit),'environment_sha256':sha(a.environment),'environment':environment,'config_sha256':sha(a.config),'runtime_config_sha256':sha(a.runtime_config),'runtime_settings':runtime_cfg['runtime'],'evaluation_source_sha256':sha(Path(__file__)),'extraction_sha256':sha(a.extraction),'extraction_wall_seconds':ex.get('extraction_wall_seconds'),'runtime_table_sha256':table_hashes,'teacher_training_sha256':sha(Path(a.teacher_dir)/'teacher_training.json'),'teacher_checkpoints':checkpoints,'rule_table_serialized_bytes':table_sizes,'extracted_rule_json_bytes':Path(a.extraction).stat().st_size,'offline_teacher_training_seconds':training['training_wall_seconds'],'platform':platform.platform(),'processor':platform.processor(),'python':sys.version,'torch':torch.__version__,'numpy':np.__version__,'thread_count':torch.get_num_threads(),'device':'cpu','precision':'FP32','batch_size':1,'timing_definition':'per cluster; JSON deserialization, query graph tensorization/model inference/answer decode for teacher; student includes JSON deserialization, edge traversal, rule matching and answer materialization. Teacher checkpoint/model and student runtime table load are timed separately and excluded from per-cluster serving timings; warmup excluded; deterministic alternating route order. Process startup/load RSS is measured in isolated workers.','per_seed':per_seed,'timing':timings,'shared_process_peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'energy':'NOT_MEASURED'}
 out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_suffix(out.suffix+'.tmp');ptmp=pred_path.with_suffix(pred_path.suffix+'.tmp');tmp.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');ptmp.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in allpred));tmp.replace(out);ptmp.replace(pred_path);print(json.dumps({'study_id':'R67','status':'DEVELOPMENT_SCORED','predictions':len(allpred),'per_seed':{s:{k:v[k] for k in ('teacher_accuracy','student_accuracy')} for s,v in per_seed.items()}},sort_keys=True))
if __name__=='__main__':main()
