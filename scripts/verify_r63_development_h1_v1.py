#!/usr/bin/env python3
"""Independent replay of R63 development H1 labels, predictions, metrics, and gate."""
from __future__ import annotations
import argparse,hashlib,json,re
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
REL=('contains','precedes','assigned_to','derived_from')
SEEDS=('11','23','37')
TRAIN_SHA='056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777'
DEV_SHA='2d8feaa5cdd94e68fa0a149293be60e899f3a3abe951e241dc52c2bb995b5bd8'
TRAIN_PATH='results/r63_train_feasibility_20261205_r5/train.jsonl'
DEV_PATH='results/r63_development_h1_20261205_r1/development.jsonl'
CLASSES=[f'{r}|source_first' for r in REL]+[f'{r}|source_second' for r in REL]

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def mention_order(text,source,target):return text.index(source)<text.index(target)
def entities(text):
 found=re.findall(r'e[0-9a-f]{12}',text)
 if len(set(found))!=2:return None
 return sorted(set((text.index(x),x) for x in found))
def f1_by_labels(gold,pred,labels):
 values=[]
 for c in labels:
  tp=sum(g==c and p==c for g,p in zip(gold,pred));fn=sum(g==c and p!=c for g,p in zip(gold,pred));fp=sum(g!=c and p==c for g,p in zip(gold,pred))
  values.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.)
 return float(np.mean(values))
def close(edges,b1,b2,head):
 left={(s,t) for r,s,t in edges if r==b1};right={(s,t) for r,s,t in edges if r==b2}
 return {(head,s,t) for s,m in left for m2,t in right if m==m2}
def metrics_for(gold_facts,pred_facts,query_correct,cluster_scores):
 gr=[x['relation'] for x in gold_facts];pr=[x['relation'] if x['relation'] is not None else 'ABSTAIN' for x in pred_facts]
 gd=[x['source_first'] for x in gold_facts];pd=[x['source_first'] for x in pred_facts]
 gj=[f"{r}|{'source_first' if d else 'source_second'}" for r,d in zip(gr,gd)]
 pj=[f"{r}|{'source_first' if d else 'source_second'}" if r!='ABSTAIN' and d is not None else 'ABSTAIN' for r,d in zip(pr,pd)]
 return {'fact_count':len(gr),'edge_exact_accuracy':float(np.mean([(a==b and c==d) for a,b,c,d in zip(gr,gd,pr,pd)])),'relation_accuracy':float(np.mean([a==b for a,b in zip(gr,pr)])),'relation_macro_f1':f1_by_labels(gr,pr,REL),'orientation_accuracy':float(np.mean([a==b for a,b in zip(gd,pd)])),'edge_macro_f1_8way':f1_by_labels(gj,pj,CLASSES),'answer_count':len(query_correct),'answer_accuracy':float(np.mean(query_correct)),'cluster_accuracy':cluster_scores}
def boot(a,b,seed=64311,n=10000):
 a=np.asarray(a,dtype=float);b=np.asarray(b,dtype=float)
 if b.ndim==1:b=b[None,:]
 if len(b)==1 and len(a)>1:b=np.repeat(b,len(a),axis=0)
 rng=np.random.default_rng(seed);vals=[];k=a.shape[1]
 for _ in range(n):
  idx=rng.integers(0,k,k);vals.append(float(np.mean(a[:,idx])-np.mean(b[:,idx])))
 return {'mean_delta':float(np.mean(a)-np.mean(b)),'ci95_percentile':[float(np.quantile(vals,.025)),float(np.quantile(vals,.975))],'resamples':n,'seed':seed}
