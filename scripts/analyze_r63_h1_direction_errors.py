#!/usr/bin/env python3
"""Descriptive, post-score error stratification for the frozen R63 H1 run."""
import argparse, collections, hashlib, json
from pathlib import Path
import numpy as np

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def rows(path): return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--dev',required=True);ap.add_argument('--predictions',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
 dev=rows(a.dev);pred=rows(a.predictions)
 if len(dev)!=4800 or len(pred)!=4800: raise SystemExit('unexpected row count')
 result={'status':'DESCRIPTIVE_POST_SCORE_ANALYSIS','dev_sha256':sha(a.dev),'predictions_sha256':sha(a.predictions),'clusters':len(dev),'fact_count':sum(len(x['facts']) for x in dev),'systems':{}}
 for method,seeds in [('A',['deterministic']),('F',['11','23','37']),('B',['11','23','37'])]:
  method_result={}
  for seed in seeds:
   strata=collections.defaultdict(lambda:{'n':0,'relation_correct':0,'direction_correct':0,'joint_correct':0})
   total={'n':0,'relation_correct':0,'direction_correct':0,'joint_correct':0}
   for row,pr in zip(dev,pred):
    system=pr['systems'][method][seed]
    for fact,out in zip(row['facts'],system['facts']):
     gold_dir=fact['text'].index(fact['source'])<fact['text'].index(fact['target'])
     key=f"{fact['relation']}|template_{fact['template_id']}|{'source_first' if gold_dir else 'source_second'}"
     rec=strata[key]
     rc=out['relation']==fact['relation'];dc=out['source_first']==gold_dir
     for d in (rec,total):
      d['n']+=1;d['relation_correct']+=int(rc);d['direction_correct']+=int(dc);d['joint_correct']+=int(rc and dc)
   def finish(d):return {'n':d['n'],'relation_accuracy':d['relation_correct']/d['n'],'direction_accuracy':d['direction_correct']/d['n'],'joint_accuracy':d['joint_correct']/d['n']}
   method_result[seed]={'overall':finish(total),'relation_template_direction_strata':{k:finish(v) for k,v in sorted(strata.items())}}
  result['systems'][method]=method_result
 result['interpretation']='Descriptive only: no fitting, threshold changes, or example filtering. The held-out dev corpus assigns a single gold mention-direction to each relation×template cell, so these 16 strata diagnose systematic template-level direction generalization, not an independently sampled causal template effect.'
 Path(a.output).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'status':result['status'],'clusters':result['clusters'],'facts':result['fact_count']},sort_keys=True))
if __name__=='__main__':main()
