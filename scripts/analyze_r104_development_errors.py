#!/usr/bin/env python3
"""Exploratory post-screen R104 error strata; reads saved dev and predictions only."""
from __future__ import annotations
import argparse,gzip,json
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SYSTEM_SEEDS={'A':['deterministic'],'F':['17','29','43'],'B_mean':['17','29','43'],'B_pair':['17','29','43']}
REL=('contains','precedes','assigned_to','derived_from')
def read(path):
 p=Path(path);op=gzip.open if p.suffix=='.gz' else open
 with op(p,'rt',encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def acc(c):return {'n':c[0],'correct':c[1],'accuracy':c[1]/c[0] if c[0] else None}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--dev',type=Path,required=True);ap.add_argument('--predictions',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 rows=read(a.dev);preds=read(a.predictions);out={'status':'EXPLORATORY_POST_SCREEN_ERROR_STRATA','confirmation_read':False,'thresholds_changed':False,'systems':{}}
 for system,seeds in SYSTEM_SEEDS.items():
  out['systems'][system]={}
  for seed in seeds:
   relation=defaultdict(lambda:[0,0]);direction=defaultdict(lambda:[0,0]);template=defaultdict(lambda:[0,0]);joint=Counter();schema=defaultdict(lambda:[0,0]);orientation=defaultdict(lambda:[0,0]);offset=defaultdict(int)
   for row,rec in zip(rows,preds):
    fs=rec['systems'][system][seed]['facts'];gold=row['facts']
    for f,p in zip(gold,fs):
     r=f['relation'];gd=f['text'].find(f['source'])<f['text'].find(f['target']);pr=p['relation'];pd=p['source_first']
     relation[r][0]+=1;relation[r][1]+=pr==r
     direction[r][0]+=1;direction[r][1]+=pd==gd
     template[(r,f['template_id'])][0]+=1;template[(r,f['template_id'])][1]+=(pr==r and pd==gd)

     pred_dir='none' if pd is None else ('source_first' if pd else 'source_second')
     if pr!=r or pd!=gd:joint[(r,'source_first' if gd else 'source_second','ABSTAIN' if pr is None else pr,pred_dir)]+=1
    cluster_ok=all(x==y for x,y in zip(rec['systems'][system][seed]['answers'],rec['gold_answers']))
    schema[(row['schema_index'],row['orientation'])][0]+=1;schema[(row['schema_index'],row['orientation'])][1]+=cluster_ok
    orientation[row['orientation']][0]+=1;orientation[row['orientation']][1]+=cluster_ok
   out['systems'][system][seed]={
    'relation_accuracy_by_gold_relation':{k:acc(v) for k,v in sorted(relation.items())},
    'direction_accuracy_by_gold_relation':{k:acc(v) for k,v in sorted(direction.items())},
    'joint_edge_accuracy_by_dev_template_id':{f'{r}:t{t}':acc(v) for (r,t),v in sorted(template.items())},
    'most_common_joint_prediction_errors':[{'gold_relation':k[0],'gold_direction':k[1],'pred_relation':k[2],'pred_direction':k[3],'count':v} for k,v in joint.most_common(20)],
    'exact_query_pair_accuracy_by_orientation':{k:acc(v) for k,v in sorted(orientation.items())},
    'exact_query_pair_accuracy_by_schema_orientation':{f'{k[0]}:{k[1]}':acc(v) for k,v in sorted(schema.items())}}
 output=a.output if a.output.is_absolute() else ROOT/a.output;output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'status':out['status'],'clusters':len(rows),'systems':list(out['systems']),'confirmation_read':False},indent=2))
if __name__=='__main__':main()
