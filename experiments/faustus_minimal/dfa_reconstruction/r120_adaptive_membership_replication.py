"""R120: independent-block replication of active versus random membership acquisition."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,platform,random,resource,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve(); ROOT=HERE.parents[3]; R110=HERE.with_name('r110_family_generalization.py'); R110_SHA='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c'; PRO=ROOT/'research/R120_ADAPTIVE_DFA_MEMBERSHIP_REPLICATION_PREREGISTRATION_20261226.md'
sp=importlib.util.spec_from_file_location('r110_r119',R110); m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
SEED=1202026; BLOCKS=3; PER=512; QS=(12,16,24,32); BOOT=120202612; DRAWS=10000
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build(out):
 if sha(R110)!=R110_SHA:raise SystemExit('R110 source mismatch')
 out=Path(out)
 if out.exists():raise SystemExit(f'refusing overwrite {out}')
 cat=m.build_catalog()
 tasks=[]; block_ids=[]
 for block in range(1,BLOCKS+1):
  selected=random.Random(SEED+10007*block).sample(range(len(cat)),PER); block_ids.append(selected)
  for j,idx in enumerate(selected,1):
   rr=random.Random(SEED+1000003*idx+7919); initial=sorted(rr.sample(range(len(m.WORDS)),12))
   tasks.append({'task_id':f'b{block}-{j:03d}','block':block,'catalog_index':idx,'initial_word_ids':initial})
 data={'status':'R120_TASKS','seed':SEED,'catalog_size':len(cat),'blocks':BLOCKS,'per_block':PER,'independent_block_seed_offsets':[10007*b for b in range(1,BLOCKS+1)],'within_block_unique':True,'cross_block_overlap_allowed':True,'queries':list(QS),'tasks':tasks,'r110_sha256':sha(R110),'runner_sha256':sha(HERE),'protocol_sha256':sha(PRO)}
 out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(data,separators=(',',':'))+'\n')
 return {'catalog_size':len(cat),'tasks':len(tasks),'blocks':BLOCKS,'per_block':PER,'test_rows':'none; all rows are development'}
def active_choice(bits,unused,positives):
 n=bits.bit_count(); best=-1; chosen=None
 for q in unused:
  p=(bits&positives[q]).bit_count(); balance=min(p,n-p)
  if balance>best:best=balance;chosen=q
 return chosen

def run_task(task,cat,packed):
 table,positives,full=packed[2],packed[3],packed[4]; target=int(task['catalog_index']); initial=task['initial_word_ids']; initial_set=set(initial)
 rr=random.Random(SEED+5000003*target+131); random_order=[q for q in range(len(m.WORDS)) if q not in initial_set];rr.shuffle(random_order)
 outputs={};policy_queries={}
 for arm in ('random','active'):
  started=time.perf_counter_ns();bits=full; obs=list(initial);asked=set(initial); extras=[]; times={}
  for q in initial:
   y=int(table[target,q]); bits &= positives[q] if y else (full^positives[q])
  def capture(qbudget):
   ids=list(m.candidate_indices(bits)); chosen=ids[0]; equiv=m.equivalent(cat[chosen][:2],cat[target][:2])
   return {'candidate_count':len(ids),'unique_candidate':len(ids)==1,'chosen_catalog_index':chosen,'exact_language':bool(equiv),'target_in_candidates':target in ids,'elapsed_us':(time.perf_counter_ns()-started)/1000}
  outputs[arm]={'12':capture(12)};times['12']=outputs[arm]['12']['elapsed_us']
  budget=12;rand_cursor=0
  while budget<32:
   if arm=='random':q=random_order[rand_cursor];rand_cursor+=1
   else:q=active_choice(bits,[q for q in range(len(m.WORDS)) if q not in asked],positives)
   y=int(table[target,q]);asked.add(q);extras.append(q);obs.append([q,y]);bits &= positives[q] if y else (full^positives[q]);budget+=1
   if budget in QS:outputs[arm][str(budget)]=capture(budget);times[str(budget)]=outputs[arm][str(budget)]['elapsed_us']
  policy_queries[arm]={'initial':initial,'extra':extras,'answers':[int(table[target,q]) for q in extras]}
  outputs[arm]['elapsed_us_by_budget']=times
 return {'task_id':task['task_id'],'block':task['block'],'catalog_index':target,'policies':outputs,'query_ids':policy_queries}
def ci(d):
 a=np.asarray(d,dtype=np.float64);rng=np.random.Generator(np.random.PCG64(BOOT));v=np.empty(DRAWS)
 for i in range(DRAWS):v[i]=a[rng.integers(0,len(a),size=len(a))].mean()
 return [float(np.quantile(v,.025)),float(np.quantile(v,.975))]
def run(data_path,outdir):
 data=json.loads(Path(data_path).read_text());out=Path(outdir)
 if sha(R110)!=R110_SHA or data.get('runner_sha256')!=sha(HERE) or data.get('protocol_sha256')!=sha(PRO) or data.get('r110_sha256')!=R110_SHA:raise SystemExit('source/data binding mismatch')
 if data.get('status')!='R120_TASKS':raise SystemExit('unexpected task stage')
 if out.exists():raise SystemExit(f'refusing overwrite {out}')
 t0=time.perf_counter();cpu0=resource.getrusage(resource.RUSAGE_SELF);cat=m.build_catalog();packed=m.outcome_table(cat)
 out.mkdir(parents=True);outputs=[];partial=False
 for i,t in enumerate(data['tasks']):
  outputs.append(run_task(t,cat,packed))
  if (i+1)%32==0:
   now=resource.getrusage(resource.RUSAGE_SELF)
   cpu=(now.ru_utime+now.ru_stime)-(cpu0.ru_utime+cpu0.ru_stime)
   if cpu>1800 or now.ru_maxrss>1024*1024:
    partial=True;break
 summary={'status':'R120_RESOURCE_LIMIT_PARTIAL' if partial else 'R120_DEVELOPMENT_COMPLETE','data_sha256':sha(data_path),'runner_sha256':sha(HERE),'protocol_sha256':sha(PRO),'r110_sha256':R110_SHA,'per_block':{},'overall_descriptive':{},'completed_tasks':len(outputs),'resource_cap_hit':partial}
 for b in range(1,BLOCKS+1):
  rows=[x for x in outputs if x['block']==b]; rec={}
  if not rows: continue
  for q in QS:
   qrec={}
   for arm in ('random','active'):
    z=[x['policies'][arm][str(q)] for x in rows]; qrec[arm]={'exact_n':sum(y['exact_language'] for y in z),'exact_rate':np.mean([y['exact_language'] for y in z]).item(),'unique_n':sum(y['unique_candidate'] for y in z),'unique_rate':np.mean([y['unique_candidate'] for y in z]).item(),'candidate_median':float(np.median([y['candidate_count'] for y in z])),'candidate_max':max(y['candidate_count'] for y in z),'route_median_us':float(np.median([y['policies'][arm]['elapsed_us_by_budget'][str(q)] for y in rows])),'route_p95_us':float(np.quantile([y['policies'][arm]['elapsed_us_by_budget'][str(q)] for y in rows],.95))}
   delta=np.asarray([int(x['policies']['active'][str(q)]['exact_language'])-int(x['policies']['random'][str(q)]['exact_language']) for x in rows]); qrec['active_minus_random']={'mean':float(delta.mean()),'ci95':ci(delta)}
   rec[str(q)]=qrec
  summary['per_block'][str(b)]=rec
 for q in QS:
  summary['overall_descriptive'][str(q)]={arm:{'exact_n':sum(x['policies'][arm][str(q)]['exact_language'] for x in outputs),'n':len(outputs),'unique_n':sum(x['policies'][arm][str(q)]['unique_candidate'] for x in outputs)} for arm in ('random','active')}
 if not partial:
  primary=[summary['per_block'][str(b)]['24']['active_minus_random'] for b in range(1,4)]
  summary['primary_disposition']='SUPPORTS_ACTIVE_ACQUISITION' if all(x['mean']>=.05 and x['ci95'][0]>0 for x in primary) else ('FAIL_NO_ACTIVE_GAIN' if all(x['ci95'][1]<=0 for x in primary) else 'UNCERTAIN')
 u=resource.getrusage(resource.RUSAGE_SELF);summary['cpu_seconds']=(u.ru_utime+u.ru_stime)-(cpu0.ru_utime+cpu0.ru_stime);summary['wall_seconds']=time.perf_counter()-t0;summary['peak_rss_kib']=int(u.ru_maxrss);summary['environment']={'python':__import__('sys').version,'numpy':np.__version__,'platform':platform.platform(),'cpu_model':m.cpu_model_name(),'visible_cpu_count':os.cpu_count()}
 (out/'routes.json').write_text(json.dumps(outputs,separators=(',',':'))+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');return summary
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest='cmd',required=True);b=s.add_parser('build');b.add_argument('--out',required=True);r=s.add_parser('run');r.add_argument('--data',required=True);r.add_argument('--out-dir',required=True);a=p.parse_args();print(json.dumps(build(a.out) if a.cmd=='build' else run(a.data,a.out_dir),indent=2))
if __name__=='__main__':main()