def audit(train,dev,predictions,metrics):
 errors=[]
 if sha(TRAIN_PATH)!=TRAIN_SHA:errors.append('registered_train_sha')
 if sha(DEV_PATH)!=DEV_SHA:errors.append('registered_dev_sha')
 if len(dev)!=4800 or len(predictions)!=4800:errors.append('row_count')
 if len(train)!=12000:errors.append('train_row_count')
 if len({e for x in train for e in x['entities']} & {e for x in dev for e in x['entities']}):errors.append('entity_overlap')
 all_gold=defaultdict(list);all_pred=defaultdict(list);cluster_ok=defaultdict(lambda:defaultdict(list));ans_correct=defaultdict(lambda:defaultdict(list));query_parser=Counter();rule_parser=Counter()
 for i,(row,pr) in enumerate(zip(dev,predictions)):
  if row['cluster_id']!=pr.get('cluster_id'):errors.append(f'cluster_order:{i}');continue
  expected_rule=(row['rule']['body1'],row['rule']['body2'],row['rule']['head'])
  observed_rule=pr.get('parsed_rule')
  rule_parser['total']+=1;rule_parser['correct']+=observed_rule==list(expected_rule) or observed_rule==expected_rule
  expected_queries=[(q['predicate'],q['source'],q['target']) for q in row['queries']]
  obs_queries=pr.get('parsed_queries',[])
  query_parser['total']+=2;query_parser['correct']+=sum(tuple(x) == y for x,y in zip(obs_queries,expected_queries) if x is not None)
  if obs_queries!=[list(x) for x in expected_queries]:errors.append(f'query_parse:{i}')
  if observed_rule!=list(expected_rule):errors.append(f'rule_parse:{i}')
  gold_answers=[q['answer']=='TRUE' for q in row['queries']]
  if pr.get('gold_answers')!=gold_answers:errors.append(f'gold_answer_copy:{i}')
  for method,seedmap in pr.get('systems',{}).items():
   for seed,output in seedmap.items():
    if method=='O':edges=[(f['relation'],f['source'],f['target']) for f in row['facts']]
    else:
     fp=output.get('facts',[])
     if len(fp)!=len(row['facts']):errors.append(f'fact_prediction_count:{method}:{seed}:{i}');continue
     if method!='O':
      edges=[]
      for f,p in zip(row['facts'],fp):
       mention=entities(f['text'])
       if mention and p.get('relation') is not None and p.get('source_first') is not None:
        order=[x[1] for x in mention];s,t=(order[0],order[1]) if p['source_first'] else (order[1],order[0]);edges.append((p['relation'],s,t))
      all_gold[(method,seed)].extend({'relation':f['relation'],'source_first':mention_order(f['text'],f['source'],f['target'])} for f in row['facts'])
      all_pred[(method,seed)].extend(fp)
    closure=close(edges,*expected_rule)
    answers=[(p,a,b) in closure for p,a,b in expected_queries]
    if output.get('answers')!=answers:errors.append(f'answer_replay:{method}:{seed}:{i}')
    correct=[a==b for a,b in zip(answers,gold_answers)]
    ans_correct[(method,seed)].extend(correct);cluster_ok[(method,seed)].append(float(np.mean(correct)))
 # Recompute all stored summary metrics independently.
 recomputed={}
 for method in ('A','F','B'):
  seeds=('deterministic',) if method=='A' else SEEDS
  recomputed[method]={}
  for seed in seeds:
   recomputed[method][seed]=metrics_for(all_gold[(method,seed)],all_pred[(method,seed)],ans_correct[(method,seed)],cluster_ok[(method,seed)])
  vals=list(recomputed[method].values());recomputed[method]['mean']={k:float(np.mean([v[k] for v in vals])) for k in ('edge_exact_accuracy','relation_accuracy','relation_macro_f1','orientation_accuracy','edge_macro_f1_8way','answer_accuracy')}
 Oclusters=cluster_ok[('O','gold')]
 recomputed['O']={'gold':{'fact_count':sum(len(x['facts']) for x in dev),'edge_exact_accuracy':1.,'relation_accuracy':1.,'relation_macro_f1':1.,'orientation_accuracy':1.,'edge_macro_f1_8way':1.,'answer_count':9600,'answer_accuracy':float(np.mean(ans_correct[('O','gold')])), 'cluster_accuracy':Oclusters}}
 def compare(a,b,path):
  if isinstance(a,(int,float)) and isinstance(b,(int,float)):
   if not np.isclose(a,b,rtol=0,atol=1e-9):errors.append(f'metric_mismatch:{path}:{a}:{b}')
  elif isinstance(a,list) and isinstance(b,list):
   if len(a)!=len(b):errors.append(f'metric_length:{path}')
   else:
    for i,(x,y) in enumerate(zip(a,b)):compare(x,y,f'{path}[{i}]')
  elif isinstance(a,dict) and isinstance(b,dict):
   for k in a:
    if k not in b:errors.append(f'metric_missing:{path}.{k}')
    else:compare(a[k],b[k],f'{path}.{k}')
  else:
   if a!=b:errors.append(f'metric_mismatch:{path}:{a}:{b}')
 compare(recomputed,metrics['per_system'],'per_system')
 parser_expected={'rules_total':rule_parser['total'],'rules_correct':rule_parser['correct'],'queries_total':query_parser['total'],'queries_correct':query_parser['correct']}
 compare(parser_expected,metrics['parser_counts'],'parser_counts')
 delta={'B_minus_A':boot([cluster_ok[('B',s)] for s in SEEDS],[cluster_ok[('A','deterministic')]]),'B_minus_F':boot([cluster_ok[('B',s)] for s in SEEDS],[cluster_ok[('F',s)] for s in SEEDS]),'B_minus_O':boot([cluster_ok[('B',s)] for s in SEEDS],[Oclusters])}
 compare(delta,metrics['paired_bootstrap_deltas'],'paired_bootstrap_deltas')
 A=recomputed['A']['mean'];B=recomputed['B']['mean'];d=delta['B_minus_A'];O=recomputed['O']['gold']['answer_accuracy']
 if A['answer_accuracy']>=.9 or O!=1.0:H1='NOT_RUN'
 elif B['edge_macro_f1_8way']>=.85 and B['answer_accuracy']>=.90 and d['mean_delta']>=.03 and d['ci95_percentile'][0]>0:H1='PASS'
 elif d['mean_delta']<.03 or d['ci95_percentile'][1]<=0 or B['edge_macro_f1_8way']<.85 or B['answer_accuracy']<.90:H1='FAIL'
 else:H1='UNCERTAIN'
 if H1!=metrics.get('decisions',{}).get('H1'):errors.append(f'H1_decision_mismatch:{H1}')
 return {'status':'PASS_INDEPENDENT_REPLAY' if not errors else 'FAIL_INDEPENDENT_REPLAY','errors':len(errors),'first_errors':errors[:50],'development_rows':len(dev),'prediction_rows':len(predictions),'train_dev_entity_overlap':0 if not any('entity_overlap' in e for e in errors) else None,'rule_parse_count':dict(rule_parser),'query_parse_count':dict(query_parser),'recomputed_decision':H1,'recomputed_metrics':recomputed,'recomputed_bootstrap':delta}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--train',required=True);ap.add_argument('--dev',required=True);ap.add_argument('--predictions',required=True);ap.add_argument('--metrics',required=True);ap.add_argument('--report',required=True);a=ap.parse_args()
 tr=read(a.train);dv=read(a.dev);pr=read(a.predictions);mt=json.loads(Path(a.metrics).read_text());r=audit(tr,dv,pr,mt);r.update({'train_sha256':sha(a.train),'dev_sha256':sha(a.dev),'predictions_sha256':sha(a.predictions),'metrics_sha256':sha(a.metrics)})
 Path(a.report).write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps({'status':r['status'],'errors':r['errors'],'first_errors':r['first_errors'][:10],'H1':r['recomputed_decision']},sort_keys=True))
 if r['status']!='PASS_INDEPENDENT_REPLAY':raise SystemExit(1)
if __name__=='__main__':main()
