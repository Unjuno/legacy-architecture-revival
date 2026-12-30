#!/usr/bin/env python3
"""Independent exact prediction replay and bootstrap check for R69."""
import argparse,hashlib,json,os,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r69_query_density'))
from routes import load_table,marker,load_mlp,mlp_predict
CFG=ROOT/'experiments/r69_query_density/config.json';ART=ROOT/'results/r68_classical_mlp_h3_20261206_r1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--audit',required=True);p.add_argument('--metrics',required=True);p.add_argument('--predictions',nargs='+',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--output',required=True);a=p.parse_args();cfg=json.loads(CFG.read_text());m=json.loads(Path(a.metrics).read_text());au=json.loads(Path(a.audit).read_text());rows=[json.loads(x) for x in Path(a.data).read_text().splitlines() if x];prediction_paths=[Path(x) for x in a.predictions];saved=[json.loads(x) for path in prediction_paths for x in path.read_text().splitlines() if x];boot=json.loads(Path(a.bootstrap).read_text());errs=[];expected={};acc={str(s):{r:[] for r in ('marker','mlp')} for s in cfg['model_seeds']}
 if au.get('status')!='PASS' or au.get('data_sha256')!=sha(a.data):errs.append('audit_identity')
 if m.get('data_sha256')!=sha(a.data) or boot.get('metrics_sha256')!=sha(a.metrics):errs.append('artifact_identity')
 for seed in cfg['model_seeds']:
  rules=load_table(ART/f'extraction/program_{m["program_seed"]}/runtime_tables/rules_seed{seed}.json');model=load_mlp(ART/f'mlp/program_{m["program_seed"]}/models/mlp_seed{seed}.pt')
  for row in rows:
   gold=[q['answer']=='TRUE' for q in row['queries']];mp=marker(row['edges'],row['queries'],rules);lp=mlp_predict(row,model)
   for route,pred in [('marker',mp),('mlp',lp)]:acc[str(seed)][route].append(float(np.mean(np.asarray(pred)==np.asarray(gold))))
   for q,x,y in zip(row['queries'],mp,lp):
    for route,value in (('marker',x),('mlp',y)):
     key=(seed,row['cluster_id'],q['query_id'],route)
     expected[key]={'seed':seed,'cluster_id':row['cluster_id'],'query_id':q['query_id'],'gold':q['answer'],'route':route,'prediction':'TRUE' if value else 'FALSE'}
 actual={}
 for x in saved:
  k=(int(x['seed']),x['cluster_id'],x['query_id'],x['route'])
  if k in actual:errs.append('duplicate_prediction:'+str(k))
  actual[k]=x
 if set(actual)!=set(expected):errs.append('prediction_coverage')
 for k,v in expected.items():
  if actual.get(k)!=v:errs.append('prediction_mismatch:'+str(k))
 pi=cfg['program_seeds'].index(m['program_seed']);qi=cfg['query_counts'].index(m['query_count'])
 for si,seed in enumerate(cfg['model_seeds']):
  for route in ('marker','mlp'):
   vals=acc[str(seed)][route];stored=m['per_seed'][str(seed)][route]
   if vals!=stored['cluster_accuracy'] or abs(float(np.mean(vals))-stored['accuracy'])>1e-12:errs.append(f'metric_replay:{seed}:{route}')
  dif=np.asarray(acc[str(seed)]['mlp'])-np.asarray(acc[str(seed)]['marker'])
  cell=m['per_seed'][str(seed)]
  mt=np.asarray([np.mean(x) for x in cell['marker']['timing_ms']['cluster_samples_ms']])
  lt=np.asarray([np.mean(x) for x in cell['mlp']['timing_ms']['cluster_samples_ms']])
  for route in ('marker','mlp'):
   tm=cell[route]['timing_ms'];samples=tm['samples'];cs=tm['cluster_samples_ms']
   if len(cs)!=len(rows) or any(len(z)!=cfg['runtime']['timing_repeats'] for z in cs) or sorted(v for z in cs for v in z)!=sorted(samples):errs.append(f'timing_coverage:{seed}:{route}')
   if abs(float(np.mean(samples))-tm['mean'])>1e-12 or abs(1000/float(np.mean(samples))-tm['throughput_graphs_s'])>1e-9:errs.append(f'timing_summary:{seed}:{route}')
  bs=cfg['bootstrap']['base_seed']+1000*pi+100*qi+si
  rng=np.random.default_rng(bs)
  ix=rng.integers(0,len(dif),size=(cfg['bootstrap']['resamples'],len(dif)))
  ad=dif[ix].mean(axis=1)*100
  sd=lt[ix].mean(axis=1)/mt[ix].mean(axis=1)
  sv=boot['bootstrap'][str(seed)]
  acc_ci=[float(np.quantile(ad,.025)),float(np.quantile(ad,.975))]
  speed_ci=[float(np.quantile(sd,.025)),float(np.quantile(sd,.975))]
  if sv.get('bootstrap_seed')!=bs or sv.get('resamples')!=cfg['bootstrap']['resamples'] or sv.get('accuracy_ci95_pp')!=acc_ci or sv.get('speed_ci95')!=speed_ci or abs(sv.get('accuracy_mlp_minus_marker_pp',1e9)-float(dif.mean()*100))>1e-12 or abs(sv.get('speed_mlp_over_marker',-1)-float(lt.mean()/mt.mean()))>1e-12:errs.append(f'bootstrap_replay:{seed}')
 out={'study_id':'R69','program_seed':m['program_seed'],'query_count':m['query_count'],'status':'PASS' if not errs else 'FAIL','error_count':len(errs),'first_errors':errs[:100],'prediction_rows':len(saved),'data_sha256':sha(a.data),'metrics_sha256':sha(a.metrics),'predictions_sha256':{path.name:sha(path) for path in prediction_paths},'bootstrap_sha256':sha(a.bootstrap)};dest=Path(a.output)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
