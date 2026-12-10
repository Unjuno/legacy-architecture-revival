#!/usr/bin/env python3
"""Independent R104 development prediction, closure, metric and gate replay."""
from __future__ import annotations
import argparse, gzip, hashlib, json, re
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
REL=('contains','precedes','assigned_to','derived_from');SEEDS=(17,29,43)
CLASSES=[f'{r}|{d}' for r in REL for d in ('source_first','source_second')]

def read_jsonl(path):
 p=Path(path);opener=gzip.open if p.suffix=='.gz' else open
 with opener(p,'rt',encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def compile_one(text,fields):
 pat=re.escape(text)
 for field in fields:
  ph=re.escape('{'+field+'}');value='|'.join(re.escape(x) for x in REL) if field.startswith('p') else r'r104_[0-9a-f]{12}'
  pat=pat.replace(ph,f'(?P<{field}>{value})')
 return re.compile('^'+pat+'$')
def parse_rule_independent(text,manifest):
 matches=[]
 for i,t in enumerate(manifest['rule_templates'][8:12],8):
  m=compile_one(t,('p1','p2','p3')).fullmatch(text)
  if m:matches.append((i,(m['p1'],m['p2'],m['p3'])))
 return matches[0] if len(matches)==1 else None
def parse_query_independent(text,manifest):
 matches=[]
 for i,t in enumerate(manifest['query_templates'][8:12],8):
  m=compile_one(t,('p','a','b')).fullmatch(text)
  if m:matches.append((i,(m['p'],m['a'],m['b'])))
 return matches[0] if len(matches)==1 else None
def nested_closure(edges,rule):
 if rule is None:return set()
 p1,p2,p3=rule;derived=set()
 for rel1,src,mid1 in edges:
  if rel1!=p1:continue
  for rel2,mid2,dst in edges:
   if rel2==p2 and mid1==mid2:derived.add((p3,src,dst))
 return derived
def entity_order(text):
 return sorted((m.start(),m.group(0)) for m in re.finditer(r'r104_[0-9a-f]{12}',text))
def direction_gold(fact):
 return fact['text'].find(fact['source'])<fact['text'].find(fact['target'])
def decoded_edges(row,preds,errors,where):
 edges=[]
 if len(preds)!=len(row['facts']):errors.append(f'{where}:fact_prediction_count')
 for idx,(fact,pred) in enumerate(zip(row['facts'],preds)):
  rel=pred.get('relation');sf=pred.get('source_first');mentions=entity_order(fact['text'])
  if rel is not None and rel not in REL:errors.append(f'{where}:bad_relation:{idx}')
  if sf is not None and not isinstance(sf,bool):errors.append(f'{where}:bad_direction:{idx}')
  if len(mentions)!=2:errors.append(f'{where}:mention_count:{idx}');continue
  if rel is not None and sf is not None:
   pair=mentions if sf else mentions[::-1];edges.append((rel,pair[0][1],pair[1][1]))
 return edges
def execute_derived(derived,rule,queries):
 if rule is None or any(q is None for q in queries):return [False]*len(queries)
 return [(q[0],q[1],q[2]) in derived for q in queries]
def macro_f1(gold,pred,labels):
 scores=[]
 for label in labels:
  tp=sum(g==label and p==label for g,p in zip(gold,pred));fp=sum(g!=label and p==label for g,p in zip(gold,pred));fn=sum(g==label and p!=label for g,p in zip(gold,pred))
  den=2*tp+fp+fn;scores.append(2*tp/den if den else 0.0)
 return float(np.mean(scores))
def stats_for_predictions(rows,flat,correct):
 gold_rel=[];gold_dir=[];pred_rel=[];pred_dir=[];answers=[];by_cluster=[];pair_by_cluster=[];offset=0
 for row in rows:
  n=len(row['facts']);part=flat[offset:offset+n];offset+=n
  gd=[direction_gold(f) for f in row['facts']];gr=[f['relation'] for f in row['facts']]
  gold_rel.extend(gr);gold_dir.extend(gd);pred_rel.extend([p['relation'] if p['relation'] is not None else 'ABSTAIN' for p in part]);pred_dir.extend([p['source_first'] for p in part])
  seg=correct[row['cluster_id']];answers.extend(seg);by_cluster.append(float(np.mean(seg)));pair_by_cluster.append(float(all(seg)))
 joint_g=[f'{r}|{"source_first" if d else "source_second"}' for r,d in zip(gold_rel,gold_dir)]
 joint_p=[f'{r}|{"source_first" if d else "source_second"}' if r!='ABSTAIN' and d is not None else 'ABSTAIN' for r,d in zip(pred_rel,pred_dir)]
 relation_acc=float(np.mean([g==p for g,p in zip(gold_rel,pred_rel)]));direction_acc=float(np.mean([g==p for g,p in zip(gold_dir,pred_dir)]));edge_acc=float(np.mean([a==b and c==d for a,b,c,d in zip(gold_rel,pred_rel,gold_dir,pred_dir)]))
 return {'fact_count':len(gold_rel),'relation_accuracy':relation_acc,'relation_macro_f1':macro_f1(gold_rel,pred_rel,REL),'direction_accuracy':direction_acc,'edge_exact_accuracy':edge_acc,'joint_edge_macro_f1':macro_f1(joint_g,joint_p,CLASSES),'invalid_prediction_rate':float(np.mean([r=='ABSTAIN' or d is None for r,d in zip(pred_rel,pred_dir)])),'answer_count':len(answers),'answer_accuracy':float(np.mean(answers)),'exact_query_pair_accuracy':float(np.mean(pair_by_cluster)),'cluster_accuracy':by_cluster,'query_pair_correct':pair_by_cluster,'answer_correct':answers},pair_by_cluster,by_cluster

def bootstrap_delta_independent(a,b,n=20000,seed=20261208):
 a=np.asarray(a,float);b=np.asarray(b,float)
 if a.ndim==1:a=a[None,:]
 if b.ndim==1:b=b[None,:]
 if b.shape[0]==1 and a.shape[0]>1:b=np.repeat(b,a.shape[0],axis=0)
 rng=np.random.Generator(np.random.PCG64(seed));values=np.empty(n);m=a.shape[1]
 for j in range(n):
  ix=rng.integers(0,m,m);values[j]=np.mean(a[:,ix])-np.mean(b[:,ix])
 return {'mean_delta':float(np.mean(a)-np.mean(b)),'ci95_percentile':[float(np.quantile(values,.025)),float(np.quantile(values,.975))]}
def bootstrap_max_independent(bp,a,f,n=20000,seed=20261208):
 bp=np.asarray(bp,float);a=np.asarray(a,float);f=np.asarray(f,float);rng=np.random.Generator(np.random.PCG64(seed));values=np.empty(n);m=bp.shape[1]
 for j in range(n):
  ix=rng.integers(0,m,m);values[j]=np.mean(bp[:,ix])-max(np.mean(a[ix]),np.mean(f[:,ix]))
 return {'mean_delta':float(np.mean(bp)-max(np.mean(a),np.mean(f))),'ci95_percentile':[float(np.quantile(values,.025)),float(np.quantile(values,.975))]}
def close(a,b,tol=1e-12):
 if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)) and len(a)==len(b):return all(close(x,y,tol) for x,y in zip(a,b))
 if isinstance(a,(int,float)) and isinstance(b,(int,float)):return abs(float(a)-float(b))<=tol
 return a==b

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--dev',type=Path,required=True);ap.add_argument('--predictions',type=Path,required=True);ap.add_argument('--metrics',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args()
 rows=read_jsonl(a.dev);preds=read_jsonl(a.predictions);metrics=json.loads(a.metrics.read_text());manifest=json.loads((ROOT/'experiments/r104_role_aware_pooling/template_manifest_v3.json').read_text());errors=[]
 if len(rows)!=4800 or len(preds)!=len(rows):errors.append('development_count_mismatch')
 expected_systems={'A','F','B_mean','B_pair','O'};expected_seed_keys={'A':{'deterministic'},'F':{str(x) for x in SEEDS},'B_mean':{str(x) for x in SEEDS},'B_pair':{str(x) for x in SEEDS},'O':{'gold'}}
 flattened=defaultdict(lambda:defaultdict(list));correct=defaultdict(lambda:defaultdict(dict));direction_correct=defaultdict(lambda:defaultdict(list));parser=Counter();oracle_parser=Counter();cell=Counter();cluster_ids=set()
 for ix,(row,record) in enumerate(zip(rows,preds)):
  cid=row['cluster_id'];cluster_ids.add(cid)
  if record.get('cluster_id')!=cid:errors.append(f'cluster_order_or_id:{ix}')
  cell[(row.get('schema_index'),row.get('orientation'))]+=1
  expected_r=(row['rule']['body1'],row['rule']['body2'],row['rule']['head']);parsed_r=parse_rule_independent(row['rule']['text'],manifest)
  parser['rules_total']+=1;parser['rules_correct']+=parsed_r is not None and parsed_r[1]==expected_r
  if parsed_r is None or parsed_r[1]!=expected_r:errors.append(f'rule_parse_mismatch:{cid}')
  if record.get('parsed_rule')!=list(expected_r):errors.append(f'recorded_rule_parse_mismatch:{cid}')
  queries=[]
  for q in row['queries']:
   got=parse_query_independent(q['text'],manifest);gold=(q['predicate'],q['source'],q['target']);parser['queries_total']+=1;parser['queries_correct']+=got is not None and got[1]==gold
   if got is None or got[1]!=gold:errors.append(f'query_parse_mismatch:{cid}')
   queries.append(got[1] if got else None)
  if record.get('parsed_queries')!=[list(q) if q else None for q in queries]:errors.append(f'recorded_query_parse_mismatch:{cid}')
  if record.get('gold_answers')!=[q['answer']=='TRUE' for q in row['queries']]:errors.append(f'gold_answer_record_mismatch:{cid}')
  system_data=record.get('systems',{})
  if set(system_data)!=expected_systems:errors.append(f'system_set:{cid}')
  gold_edges=[(f['relation'],f['source'],f['target']) for f in row['facts']];derived_gold=nested_closure(gold_edges,parsed_r[1] if parsed_r else None);oracle_answers=execute_derived(derived_gold,parsed_r[1] if parsed_r else None,queries)
  oracle_parser['rules_total']+=1;oracle_parser['rules_correct']+=parsed_r is not None and parsed_r[1]==expected_r;oracle_parser['queries_total']+=len(row['queries']);oracle_parser['queries_correct']+=sum(q is not None and q==(x['predicate'],x['source'],x['target']) for q,x in zip(queries,row['queries']))
  gold_answer=[q['answer']=='TRUE' for q in row['queries']]
  if oracle_answers!=gold_answer:errors.append(f'gold_oracle_answer_mismatch:{cid}')
  if system_data.get('O',{}).get('gold',{}).get('answers')!=oracle_answers:errors.append(f'O_answer_mismatch:{cid}')
  for system,keys in expected_seed_keys.items():
   if set(system_data.get(system,{}))!=keys:errors.append(f'seed_keys:{cid}:{system}')
   for seed in keys:
    entry=system_data.get(system,{}).get(seed,{})
    if system=='O':
     pred_answers=oracle_answers;facts_pred=[{'relation':f['relation'],'source_first':direction_gold(f)} for f in row['facts']]
    else:
     facts_pred=entry.get('facts',[]);edges=decoded_edges(row,facts_pred,errors,f'{cid}:{system}:{seed}');derived=nested_closure(edges,parsed_r[1] if parsed_r else None);pred_answers=execute_derived(derived,parsed_r[1] if parsed_r else None,queries)
    if pred_answers!=entry.get('answers',[]):errors.append(f'answer_vector_not_independent:{cid}:{system}:{seed}')
    if pred_answers!=entry.get('answers'):errors.append(f'answer_output_malformed:{cid}:{system}:{seed}')
    if len(pred_answers)!=len(row['queries']):errors.append(f'answer_count:{cid}:{system}:{seed}')
    seg=[x==y for x,y in zip(pred_answers,gold_answer)];correct[system][seed][cid]=seg
    if system!='O':flattened[system][seed].extend(facts_pred)
    if system=='O':direction_correct[system][seed].append([True]*len(row['facts']))
    else:direction_correct[system][seed].append([p.get('source_first')==direction_gold(f) for p,f in zip(facts_pred,row['facts'])])
 if len(cluster_ids)!=len(rows):errors.append('duplicate_cluster_ids')
 if len(cell)!=48 or any(v!=100 for v in cell.values()):errors.append('schema_orientation_balance')
 independent={};cluster_scores={};query_cluster_scores={};direction_cluster_scores={}
 for system,seedmap in correct.items():
  independent[system]={};cluster_scores[system]={};direction_cluster_scores[system]={}
  for seed,cids in seedmap.items():
   ordered=[rows_i['cluster_id'] for rows_i in rows];flat_correct=[x for cid in ordered for x in cids[cid]]
   if system=='O':flat=[{'relation':f['relation'],'source_first':direction_gold(f)} for row in rows for f in row['facts']]
   else:flat=flattened[system][seed]
   stats,pair_by_cluster,query_by_cluster=stats_for_predictions(rows,flat,{cid:cids[cid] for cid in ordered});independent[system][seed]=stats;cluster_scores[system][seed]=pair_by_cluster;query_cluster_scores.setdefault(system,{})[seed]=query_by_cluster
   dc=direction_correct[system][seed];direction_cluster_scores[system][seed]=[float(np.mean(x)) for x in dc]
   stored=metrics.get('per_system',{}).get(system,{}).get(seed,{})
   if system=='O':
    for field in ('answer_accuracy','exact_query_pair_accuracy','cluster_accuracy'):
     if not close(stats[field],stored.get(field)):errors.append(f'oracle_metric_mismatch:{field}')
    continue
   for field in ('relation_accuracy','relation_macro_f1','direction_accuracy','edge_exact_accuracy','joint_edge_macro_f1','invalid_prediction_rate','answer_accuracy','exact_query_pair_accuracy'):
    if not close(stats[field],stored.get(field)):errors.append(f'metric_mismatch:{system}:{seed}:{field}')
   if stats['answer_correct']!=stored.get('answer_correct'):errors.append(f'answer_correct_mismatch:{system}:{seed}')
   if not close(stats['cluster_accuracy'],stored.get('cluster_accuracy')):errors.append(f'cluster_metric_mismatch:{system}:{seed}')
  if system=='O':continue
  vals=list(independent[system].values());mean={k:float(np.mean([v[k] for v in vals])) for k in ('relation_accuracy','relation_macro_f1','direction_accuracy','edge_exact_accuracy','joint_edge_macro_f1','invalid_prediction_rate','answer_accuracy','exact_query_pair_accuracy')}
  for field,value in mean.items():
   if not close(value,metrics['per_system'][system]['mean'].get(field)):errors.append(f'mean_metric_mismatch:{system}:{field}')
 # Independently replay the registered paired resamples and readiness rules.
 a_scores=np.asarray(cluster_scores['A']['deterministic']);f=np.asarray([cluster_scores['F'][str(s)] for s in SEEDS]);bm=np.asarray([cluster_scores['B_mean'][str(s)] for s in SEEDS]);bp=np.asarray([cluster_scores['B_pair'][str(s)] for s in SEEDS]);bdir=np.asarray([direction_cluster_scores['B_pair'][str(s)] for s in SEEDS]);mdir=np.asarray([direction_cluster_scores['B_mean'][str(s)] for s in SEEDS])
 boot={'B_pair_minus_A':bootstrap_delta_independent(bp,a_scores),'B_pair_minus_F':bootstrap_delta_independent(bp,f),'B_pair_minus_B_mean':bootstrap_delta_independent(bp,bm),'B_pair_minus_max_A_F':bootstrap_max_independent(bp,a_scores,f),'H1b_B_pair_minus_B_mean_direction':bootstrap_delta_independent(bdir,mdir)}
 for name,result in boot.items():
  got=metrics.get('paired_bootstrap_deltas',{}).get(name,{})
  if not close(result['mean_delta'],got.get('mean_delta')) or not close(result['ci95_percentile'],got.get('ci95_percentile')):errors.append(f'bootstrap_mismatch:{name}')
 for system in ('A','F','B_mean','B_pair','O'):
  confidence=metrics.get('per_system_95_percentile_intervals',{}).get(system,{})
  for metric,values in [('exact_query_pair_accuracy',cluster_scores[system]),('answer_accuracy',query_cluster_scores[system]),('direction_accuracy',direction_cluster_scores[system])]:
   matrix=np.asarray(list(values.values()),dtype=float);rng=np.random.Generator(np.random.PCG64(20261208));means=np.empty(20000);m=matrix.shape[1]
   for j in range(20000):means[j]=float(np.mean(matrix[:,rng.integers(0,m,m)]))
   expected_ci=[float(np.quantile(means,.025)),float(np.quantile(means,.975))]
   got=confidence.get(metric,{})
   if not close(expected_ci,got.get('ci95_percentile')):errors.append(f'metric_ci_mismatch:{system}:{metric}')
 o=float(np.mean(cluster_scores['O']['gold']));a_mean=float(np.mean(a_scores));bp_mean=float(np.mean(bp));bp_min=min(independent['B_pair'][str(s)]['exact_query_pair_accuracy'] for s in SEEDS)
 gates={'oracle_100_percent':o==1.0,'A_exact_pair_below_90_percent':a_mean<.90,'B_pair_mean_exact_pair_at_least_95_percent':bp_mean>=.95,'B_pair_each_seed_exact_pair_at_least_90_percent':bp_min>=.90};expected='PASS_DEVELOPMENT_ADEQUACY' if all(gates.values()) else 'NOT_RUN_INADEQUATE_ORACLE_OR_BASELINE'
 if gates!=metrics.get('development_gates') or expected!=metrics.get('development_readiness'):errors.append('readiness_decision_mismatch')
 h1b=boot['H1b_B_pair_minus_B_mean_direction'];h1b_status='PASS' if h1b['mean_delta']>=.05 and h1b['ci95_percentile'][0]>0 else 'FAIL' if h1b['ci95_percentile'][1]<=0 else 'UNCERTAIN'
 if metrics.get('H1b_development_diagnostic',{}).get('status')!=h1b_status:errors.append('H1b_status_mismatch')
 for field in ('rules_total','rules_correct','queries_total','queries_correct'):
  if parser[field]!=metrics.get('parser_counts',{}).get(field):errors.append(f'parser_count_mismatch:{field}')
  if oracle_parser[field]!=metrics.get('oracle_parser_counts',{}).get(field):errors.append(f'oracle_parser_count_mismatch:{field}')
 report={'status':'PASS_INDEPENDENT_DEVELOPMENT_REPLAY' if not errors else 'FAIL_INDEPENDENT_DEVELOPMENT_REPLAY','errors':errors[:100],'error_count':len(errors),'clusters':len(rows),'fact_sentences':sum(len(r['facts']) for r in rows),'queries':sum(len(r['queries']) for r in rows),'schema_orientation_cells':len(cell),'cell_min':min(cell.values()) if cell else 0,'cell_max':max(cell.values()) if cell else 0,'independent_metrics':independent,'paired_bootstrap':boot,'development_gates':gates,'development_readiness':expected,'fit_unused_for_outcome_replay':True,'confirmation_read':False,'development_sha256':sha(a.dev),'predictions_sha256':sha(a.predictions),'metrics_sha256':sha(a.metrics)}
 report_path=a.report if a.report.is_absolute() else ROOT/a.report;report_path.parent.mkdir(parents=True,exist_ok=True);report_path.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:report[k] for k in ('status','error_count','clusters','schema_orientation_cells','development_readiness')},indent=2))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
