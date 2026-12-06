#!/usr/bin/env python3
"""Paired graph-cluster CIs for independent R70 H2 and H3 comparisons."""
import argparse, hashlib, json
from collections import defaultdict
from pathlib import Path
import numpy as np
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',default='experiments/r70_new_program/config.json');p.add_argument('--program-seed',type=int,required=True);p.add_argument('--query-count',type=int,choices=[128,256],required=True);p.add_argument('--metrics',required=True);p.add_argument('--predictions',required=True,help='directory containing the three seed-sharded route_predictions files');p.add_argument('--output',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());m=json.loads(Path(a.metrics).read_text());pred_dir=Path(a.predictions);pred_files=sorted(pred_dir.glob('route_predictions_seed*.jsonl')) if pred_dir.is_dir() else [pred_dir];preds=[];shard_hashes={}
 expected_files={f'route_predictions_seed{s}.jsonl' for s in cfg['teacher_seeds']}
 if {f.name for f in pred_files}!=expected_files: raise ValueError('prediction shard set must contain exactly seeds 41, 53, and 67')
 for f in pred_files:
  shard_hashes[f.name]=sha(f);preds.extend(json.loads(x) for x in f.read_text().splitlines() if x)
 q=a.query_count;N=cfg['split_clusters'][m['split']];errs=[]
 if m.get('study_id')!='R70' or m.get('program_seed')!=a.program_seed or m.get('query_count')!=q: errs.append('metrics_identity')
 if m.get('prediction_sha256')!={str(s):shard_hashes.get(f'route_predictions_seed{s}.jsonl') for s in cfg['teacher_seeds']}: errs.append('metrics_prediction_hashes')
 if m.get('prediction_rows')!={str(s):N*q for s in cfg['teacher_seeds']}: errs.append('metrics_prediction_counts')
 grouped=defaultdict(lambda:{'teacher':[],'marker':[],'mlp':[],'gold':[]});seen=set()
 for r in preds:
  key=(int(r['seed']),r['cluster_id'],r['query_id'])
  if key in seen: errs.append('duplicate_prediction')
  seen.add(key)
  g=grouped[(int(r['seed']),r['cluster_id'])]
  for route in ('teacher','marker','mlp'): g[route].append(r[route]==r['gold'])
  g['gold'].append(r['gold'])
 # Enforce full cluster/seed/query cardinality and unique query IDs; the audited dataset establishes the exact Q query population.
 for seed in cfg['teacher_seeds']:
  for i in range(N):
   cid=f"r70_p{a.program_seed}_{m['split']}_q{q}_{i:05d}"; g=grouped[(seed,cid)]
   if len(g['gold'])!=q: errs.append(f'prediction_coverage:{seed}:{i}')
 if len(preds)!=len(cfg['teacher_seeds'])*N*q: errs.append('prediction_row_count')
 pi=cfg['program_seeds'].index(a.program_seed); qi=[128,256].index(q); results={}
 for si,seed in enumerate(cfg['teacher_seeds']):
  cid_list=[f"r70_p{a.program_seed}_{m['split']}_q{q}_{i:05d}" for i in range(N)]; acc={r:np.asarray([np.mean(grouped[(seed,c)][r]) for c in cid_list]) for r in ('teacher','marker','mlp')}
  rng=np.random.default_rng(cfg['bootstrap']['accuracy_base_seed']+1000*pi+100*qi+si); ix=rng.integers(0,N,size=(cfg['bootstrap']['resamples'],N)); H2=(acc['teacher']-acc['marker'])[ix].mean(axis=1)*100; H3=(acc['mlp']-acc['marker'])[ix].mean(axis=1)*100
  timing=m['timing'][str(seed)]; means={}
  for route in ('teacher','marker','mlp'):
   samples=np.asarray(timing[route]['samples_ms'],dtype=float)
   if len(samples)!=N*cfg['runtime']['timing_repeats']: errs.append(f'timing_coverage:{seed}:{route}')
   means[route]=samples.reshape(cfg['runtime']['timing_repeats'],N).mean(axis=0)
  rng2=np.random.default_rng(cfg['bootstrap']['latency_base_seed']+1000*pi+100*qi+si); ix2=rng2.integers(0,N,size=(cfg['bootstrap']['resamples'],N)); H2ratio=means['teacher'][ix2].mean(axis=1)/means['marker'][ix2].mean(axis=1); H3ratio=means['mlp'][ix2].mean(axis=1)/means['marker'][ix2].mean(axis=1)
  results[str(seed)]={'accuracy':{r:float(v.mean()) for r,v in acc.items()},'teacher_minus_marker_pp':{'mean':float(H2.mean()),'ci95':[float(np.quantile(H2,.025)),float(np.quantile(H2,.975))]},'mlp_minus_marker_pp':{'mean':float(H3.mean()),'ci95':[float(np.quantile(H3,.025)),float(np.quantile(H3,.975))]},'marker_speedup_vs_teacher':{'mean':float(H2ratio.mean()),'ci95':[float(np.quantile(H2ratio,.025)),float(np.quantile(H2ratio,.975))]},'marker_speedup_vs_mlp':{'mean':float(H3ratio.mean()),'ci95':[float(np.quantile(H3ratio,.025)),float(np.quantile(H3ratio,.975))]},'accuracy_bootstrap_seed':cfg['bootstrap']['accuracy_base_seed']+1000*pi+100*qi+si,'latency_bootstrap_seed':cfg['bootstrap']['latency_base_seed']+1000*pi+100*qi+si,'resamples':cfg['bootstrap']['resamples']}
 out={'study_id':'R70','split':m['split'],'program_seed':a.program_seed,'query_count':q,'status':'PASS' if not errs else 'FAIL','errors':errs,'metrics_sha256':sha(a.metrics),'prediction_shard_sha256':shard_hashes,'per_seed':results};dest=Path(a.output)
 if dest.exists(): raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n'); print(json.dumps({'study_id':'R70','program_seed':a.program_seed,'Q':q,'status':out['status'],'errors':len(errs)},sort_keys=True))
 if errs: raise SystemExit(1)
if __name__=='__main__':main()
