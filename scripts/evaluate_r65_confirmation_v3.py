#!/usr/bin/env python3
"""Score extracted R65 v3 rules and benchmark complete per-request routes."""
import argparse,hashlib,json,math,resource,sys,time,platform
from pathlib import Path
import numpy as np
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r65_neural_to_rule'))
from model_v3 import QueryMarkedRGCN,collate_queries
from runtime import answer_queries

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read_lines(p):return Path(p).read_text().splitlines()
def parse_rules(rows):return [(int(x['body1']),int(x['body2']),int(x['head'])) for x in rows]
def pct(a,p):return float(np.quantile(np.asarray(a,dtype=float),p))
def main():
 p=argparse.ArgumentParser();p.add_argument('--confirmation',required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--extraction',required=True);p.add_argument('--config',default='experiments/r65_neural_to_rule/configuration_v3.json');p.add_argument('--output',required=True);p.add_argument('--timing-repeats',type=int,default=3);a=p.parse_args()
 dev_path=Path(a.confirmation);teacher_dir=Path(a.teacher_dir);extraction=json.loads(Path(a.extraction).read_text());cfg=json.loads(Path(a.config).read_text());raw=read_lines(dev_path);rows=[json.loads(x) for x in raw]; oracle=json.loads((dev_path.parent/'oracle_rule_table.json').read_text());oracle_rules=parse_rules(oracle['rules']);
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 seeds={};saved=[];all_rules={}
 for seed in cfg['teacher']['seeds']:
  rules=parse_rules(extraction['seeds'][str(seed)]['rules']);all_rules[str(seed)]=rules
  model=QueryMarkedRGCN(hidden=cfg['teacher']['width']);model.load_state_dict(torch.load(teacher_dir/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));model.eval()
  t_correct=s_correct=o_correct=total=0;tc=[];sc=[];oc=[];paired=[]
  for row in rows:
   with torch.no_grad():logits=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
   tp=[bool(float(z)>=0) for z in logits];sp=answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']]);op=answer_queries(row['edges'],oracle_rules,[(q['source'],q['relation'],q['target']) for q in row['queries']]);gold=[q['answer']=='TRUE' for q in row['queries']]
   tr=sum(x==y for x,y in zip(tp,gold));sr=sum(x==y for x,y in zip(sp,gold));orr=sum(x==y for x,y in zip(op,gold));tc.append(tr/len(gold));sc.append(sr/len(gold));oc.append(orr/len(gold));paired.append(tc[-1]-sc[-1]);t_correct+=tr;s_correct+=sr;o_correct+=orr;total+=len(gold)
   for q,t,st,oo in zip(row['queries'],tp,sp,op):saved.append({'seed':seed,'cluster_id':row['cluster_id'],'query_id':q['query_id'],'gold':q['answer'],'teacher':'TRUE' if t else 'FALSE','student':'TRUE' if st else 'FALSE','oracle':'TRUE' if oo else 'FALSE'})
  seeds[str(seed)]={'teacher_accuracy':t_correct/total,'student_accuracy':s_correct/total,'oracle_accuracy':o_correct/total,'teacher_cluster_accuracy':tc,'student_cluster_accuracy':sc,'oracle_cluster_accuracy':oc,'teacher_minus_student_cluster_difference':paired,'student_rule_count':len(rules),'rule_table_matches_oracle':rules==oracle_rules}
 # Paired graph-cluster bootstrap (same seeded index draws across seeds)
 rng=np.random.default_rng(cfg['evaluation']['bootstrap_seed']);n=len(rows);draws={str(s):[] for s in cfg['teacher']['seeds']};all_ids=np.arange(n)
 for _ in range(cfg['evaluation']['bootstrap_resamples']):
  ix=rng.integers(0,n,n)
  for s in cfg['teacher']['seeds']:draws[str(s)].append(float(np.mean(np.asarray(seeds[str(s)]['teacher_minus_student_cluster_difference'])[ix])))
 for s in cfg['teacher']['seeds']:
  ds=draws[str(s)];seeds[str(s)]['teacher_minus_student_ci95']=[float(np.quantile(ds,.025)),float(np.quantile(ds,.975))]
  seeds[str(s)].pop('teacher_minus_student_cluster_difference')
 # Route latency: parse one JSON request, transform/infer/answer, materialize bool list. Model weights stay resident.
 timing={}
 for seed in cfg['teacher']['seeds']:
  rules=all_rules[str(seed)];model=QueryMarkedRGCN(hidden=cfg['teacher']['width']);model.load_state_dict(torch.load(teacher_dir/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));model.eval()
  def teacher_request(line):
   row=json.loads(line)
   with torch.no_grad():pred=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
   return [bool(float(z)>=0) for z in pred]
  def student_request(line):
   row=json.loads(line);return answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']])
  def oracle_request(line):
   row=json.loads(line);return answer_queries(row['edges'],oracle_rules,[(q['source'],q['relation'],q['target']) for q in row['queries']])
  # Warm-up is explicitly excluded from timing.
  for line in raw[:20]:teacher_request(line);student_request(line);oracle_request(line)
  results={}
  for route,fn in [('teacher',teacher_request),('student',student_request),('oracle',oracle_request)]:
   samples=[]
   for rep in range(a.timing_repeats):
    for line in raw:
     t0=time.perf_counter_ns();answer=fn(line);samples.append((time.perf_counter_ns()-t0)/1e6)
   results[route]={'requests':len(raw)*a.timing_repeats,'repeats':a.timing_repeats,'batch_size':1,'p50_ms_per_cluster':pct(samples,.5),'p95_ms_per_cluster':pct(samples,.95),'throughput_clusters_s':1000/float(np.mean(samples)),'throughput_queries_s':8000/float(np.mean(samples)),'latency_samples_ms':samples}
  timing[str(seed)]=results
 # Rule tables measured as exactly the serving artifact (16 triples); teacher parameter/checkpoint size also reported.
 sizes={}
 for s,rules in all_rules.items():
  payload=json.dumps(rules,separators=(',',':')).encode();sizes[s]={'rule_table_json_bytes':len(payload),'teacher_checkpoint_bytes':(teacher_dir/'models'/f'rgcn_seed{s}.pt').stat().st_size}
 report={'status':'H2_CONFIRMATION_EVALUATED','confirmation_sha256':sha(dev_path),'config_sha256':sha(a.config),'extraction_sha256':sha(a.extraction),'teacher_training_sha256':sha(teacher_dir/'teacher_training.json'),'evaluation_source_sha256':sha(Path(__file__)),'platform':platform.platform(),'python':sys.version,'torch':torch.__version__,'threads':torch.get_num_threads(),'route_timing_definition':'batch=1; each request reparses its saved JSON line; teacher includes query-graph tensorization, model forward and boolean outputs; student/oracle include edge traversal/join, query evaluation and boolean outputs; resident weights/table; no disk I/O, model load, or warm-up included','offline_teacher_training_seconds':json.loads((teacher_dir/'teacher_training.json').read_text())['training_wall_seconds'],'rule_table_sizes':sizes,'per_seed':seeds,'timing':timing,'shared_process_peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'energy':'NOT_MEASURED'}
 out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');pred_path=out.with_name('route_predictions.jsonl');pred_path.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in saved));print(json.dumps({'status':report['status'],'accuracies':{s:{k:v[k] for k in ('teacher_accuracy','student_accuracy','oracle_accuracy','rule_table_matches_oracle','teacher_minus_student_ci95')} for s,v in seeds.items()},'latency_ms':{s:{r:{k:v[k] for k in ('p50_ms_per_cluster','p95_ms_per_cluster','throughput_clusters_s')} for r,v in x.items()} for s,x in timing.items()}},sort_keys=True))
if __name__=='__main__':main()
