#!/usr/bin/env python3
"""Recompute preregistered paired cluster bootstrap for teacher vs rule student."""
import argparse,json
from pathlib import Path
import numpy as np

def main():
 p=argparse.ArgumentParser();p.add_argument('--predictions',required=True);p.add_argument('--output',required=True);p.add_argument('--resamples',type=int,default=10000);p.add_argument('--seed',type=int,default=65321);a=p.parse_args()
 rows=[json.loads(x) for x in Path(a.predictions).read_text().splitlines() if x.strip()];clusters={}
 for x in rows:
  key=(str(x['seed']),x['cluster_id']);z=clusters.setdefault(key,{'teacher':[],'student':[],'gold':[]});z['teacher'].append(x['teacher']=='TRUE');z['student'].append(x['student']=='TRUE');z['gold'].append(x['gold']=='TRUE')
 seeds=sorted({k[0] for k in clusters});report={'status':'PAIRED_TEACHER_STUDENT_CLUSTER_BOOTSTRAP','resamples':a.resamples,'seed':a.seed,'unit':'graph_cluster','difference':'teacher_accuracy_minus_student_accuracy','per_seed':{}}
 rng=np.random.default_rng(a.seed)
 for s in seeds:
  items=[v for (ss,_),v in clusters.items() if ss==s];t=np.array([np.mean(np.array(x['teacher'])==np.array(x['gold'])) for x in items]);st=np.array([np.mean(np.array(x['student'])==np.array(x['gold'])) for x in items]);delta=t-st
  draws=np.array([float(np.mean(delta[rng.integers(0,len(delta),len(delta))])) for _ in range(a.resamples)])
  report['per_seed'][s]={'teacher_accuracy':float(t.mean()),'student_accuracy':float(st.mean()),'difference_point':float(delta.mean()),'ci95_percentile':[float(np.quantile(draws,.025)),float(np.quantile(draws,.975))],'draws':draws.tolist(),'clusters':len(items)}
 Path(a.output).write_text(json.dumps(report,separators=(',',':'))+'\n')
 print(json.dumps({s:{k:v[k] for k in ('teacher_accuracy','student_accuracy','difference_point','ci95_percentile','clusters')} for s,v in report['per_seed'].items()},sort_keys=True))
if __name__=='__main__':main()
