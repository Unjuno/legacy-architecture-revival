#!/usr/bin/env python3
"""Independent replay of all R67 teacher/table predictions and bootstrap draws."""
import argparse,hashlib,json,os,sys
from collections import defaultdict
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r67_multi_program'))
from model_v1 import QueryMarkedRGCN,collate_queries
from runtime import answer_queries
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--teacher-config',required=True);p.add_argument('--program-seed',type=int,required=True);p.add_argument('--data',required=True);p.add_argument('--data-audit',required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--extraction',required=True);p.add_argument('--runtime-table-dir',required=True);p.add_argument('--extraction-audit',required=True);p.add_argument('--metrics',required=True);p.add_argument('--predictions',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--report',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());teacher_cfg=json.loads(Path(a.teacher_config).read_text());data=Path(a.data);audit=json.loads(Path(a.data_audit).read_text());xa=json.loads(Path(a.extraction_audit).read_text());m=json.loads(Path(a.metrics).read_text());preds=[json.loads(x) for x in Path(a.predictions).read_text().splitlines() if x];boot=json.loads(Path(a.bootstrap).read_text());rows=[json.loads(x) for x in data.read_text().splitlines() if x];errs=[];cluster_diffs={};torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 if audit.get('status')!='PASS' or audit.get('data_hashes',{}).get(str(a.program_seed),{}).get('confirmation')!=sha(data):errs.append('data_audit')
 if xa.get('status')!='PASS' or xa.get('program_seed')!=a.program_seed:errs.append('extraction_audit')
 if m.get('study_id')!='R67' or m.get('split')!='confirmation' or m.get('data_sha256')!=sha(data):errs.append('metric_identity')
 if boot.get('status')!='PASS' or boot.get('program_seed')!=a.program_seed or boot.get('prediction_sha256')!=sha(a.predictions):errs.append('bootstrap_identity')
 if set(m.get('per_seed',{}))!={'41','53','67'} or set(boot.get('bootstrap',{}))!={'41','53','67'}:errs.append('seed_coverage')
 expected={};per={str(s):{'t':[],'s':[]} for s in cfg['teacher_seeds']}
 for seed in cfg['teacher_seeds']:
  model=QueryMarkedRGCN(hidden=teacher_cfg['teacher']['width']);model.load_state_dict(torch.load(Path(a.teacher_dir)/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));model.eval();runtime_file=Path(a.runtime_table_dir)/f'rules_seed{seed}.json';rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads(runtime_file.read_text())];
  if m.get('runtime_table_sha256',{}).get(str(seed))!=sha(runtime_file) or xa.get('runtime_table_sha256',{}).get(str(seed))!=sha(runtime_file):errs.append(f'runtime_table_hash:{seed}')
  cluster_diffs[(seed,)]={}
  for row in rows:
   with torch.no_grad():logits=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
   t=[bool(float(x)>=0) for x in logits];qs=[(q['source'],q['relation'],q['target']) for q in row['queries']];s=answer_queries(row['edges'],rules,qs);gold=[q['answer']=='TRUE' for q in row['queries']]
   for q,tv,sv in zip(row['queries'],t,s):expected[(seed,row['cluster_id'],q['query_id'])]={'seed':seed,'cluster_id':row['cluster_id'],'query_id':q['query_id'],'gold':q['answer'],'teacher':'TRUE' if tv else 'FALSE','student':'TRUE' if sv else 'FALSE'}
   per[str(seed)]['t'].extend(x==y for x,y in zip(t,gold));per[str(seed)]['s'].extend(x==y for x,y in zip(s,gold));cluster_diffs[(seed,)][row['cluster_id']]=sum(x==y for x,y in zip(t,gold))/len(gold)-sum(x==y for x,y in zip(s,gold))/len(gold)
 seen={}
 for r in preds:
  k=(int(r['seed']),r['cluster_id'],r['query_id'])
  if k in seen:errs.append(f'duplicate:{k}')
  seen[k]=r
 if set(seen)!=set(expected):errs.append('prediction_coverage')
 for k,v in expected.items():
  if seen.get(k)!=v:errs.append(f'prediction_mismatch:{k}')
  if k not in seen:continue
 for seed in cfg['teacher_seeds']:
  key=str(seed);tc=float(np.mean(per[key]['t']));sc=float(np.mean(per[key]['s']));saved=m.get('per_seed',{}).get(key,{})
  if abs(tc-float(saved.get('teacher_accuracy',-1)))>1e-12 or abs(sc-float(saved.get('student_accuracy',-1)))>1e-12:errs.append(f'metric_accuracy:{seed}')
  if saved.get('teacher_cluster_accuracy')!=[float(np.mean([v['teacher']==v['gold'] for v in expected.values() if v['seed']==seed and v['cluster_id']==f'r67_p{a.program_seed}_confirmation_{i:05d}'])) for i in range(len(rows))]:errs.append(f'teacher_cluster_metrics:{seed}')
  if saved.get('student_cluster_accuracy')!=[float(np.mean([v['student']==v['gold'] for v in expected.values() if v['seed']==seed and v['cluster_id']==f'r67_p{a.program_seed}_confirmation_{i:05d}'])) for i in range(len(rows))]:errs.append(f'student_cluster_metrics:{seed}')
  if len(m.get('timing',{}).get(key,{}).get('teacher',{}).get('samples_ms',[]))!=len(rows)*cfg['runtime']['timing_repeats'] or len(m.get('timing',{}).get(key,{}).get('student',{}).get('samples_ms',[]))!=len(rows)*cfg['runtime']['timing_repeats']:errs.append(f'timing_coverage:{seed}')
  for route in ('teacher','student'):
   samples=m.get('timing',{}).get(key,{}).get(route,{}).get('samples_ms',[])
   if samples and abs(1000/float(np.mean(samples))-float(m['timing'][key][route].get('throughput_clusters_s',-1)))>1e-9:errs.append(f'timing_summary:{seed}:{route}')
  seed_idx=cfg['teacher_seeds'].index(seed);program_idx=cfg['program_seeds'].index(a.program_seed);bs=cfg['bootstrap']['base_seed']+100*program_idx+seed_idx;rng=np.random.default_rng(bs);d=np.asarray([cluster_diffs[(seed,)][f'r67_p{a.program_seed}_confirmation_{i:05d}'] for i in range(len(rows))]);ix=rng.integers(0,len(d),size=(cfg['bootstrap']['resamples'],len(d)));values=d[ix].mean(axis=1)*100;stored=boot.get('bootstrap',{}).get(key,{})
  if stored.get('bootstrap_seed')!=bs or stored.get('draws_pp')!=values.tolist():errs.append(f'bootstrap_replay:{seed}')
 out={'study_id':'R67','program_seed':a.program_seed,'status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:100],'prediction_rows':len(preds),'rows_replayed':len(rows)*len(cfg['teacher_seeds']),'data_sha256':sha(data),'metrics_sha256':sha(a.metrics),'predictions_sha256':sha(a.predictions),'bootstrap_sha256':sha(a.bootstrap)};rp=Path(a.report)
 if rp.exists():raise FileExistsError(rp)
 rp.parent.mkdir(parents=True,exist_ok=True);rp.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
