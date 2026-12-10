#!/usr/bin/env python3
"""Paired per-cluster teacher-minus-student confirmation bootstrap for R67."""
import argparse,hashlib,json
from collections import defaultdict
from pathlib import Path
import numpy as np
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',default='experiments/r67_multi_program/config.json');p.add_argument('--program-seed',type=int,required=True);p.add_argument('--predictions',required=True);p.add_argument('--output',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());pred=Path(a.predictions);rows=[json.loads(x) for x in pred.read_text().splitlines() if x];groups=defaultdict(lambda:{'teacher':[],'student':[],'gold':[]});errs=[];seen=set()
 for r in rows:
  key=(int(r['seed']),r['cluster_id'],r['query_id'])
  if key in seen:errs.append('duplicate:'+str(key))
  seen.add(key);g=groups[(int(r['seed']),r['cluster_id'])]
  g['teacher'].append(r['teacher']==r['gold']);g['student'].append(r['student']==r['gold']);g['gold'].append(r['gold'])
 expected={(s,f'r67_p{a.program_seed}_confirmation_{i:05d}',f'r67_p{a.program_seed}_confirmation_{i:05d}_q{q:02d}') for s in (41,53,67) for i in range(cfg['split_clusters']['confirmation']) for q in range(cfg['queries_per_cluster'])}
 if seen!=expected:errs.append('prediction_coverage')
 seed_index=cfg['teacher_seeds'].index(int(rows[0]['seed'])) if rows else 0;program_index=cfg['program_seeds'].index(a.program_seed);outseeds={}
 for teacher_idx,seed in enumerate(cfg['teacher_seeds']):
  diffs=[]
  for i in range(cfg['split_clusters']['confirmation']):
   g=groups[(seed,f'r67_p{a.program_seed}_confirmation_{i:05d}')];n=len(g['gold'])
   if n!=cfg['queries_per_cluster']:errs.append(f'query_count:{seed}:{i}')
   diffs.append(sum(g['teacher'])/n-sum(g['student'])/n)
  boot_seed=cfg['bootstrap']['base_seed']+100*program_index+teacher_idx;rng=np.random.default_rng(boot_seed);ix=rng.integers(0,len(diffs),size=(cfg['bootstrap']['resamples'],len(diffs)));values=np.asarray(diffs,dtype=float)[ix].mean(axis=1)*100
  outseeds[str(seed)]={'teacher_minus_student_pp':float(np.mean(diffs)*100),'ci95_pp':[float(np.quantile(values,.025)),float(np.quantile(values,.975))],'bootstrap_seed':boot_seed,'resamples':len(values),'draws_pp':values.tolist()}
 out={'study_id':'R67','program_seed':a.program_seed,'status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:100],'prediction_sha256':sha(pred),'predictions':len(rows),'bootstrap':outseeds};dest=Path(a.output)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R67','program_seed':a.program_seed,'status':out['status'],'errors':len(errs)},sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
