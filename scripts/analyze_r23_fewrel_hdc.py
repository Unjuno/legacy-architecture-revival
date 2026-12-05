#!/usr/bin/env python3
"""Post-hoc descriptive per-relation analysis of audited R23 train predictions."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np

def main():
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();d=json.loads(a.archive.read_text())
 summary={m:{} for m in d['predictions']};conf={m:{} for m in d['predictions']}
 for method,rows in d['predictions'].items():
  counts={};matrix={}
  for ep,row in zip(d['episodes'],rows):
   classes=ep['classes']
   for g,pred in zip(row['gold'],row['pred']):
    gr=classes[g];pr=classes[pred]
    x=counts.setdefault(gr,{'tp':0,'fp':0,'fn':0,'support':0})
    x['support']+=1
    if gr==pr:x['tp']+=1
    else:
     x['fn']+=1;counts.setdefault(pr,{'tp':0,'fp':0,'fn':0,'support':0})['fp']+=1
    matrix.setdefault(gr,{})[pr]=matrix.setdefault(gr,{}).get(pr,0)+1
  out={}
  for rel,x in sorted(counts.items()):
   prec=x['tp']/(x['tp']+x['fp']) if x['tp']+x['fp'] else 0.;rec=x['tp']/(x['tp']+x['fn']) if x['tp']+x['fn'] else 0.;f1=2*prec*rec/(prec+rec) if prec+rec else 0.
   out[rel]={**x,'precision':prec,'recall':rec,'f1':f1}
  summary[method]=out;conf[method]=matrix
 result={'analysis_type':'POST_HOC_DESCRIPTIVE_ONLY','input_sha256':hashlib.sha256(a.archive.read_bytes()).hexdigest(),'n_episodes':len(d['episodes']),'n_query_predictions':sum(x['n'] for x in d['predictions']['A_lexical_hdc']),'per_relation_metrics':summary,'confusion_counts':conf,'tie_frequency':'NOT_RECORDED; similarity vectors were not archived'}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({'output':str(a.output),'relations':len(summary['A_lexical_hdc']),'analysis_type':result['analysis_type']}))
if __name__=='__main__':main()
