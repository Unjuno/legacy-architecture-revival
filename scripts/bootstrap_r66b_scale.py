#!/usr/bin/env python3
"""Stratified graph-cluster paired bootstrap by fixed entity count and model seed."""
import argparse,json
from pathlib import Path
import numpy as np
def main():
 p=argparse.ArgumentParser();p.add_argument('--predictions',required=True);p.add_argument('--config',default='experiments/r65_neural_to_rule/r66b_scale_config.json');p.add_argument('--output',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());rows=[json.loads(x) for x in Path(a.predictions).read_text().splitlines() if x];clusters={}
 expected=cfg['rows_per_size']*len(cfg['entity_counts'])*cfg['queries_per_graph']*len(cfg['teacher_seeds'])
 if len(rows)!=expected or len({(int(x['seed']),x['query_id']) for x in rows})!=expected:raise RuntimeError('prediction-row count/uniqueness gate failed')
 for x in rows:
  k=(int(x['seed']),x['cluster_id']);z=clusters.setdefault(k,{'n':int(x['entity_count']),'t':0,'s':0,'total':0});gold=x['gold']=='TRUE';z['t']+=int((x['teacher']=='TRUE')==gold);z['s']+=int((x['student']=='TRUE')==gold);z['total']+=1
 rng=np.random.default_rng(cfg['bootstrap']['seed']);out={'study_id':'R66b','seed':cfg['bootstrap']['seed'],'resamples':cfg['bootstrap']['resamples'],'unit':'graph cluster stratified by entity count','per_seed':{}}
 for seed in cfg['teacher_seeds']:
  out['per_seed'][str(seed)]={}
  for n in cfg['entity_counts']:
   cs=[v for (ss,_),v in clusters.items() if ss==seed and v['n']==n];d=np.array([(x['t']-x['s'])/x['total'] for x in cs]);draws=np.empty(cfg['bootstrap']['resamples'])
   for i in range(len(draws)):draws[i]=np.mean(d[rng.integers(0,len(d),len(d))])
   out['per_seed'][str(seed)][str(n)]={'clusters':len(cs),'teacher_minus_student_pp':float(np.mean(d)*100),'ci95_pp':[float(np.quantile(draws,.025)*100),float(np.quantile(draws,.975)*100)],'bootstrap_draws':draws.tolist()}
 outpath=Path(a.output)
 if outpath.exists():raise FileExistsError(f'refusing to overwrite bootstrap output: {outpath}')
 outpath.parent.mkdir(parents=True,exist_ok=True);outpath.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'status':'BOOTSTRAP_COMPLETE','seed':out['seed'],'strata':sum(len(x) for x in out['per_seed'].values())},sort_keys=True))
if __name__=='__main__':main()
