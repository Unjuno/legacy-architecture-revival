#!/usr/bin/env python3
"""Independent replay of R68 teacher, marker and MLP outputs and bootstrap draws."""
import argparse,hashlib,json,os,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r68_classical_mlp'))
from model_v1 import QueryMarkedRGCN,collate_queries
from runtime import answer_queries
from model import PathQueryMLP
from path_features import row_features

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--teacher-config',required=True);p.add_argument('--program-seed',type=int,required=True);p.add_argument('--data',required=True);p.add_argument('--data-audit',required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--mlp-dir',required=True);p.add_argument('--runtime-table-dir',required=True);p.add_argument('--extraction-audit',required=True);p.add_argument('--metrics',required=True);p.add_argument('--predictions',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--report',required=True);a=p.parse_args();cfg=load(a.config);tcfg=load(a.teacher_config);audit=load(a.data_audit);xa=load(a.extraction_audit);m=load(a.metrics);boot=load(a.bootstrap);rows=[json.loads(x) for x in Path(a.data).read_text().splitlines() if x];preds=[json.loads(x) for x in Path(a.predictions).read_text().splitlines() if x];errs=[]
 if audit.get('status')!='PASS' or audit.get('data_hashes',{}).get(str(a.program_seed),{}).get(m.get('split'))!=sha(a.data):errs.append('data_audit')
 if xa.get('status')!='PASS' or xa.get('program_seed')!=a.program_seed:errs.append('extraction_audit')
 if m.get('study_id')!='R68' or m.get('program_seed')!=a.program_seed or m.get('data_sha256')!=sha(a.data):errs.append('metric_identity')
 if boot.get('status')!='PASS' or boot.get('program_seed')!=a.program_seed or boot.get('prediction_sha256')!=sha(a.predictions):errs.append('bootstrap_identity')
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);expected={};cluster_acc={};
 for seed in cfg['teacher_seeds']:
  sk=str(seed);teacher=QueryMarkedRGCN(hidden=tcfg['teacher']['width']);teacher.load_state_dict(torch.load(Path(a.teacher_dir)/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));teacher.eval();mlp=PathQueryMLP(cfg['mlp']['hidden_width']);mlp.load_state_dict(torch.load(Path(a.mlp_dir)/'models'/f'mlp_seed{seed}.pt',map_location='cpu',weights_only=True));mlp.eval();rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads((Path(a.runtime_table_dir)/f'rules_seed{seed}.json').read_text())];cluster_acc[sk]={route:[] for route in ('teacher','marker','mlp')}
  for row in rows:
   with torch.no_grad():tp=[bool(float(x)>=0) for x in teacher(*collate_queries([row])[:-1]).detach().cpu().tolist()];mp=answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']]);lp=[bool(float(x)>=0) for x in mlp(torch.from_numpy(row_features(row))).detach().cpu().tolist()]
   rp={'teacher':tp,'marker':mp,'mlp':lp};gold=[q['answer']=='TRUE' for q in row['queries']]
   for route,values in rp.items():cluster_acc[sk][route].append(float(np.mean(np.asarray(values)==np.asarray(gold))))
   for q,tv,mv,lv in zip(row['queries'],tp,mp,lp):expected[(seed,row['cluster_id'],q['query_id'])]={'seed':seed,'cluster_id':row['cluster_id'],'query_id':q['query_id'],'gold':q['answer'],'teacher':'TRUE' if tv else 'FALSE','marker':'TRUE' if mv else 'FALSE','mlp':'TRUE' if lv else 'FALSE'}
 seen={}
 for r in preds:
  k=(int(r['seed']),r['cluster_id'],r['query_id'])
  if k in seen:errs.append('duplicate_prediction:'+str(k))
  seen[k]=r
 if set(seen)!=set(expected):errs.append('prediction_coverage')
 for k,v in expected.items():
  if seen.get(k)!=v:errs.append('prediction_mismatch:'+str(k))
 if set(m.get('per_seed',{}))!={'41','53','67'} or set(boot.get('bootstrap',{}))!={'41','53','67'}:errs.append('seed_coverage')
 for si,seed in enumerate(cfg['mlp_seeds']):
  sk=str(seed)
  for route in ('teacher','marker','mlp'):
   clusters=cluster_acc[sk][route];acc=float(np.mean(clusters));saved=m.get('per_seed',{}).get(sk,{}).get(route,{})
   if abs(acc-float(saved.get('accuracy',-1)))>1e-12 or saved.get('cluster_accuracy')!=clusters:errs.append(f'metric_replay:{seed}:{route}')
   count=len(m.get('timing',{}).get(sk,{}).get(route,{}).get('samples_ms',[]))
   if count!=len(rows)*cfg['runtime']['timing_repeats']:errs.append(f'timing_coverage:{seed}:{route}')
   samples=m.get('timing',{}).get(sk,{}).get(route,{}).get('samples_ms',[])
   if samples and abs(1000/float(np.mean(samples))-float(m['timing'][sk][route].get('throughput_clusters_s',-1)))>1e-9:errs.append(f'timing_summary:{seed}:{route}')
  diffs=np.asarray([cluster_acc[sk]['mlp'][i]-cluster_acc[sk]['marker'][i] for i in range(len(rows))]);bs=cfg['bootstrap']['base_seed']+100*cfg['program_seeds'].index(a.program_seed)+si;rng=np.random.default_rng(bs);ix=rng.integers(0,len(diffs),size=(cfg['bootstrap']['resamples'],len(diffs)));values=diffs[ix].mean(axis=1)*100;stored=boot['bootstrap'][sk]
  if stored.get('bootstrap_seed')!=bs or stored.get('draws_pp')!=values.tolist():errs.append(f'bootstrap_replay:{seed}')
 out={'study_id':'R68','program_seed':a.program_seed,'status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:100],'replayed_queries':len(expected),'prediction_rows':len(preds),'data_sha256':sha(a.data),'metrics_sha256':sha(a.metrics),'predictions_sha256':sha(a.predictions),'bootstrap_sha256':sha(a.bootstrap)};dest=Path(a.report)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
