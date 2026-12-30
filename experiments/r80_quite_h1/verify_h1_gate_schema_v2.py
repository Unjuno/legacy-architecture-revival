#!/usr/bin/env python3
"""Independent artifact and ProbLog replay for the frozen R80 dev run."""
from __future__ import annotations
import argparse,hashlib,json,math,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from problog import get_evaluatable
from problog.errors import InconsistentEvidenceError
from problog.program import PrologString

METHODS=("A_random_t5","B_pretrained_flan_t5")
SEEDS=(17,23,41)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):return [json.loads(s) for s in Path(p).read_text().splitlines() if s]
def solve(program):
 try:r=get_evaluatable().create_from(PrologString(program)).evaluate()
 except InconsistentEvidenceError:return {"status":"inconsistent_evidence","probability":None}
 except Exception as e:return {"status":"solver_error:"+type(e).__name__,"probability":None}
 if len(r)!=1:return {"status":"query_count_error","probability":None}
 try:v=float(next(iter(r.values())))
 except Exception:return {"status":"non_numeric_result","probability":None}
 if not math.isfinite(v) or not 0<=v<=1:return {"status":"invalid_probability","probability":None}
 return {"status":"numeric","probability":v}
def hierarchical_bootstrap(a_rows,b_rows,draws=10000,seed=20261206):
 """Paired seed -> source-network -> subnetwork -> query resampling."""
 def tree(rows):
  out=defaultdict(lambda:defaultdict(lambda:defaultdict(dict)))
  for s,x in rows:
   if x['answer_status']=='numeric':out[s][x['group']][x['subnetwork']][x['record_index']]=x
  return out
 at,bt=tree(a_rows),tree(b_rows);seeds=sorted(set(at)&set(bt))
 if not seeds:return {'draws':0,'seed':seed,'ci95_pp':None,'mean_pp':None}
 nets=sorted(set.intersection(*(set(at[s])&set(bt[s]) for s in seeds)))
 if not nets:return {'draws':0,'seed':seed,'ci95_pp':None,'mean_pp':None}
 rng=np.random.default_rng(seed);deltas=[]
 for _ in range(draws):
  sampled_seeds=rng.choice(seeds,size=len(seeds),replace=True);sampled_nets=rng.choice(nets,size=len(nets),replace=True);correct=[0,0];total=0
  for s in sampled_seeds:
   for net in sampled_nets:
    subs=sorted(set(at[s][net])&set(bt[s][net]));picked_subs=rng.choice(subs,size=len(subs),replace=True)
    for sub in picked_subs:
     qkeys=sorted(set(at[s][net][sub])&set(bt[s][net][sub]));picked_q=rng.choice(qkeys,size=len(qkeys),replace=True)
     for q in picked_q:
      correct[0]+=at[s][net][sub][q]['predicted_correct'];correct[1]+=bt[s][net][sub][q]['predicted_correct'];total+=1
  deltas.append(((correct[1]-correct[0])/total)*100 if total else float('nan'))
 lo,hi=np.quantile(deltas,[.025,.975])
 return {'draws':draws,'seed':seed,'ci95_pp':[float(lo),float(hi)],'mean_pp':float(np.mean(deltas)),'seed_count':len(seeds),'network_count':len(nets),'low_resolution_note':'A single development source network cannot establish network-level uncertainty; confirmation uses the frozen 5-network split.'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--run-dir',type=Path,required=True);a=ap.parse_args()
 dm=json.loads((a.data_dir/'data_manifest.json').read_text());sp=a.run_dir/'summary.json';partial=not sp.exists();sm=json.loads((a.run_dir/('partial.json' if partial else 'summary.json')).read_text())
 assert dm['stage']=='DEVELOPMENT_ONLY' and not dm['confirmation_created'] and not dm['official_test_requested']
 assert sha(a.run_dir/'predictions.jsonl')==sm['predictions_sha256']
 pred=rows(a.run_dir/'predictions.jsonl');train=rows(a.data_dir/'train.jsonl');dev=rows(a.data_dir/'development.jsonl')
 assert len(train)==583 and len(dev)==187
 run_keys=sorted({(x['method'],x['seed']) for x in pred})
 assert len(pred)==len(dev)*len(run_keys) and set(run_keys)<=set((m,s) for m in METHODS for s in SEEDS)
 index={(x['method'],x['seed'],x['group'],x['subnetwork'],x['kind'],x['record_index']):x for x in pred}
 assert len(index)==len(pred)
 outputs=[];all_oracle=True
 for method,seed in run_keys:
   by=defaultdict(list)
   for x in dev:by[(x['group'],x['subnetwork'])].append(x)
   ans=[]
   for (group,subnet),xs in sorted(by.items()):
    premises=sorted((x for x in xs if x['kind']=='premise'),key=lambda x:x['record_index'])
    qes=sorted((x for x in xs if x['kind']=='qe'),key=lambda x:x['record_index'])
    gold_p='\n'.join(x['target'] for x in premises)
    pred_p='\n'.join(index[(method,seed,group,subnet,'premise',x['record_index'])]['predicted_target'] for x in premises)
    for q in qes:
     p=index[(method,seed,group,subnet,'qe',q['record_index'])]['predicted_target']
     got=solve(pred_p+'\n'+p);oracle=solve(gold_p+'\n'+q['target'])
     if q['answer_status']=='numeric':
      expected=float(q['answer']);correct=got['status']=='numeric' and abs(got['probability']-expected)<=1e-4
      oracle_ok=oracle['status']=='numeric' and abs(oracle['probability']-expected)<=1e-4
     else:
      expected=None;correct=got['status']=='inconsistent_evidence';oracle_ok=oracle['status']=='inconsistent_evidence'
     all_oracle &= oracle_ok
     ans.append({'group':group,'subnetwork':subnet,'record_index':q['record_index'],'answer_status':q['answer_status'],'predicted_solver':got,'gold_solver':oracle,'predicted_correct':correct,'gold_program_correct':oracle_ok,'gold_answer':expected})
   numeric=[x for x in ans if x['answer_status']=='numeric']
   valid=sum(x['predicted_solver']['status']=='numeric' for x in numeric)
   run_preds=[x for x in pred if x['method']==method and x['seed']==seed];prem_preds=[x for x in run_preds if x['kind']=='premise'];qe_preds=[x for x in run_preds if x['kind']=='qe']
   valid_errors=[x['predicted_solver']['probability']-x['gold_answer'] for x in numeric if x['predicted_solver']['status']=='numeric']
   exact={'premise_program_exact_match_rate':sum(x['program_exact_match'] for x in prem_preds)/max(1,len(prem_preds)),'qe_program_exact_match_rate':sum(x['program_exact_match'] for x in qe_preds)/max(1,len(qe_preds)),'all_program_exact_match_rate':sum(x['program_exact_match'] for x in run_preds)/max(1,len(run_preds))}
   out={'method':method,'seed':seed,'answerable_qe':len(numeric),'numeric_accuracy':sum(x['predicted_correct'] for x in numeric)/len(numeric),'rmse_numeric_valid':float(np.sqrt(np.mean(np.square(valid_errors)))) if valid_errors else None,'solver_valid_rate':valid/len(numeric),'solver_valid_count':valid,'solver_status_counts':dict(__import__('collections').Counter(x['predicted_solver']['status'] for x in ans)),'undefined_qe':sum(x['answer_status']=='undefined_posterior' for x in ans),'undefined_correct':sum(x['predicted_correct'] for x in ans if x['answer_status']=='undefined_posterior'),'oracle_numeric_accuracy':sum(x['gold_program_correct'] for x in numeric)/len(numeric),'gold_undefined_exact':all(x['gold_program_correct'] for x in ans if x['answer_status']=='undefined_posterior'),'query_results':ans,**exact}
   outputs.append(out)
 assert len(outputs)==len(run_keys)
 for x in outputs:
  registered=next(y for y in sm['query_results'] if y['method']==x['method'] and y['seed']==x['seed'])
  for metric in ('answerable_qe','numeric_accuracy','rmse_numeric_valid','solver_valid_rate','solver_valid_count','solver_status_counts','undefined_qe','undefined_correct','oracle_numeric_accuracy','gold_undefined_exact','premise_program_exact_match_rate','qe_program_exact_match_rate','all_program_exact_match_rate'):
   if metric in registered:assert x[metric]==registered[metric],(metric,x['method'],x['seed'],x[metric],registered[metric])
 report={'status':'INDEPENDENT_PROBLOG_REPLAY_MATCH_PARTIAL' if partial else 'INDEPENDENT_PROBLOG_REPLAY_MATCH','python':sys.version.split()[0],'verifier_sha256':sha(Path(__file__).resolve()),'data_manifest_sha256':sha(a.data_dir/'data_manifest.json'),'partial_or_full_summary_sha256':sha(a.run_dir/('partial.json' if partial else 'summary.json')),'problog_replayed_qes':len(outputs)*62,'prediction_rows':len(pred),'predictions_sha256':sha(a.run_dir/'predictions.jsonl'),'gold_oracle_exact':all_oracle,'confirmation_scored':False,'per_seed':outputs}
 if len(outputs)==6:
  b=[x for x in outputs if x['method']==METHODS[1]];a_rows=[x for x in outputs if x['method']==METHODS[0]]
  gate={'all_gold_oracle_exact':all_oracle,'all_B_seeds_solver_valid_ge_95pct':all(x['solver_valid_rate']>=.95 for x in b),'A_mean_numeric_accuracy':float(np.mean([x['numeric_accuracy'] for x in a_rows])),'B_mean_numeric_accuracy':float(np.mean([x['numeric_accuracy'] for x in b])),'B_minus_A_pp':float((np.mean([x['numeric_accuracy'] for x in b])-np.mean([x['numeric_accuracy'] for x in a_rows]))*100)}
  gate['continue_to_confirmation']=bool(gate['all_gold_oracle_exact'] and gate['all_B_seeds_solver_valid_ge_95pct'] and gate['B_mean_numeric_accuracy']>=.50 and gate['B_minus_A_pp']>=5)
  bootstrap=hierarchical_bootstrap([(o['seed'],r) for o in outputs if o['method']==METHODS[0] for r in o['query_results']],[(o['seed'],r) for o in outputs if o['method']==METHODS[1] for r in o['query_results']])
  submitted=sm['development_gate']
  normalized={
   'A_random_t5':{'mean_numeric_accuracy':gate['A_mean_numeric_accuracy'],'minimum_seed_accuracy':min(x['numeric_accuracy'] for x in a_rows)},
   'B_pretrained_flan_t5':{'mean_numeric_accuracy':gate['B_mean_numeric_accuracy'],'minimum_seed_accuracy':min(x['numeric_accuracy'] for x in b)},
   'B_minus_A_pp':gate['B_minus_A_pp'],
   'all_gold_oracle_exact':gate['all_gold_oracle_exact'],
   'all_B_seeds_solver_valid_ge_95pct':gate['all_B_seeds_solver_valid_ge_95pct'],
   'continue_to_confirmation':gate['continue_to_confirmation']}
  assert submitted==normalized,(submitted,normalized)
  report['development_gate']=gate;report['development_bootstrap_diagnostic']=bootstrap
 out=a.run_dir/'verification.json';out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='per_seed'},indent=2,sort_keys=True))
if __name__=='__main__':main()
