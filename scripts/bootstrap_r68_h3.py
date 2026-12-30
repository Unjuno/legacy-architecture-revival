#!/usr/bin/env python3
"""Paired graph-cluster bootstrap, MLP minus marker accuracy, for R68."""
import argparse,hashlib,json
from collections import defaultdict
from pathlib import Path
import numpy as np

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',default='experiments/r68_classical_mlp/config.json');p.add_argument('--program-seed',type=int,required=True);p.add_argument('--predictions',required=True);p.add_argument('--output',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());rows=[json.loads(x) for x in Path(a.predictions).read_text().splitlines() if x];groups=defaultdict(lambda:{'marker':[],'mlp':[]});seen=set();errs=[]
 for r in rows:
  key=(int(r['seed']),r['cluster_id'],r['query_id'])
  if key in seen:errs.append('duplicate:'+str(key))
  seen.add(key);g=groups[(int(r['seed']),r['cluster_id'])];g['marker'].append(r['marker']==r['gold']);g['mlp'].append(r['mlp']==r['gold'])
 expected={(seed,f'r68_p{a.program_seed}_confirmation_{i:05d}',f'r68_p{a.program_seed}_confirmation_{i:05d}_q{q:02d}') for seed in cfg['mlp_seeds'] for i in range(cfg['split_clusters']['confirmation']) for q in range(cfg['queries_per_cluster'])}
 if seen!=expected:errs.append('prediction_coverage')
 prog_idx=cfg['program_seeds'].index(a.program_seed);outseeds={}
 for seed_idx,seed in enumerate(cfg['mlp_seeds']):
  diffs=[]
  for i in range(cfg['split_clusters']['confirmation']):
   g=groups[(seed,f'r68_p{a.program_seed}_confirmation_{i:05d}')];n=len(g['marker'])
   if n!=cfg['queries_per_cluster']:errs.append(f'query_count:{seed}:{i}')
   diffs.append(sum(g['mlp'])/n-sum(g['marker'])/n)
  bs=cfg['bootstrap']['base_seed']+100*prog_idx+seed_idx;rng=np.random.default_rng(bs);ix=rng.integers(0,len(diffs),size=(cfg['bootstrap']['resamples'],len(diffs)));values=np.asarray(diffs)[ix].mean(axis=1)*100
  outseeds[str(seed)]={'mlp_minus_marker_pp':float(np.mean(diffs)*100),'ci95_pp':[float(np.quantile(values,.025)),float(np.quantile(values,.975))],'bootstrap_seed':bs,'resamples':len(values),'draws_pp':values.tolist()}
 out={'study_id':'R68','program_seed':a.program_seed,'status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:100],'prediction_sha256':sha(a.predictions),'predictions':len(rows),'bootstrap':outseeds};dest=Path(a.output)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R68','program_seed':a.program_seed,'status':out['status'],'errors':len(errs)},sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
