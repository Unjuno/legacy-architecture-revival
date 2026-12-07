#!/usr/bin/env python3
"""Independent R86 prediction, quality, timing and H3 gate verification."""
from __future__ import annotations
import argparse,hashlib,json,math
from collections import defaultdict,deque
from pathlib import Path
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'experiments'))
from common import ROOT,sha,verify_lock,verify_checkpoint_set
from r85_gnn_adequacy.verify_dev import numpy_logit,load_numpy_state
SEEDS=(8517,8529,8543);CLUSTERS=5;PER_CLUSTER=200;BOOT=10000;BOOT_SEED=86101
STRATA=('negative','positive_depth_5','positive_depth_6','positive_depth_7','positive_depth_8')
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def bfs(edges,facts):
 adj=[[] for _ in range(16)]
 for a,b in edges:adj[a].append(b)
 d=[None]*16;q=deque()
 for f in facts:
  if d[f] is None:d[f]=0;q.append(f)
 while q:
  x=q.popleft()
  for y in adj[x]:
   if d[y] is None:d[y]=d[x]+1;q.append(y)
 return d
def marker_closure(edges):
 reach=[1<<i for i in range(16)]
 for a,b in edges:reach[a]|=1<<b
 operations=len(edges)
 change=True
 while change:
  change=False
  for a in range(16):
   e=reach[a];p=reach[a]
   while p:
    bit=p&-p;p^=bit;e|=reach[bit.bit_length()-1];operations+=1
   if e!=reach[a]:reach[a]=e;change=True
 return reach,operations
def marker_answer(closure,facts,target):
 checks=0;bit=1<<target
 for f in facts:
  checks+=1
  if closure[f]&bit:return 1,checks
 return 0,checks
def quant(values):
 v=np.sort(np.asarray(values,dtype=np.float64));return [float(v[math.floor(.025*(len(v)-1))]),float(v[math.floor(.975*(len(v)-1))])]
def bootstrap_indices():
 rng=np.random.default_rng(BOOT_SEED)
 return np.concatenate([rng.integers(c*200,(c+1)*200,size=(BOOT,200),endpoint=False) for c in range(CLUSTERS)],axis=1)
def rowread(p):
 with p.open() as f:
  for line in f:yield json.loads(line)
def amortized_full_path(run):
 rows=list(rowread(Path(run['timings_path'])))
 if len(rows)!=1000:raise ValueError('full-path amortization requires 1,000 theory timing rows')
 components=run['components_ns'];shared=sum(components[k] for k in ('sidecar_read_and_parse','input_file_read','output_file_write'))
 return np.asarray([r['elapsed_ns']+shared/len(rows) for r in rows],dtype=np.float64)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--models',type=Path,required=True);ap.add_argument('--benchmark',type=Path,required=True);ap.add_argument('--code-lock',type=Path,required=True);ap.add_argument('--data-audit',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args()
 if a.report.exists():raise SystemExit('refusing existing H3 report')
 lock=verify_lock(a.code_lock);checkpoints=verify_checkpoint_set(lock);audit=json.loads(a.data_audit.read_text());timing=json.loads((a.benchmark/'benchmark_report.json').read_text())
 if audit.get('status')!='PASS_R86_CONFIRM_DATA_AUDIT' or timing.get('status')!='ROUTE_TIMING_COMPLETE_UNSCORED' or timing.get('gold_opened') is not False:raise ValueError('missing passing data audit or unscored input-only timing report')
 if audit.get('code_lock_sha256')!=sha(a.code_lock) or timing.get('code_lock_sha256')!=sha(a.code_lock):raise ValueError('code lock mismatch')
 for name in ('confirm_inputs.jsonl','confirm_gold.jsonl','timing_subsets.jsonl'):
  if audit.get('data_hashes',{}).get(name)!=sha(a.archive/name):raise ValueError(f'data-audit hash mismatch: {name}')
 if timing.get('archive_sha256')!=sha(a.archive/'SHA256SUMS') or timing.get('data_audit_sha256')!=sha(a.data_audit):raise ValueError('benchmark archive/audit hash mismatch')
 if timing.get('repeats')!=7 or timing.get('Q_values')!=[1,16,64,256] or timing.get('seeds')!=list(SEEDS):raise ValueError('benchmark configuration differs from frozen protocol')
 for folder in (a.archive,a.models,a.benchmark,a.benchmark/'predictions',a.benchmark/'timings'):
  sumfile=folder/'SHA256SUMS'
  if not sumfile.exists():continue
  seen=set()
  for line in sumfile.read_text().splitlines():
   h,n=line.split('  ',1);p=folder/n
   if n in seen or n=='SHA256SUMS' or not p.is_file() or sha(p)!=h:raise ValueError(f'checksum failure {folder}/{n}')
   seen.add(n)
  actual={p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file() and p.name!='SHA256SUMS'}
  if seen!=actual:raise ValueError(f'checksum coverage mismatch {folder}')
 inputs=[json.loads(x) for x in (a.archive/'confirm_inputs.jsonl').read_text().splitlines()];gold=[json.loads(x) for x in (a.archive/'confirm_gold.jsonl').read_text().splitlines()];subsets=[json.loads(x) for x in (a.archive/'timing_subsets.jsonl').read_text().splitlines()]
 ids_by_theory=[{q['query_id']:q for q in row['queries']} for row in inputs];gold_by_theory=[{q['query_id']:q for q in row['queries']} for row in gold]
 labels={};query_inputs={};theory_ids=[]
 for idx,(inp,goldrow) in enumerate(zip(inputs,gold)):
  if inp['theory_id']!=goldrow['theory_id'] or hashlib.sha256(canonical(inp)).hexdigest()!=goldrow['input_sha256']:raise ValueError('confirmation input/gold hash mismatch')
  theory_ids.append(inp['theory_id']);gm=gold_by_theory[idx];im=ids_by_theory[idx]
  if set(gm)!=set(im):raise ValueError('gold/input query mismatch')
  for qid,q in im.items():
   z=gm[qid];dist=bfs(inp['edges'],q['facts'])[q['target']];label=int(dist is not None);stratum='negative' if dist is None else f'positive_depth_{dist}'
   if z['label']!=label or z['shortest_depth']!=dist or z['stratum']!=stratum:raise ValueError(f'confirmation gold/BFS mismatch {inp["theory_id"]}/{qid}')
   labels[(inp['theory_id'],qid)]=label;query_inputs[(inp['theory_id'],qid)]=(inp['edges'],q['facts'],q['target'])
 # One authoritative set of outputs per route/seed comes from Q=256, repeat 0. Replay every row once; other repeats/subsets must match it.
 run_by={(r['route'],r.get('seed'),r['q'],r['repeat']):r for r in timing['runs']}
 expected_runs={(route,seed,q,rep) for q in (1,16,64,256) for rep in range(7) for route,seed in [('marker',None)]+[('gnn',s) for s in SEEDS]}
 if len(run_by)!=112 or set(run_by)!=expected_runs:raise ValueError(f'timing run set mismatch: got {len(run_by)} runs')
 reference={};reference_files={};marker_closure_or_ops=0;marker_fact_membership_checks=0;marker_edge_initialization_visits=0
 for route,seed in [('marker',None)]+[('gnn',s) for s in SEEDS]:
  r=run_by[(route,seed,256,0)];p=Path(r['output_path']);tpath=Path(r['timings_path'])
  if not p.is_file() or sha(p)!=r['output_sha256'] or sha(tpath)!=r['timings_sha256']:raise ValueError('Q256 reference output hash mismatch')
  pred={};theory_times={}
  output_rows=list(rowread(p));timing_rows=list(rowread(tpath))
  if len(output_rows)!=1000 or len(timing_rows)!=1000:raise ValueError('Q256 reference theory count mismatch')
  state=load_numpy_state(checkpoints[seed],seed) if route=='gnn' else None
  for i,(out,trow) in enumerate(zip(output_rows,timing_rows)):
   inp=inputs[i]
   if out.get('theory_id')!=inp['theory_id'] or trow.get('theory_id')!=inp['theory_id'] or trow.get('query_count')!=256 or len(trow.get('batch1_query_ns',[]))!=256:raise ValueError('Q256 output identity/count mismatch')
   if len(out.get('answers',[]))!=256:raise ValueError('Q256 answer count mismatch')
   theory_times[inp['theory_id']]=trow['elapsed_ns']
   if route=='marker':closure,closure_ops=marker_closure(inp['edges'])
   else:closure,closure_ops=None,0
   if route=='marker':
    marker_edge_initialization_visits+=len(inp['edges'])
    marker_closure_or_ops+=closure_ops
   for ans in out['answers']:
    qid=ans['query_id'];key=(inp['theory_id'],qid)
    if key not in labels or qid in pred:raise ValueError('Q256 answer ID duplicate/unknown')
    if route=='marker':
     facts=ids_by_theory[i][qid]['facts'];expected,n_checks=marker_answer(closure,facts,ids_by_theory[i][qid]['target']);marker_fact_membership_checks+=n_checks
    else:expected=int(numpy_logit(*query_inputs[key],state)>=0.)
    if ans['prediction']!=expected:raise ValueError(f'independent prediction replay mismatch {route}/{seed}/{key}')
    pred[key]=int(ans['prediction'])
  if len(pred)!=256000:raise ValueError('Q256 prediction total mismatch')
  reference[(route,seed)]=pred;reference_files[f'{route}_seed{seed if seed is not None else "none"}']={'route':route,'seed':seed,'prediction_sha256':r['output_sha256'],'timings_sha256':r['timings_sha256']}
 # Check all repeated and lower-Q outputs against the independently replayed Q256 outputs.
 route_consistency=0
 for r in timing['runs']:
  route,seed,q,rep=r['route'],r.get('seed'),r['q'],r['repeat'];p=Path(r['output_path']);tpath=Path(r['timings_path'])
  if not p.is_file() or sha(p)!=r['output_sha256'] or not tpath.is_file() or sha(tpath)!=r['timings_sha256']:raise ValueError('timing-run artifact hash mismatch')
  subset=set(subsets[0]['query_ids_by_q'][str(q)])
  outs=list(rowread(p));ts=list(rowread(tpath))
  if len(outs)!=1000 or len(ts)!=1000:raise ValueError('run theory count mismatch')
  expected_ref=reference[(route,seed)]
  for i,(out,trow) in enumerate(zip(outs,ts)):
   tid=inputs[i]['theory_id'];expected_ids=[x for x in inputs[i]['queries'] if x['query_id'] in set(subsets[i]['query_ids_by_q'][str(q)])]
   if out.get('theory_id')!=tid or trow.get('theory_id')!=tid or len(out['answers'])!=len(expected_ids) or trow.get('query_count')!=len(expected_ids) or len(trow.get('batch1_query_ns',[]))!=len(expected_ids):raise ValueError('run identity/query count mismatch')
   for ans,qin in zip(out['answers'],expected_ids):
    key=(tid,qin['query_id'])
    if ans['query_id']!=qin['query_id'] or int(ans['prediction'])!=expected_ref[key]:raise ValueError(f'repeat/subset prediction mismatch {route}/{seed}/{q}/{rep}')
    route_consistency+=1
 # Quality uses Q=256 representative prediction, paired by theory.
 marker_correct=np.zeros(1000);seed_correct={s:np.zeros(1000) for s in SEEDS};strata={s:defaultdict(lambda:[0,0]) for s in ['marker',*SEEDS]};mis=[]
 for i,inp in enumerate(inputs):
  for q in inp['queries']:
   key=(inp['theory_id'],q['query_id']);y=labels[key];m=reference[('marker',None)][key];marker_correct[i]+=m==y
   strata['marker'][gold_by_theory[i][q['query_id']]['stratum']][0]+=int(m==y);strata['marker'][gold_by_theory[i][q['query_id']]['stratum']][1]+=1
   for s in SEEDS:
    pred=reference[('gnn',s)][key];seed_correct[s][i]+=pred==y;cell=strata[s][gold_by_theory[i][q['query_id']]['stratum']];cell[0]+=int(pred==y);cell[1]+=1
 marker_acc=float(marker_correct.sum()/256000);seed_acc={str(s):float(seed_correct[s].sum()/256000) for s in SEEDS}
 diffs={s:(marker_correct-seed_correct[s])/256. for s in SEEDS};macro_diff=np.mean(np.stack(list(diffs.values())),axis=0)
 draws=bootstrap_indices();quality_ci={str(s):quant(diffs[s][draws].mean(axis=1)) for s in SEEDS};quality_ci['seed_macro_mean']=quant(macro_diff[draws].mean(axis=1))
 # Timing aggregate by Q: average seven paired repeats per theory, GNN macro-average across seeds.
 speed={};latency={};rss={}
 for q in (1,16,64,256):
  marker_runs=[run_by[('marker',None,q,r)] for r in range(7)]
  marker_t=np.stack([amortized_full_path(r) for r in marker_runs]).mean(axis=0)
  gnn_t=[]
  for s in SEEDS:
   s_runs=[run_by[('gnn',s,q,r)] for r in range(7)]
   gnn_t.append(np.stack([amortized_full_path(r) for r in s_runs]).mean(axis=0))
  gnn_t=np.mean(np.stack(gnn_t),axis=0)
  ratios=np.empty(BOOT)
  for b,ix in enumerate(draws):ratios[b]=gnn_t[ix].sum()/marker_t[ix].sum()
  marker_query_chunks=[np.asarray(t['batch1_query_ns'],dtype=np.float64) for r in marker_runs for t in rowread(Path(r['timings_path']))]
  gnn_query_chunks=[np.asarray(t['batch1_query_ns'],dtype=np.float64) for s in SEEDS for rep in range(7) for t in rowread(Path(run_by[('gnn',s,q,rep)]['timings_path']))]
  marker_query=np.concatenate(marker_query_chunks);gnn_query=np.concatenate(gnn_query_chunks)
  observed_worker_ratios=[]
  for rep in range(7):
   m=run_by[('marker',None,q,rep)]['request_total_ns'];g=np.mean([run_by[('gnn',s,q,rep)]['request_total_ns'] for s in SEEDS]);observed_worker_ratios.append(g/m)
  worker_ratio_draws=np.random.default_rng(BOOT_SEED+q).choice(observed_worker_ratios,size=(BOOT,7),replace=True).mean(axis=1)
  speed[str(q)]={'point_ratio_gnn_over_marker':float(gnn_t.sum()/marker_t.sum()),'cluster_bootstrap_95_ci':quant(ratios),'observed_whole_worker_ratio_by_repeat':observed_worker_ratios,'observed_whole_worker_ratio_mean':float(np.mean(observed_worker_ratios)),'observed_whole_worker_ratio_repeat_bootstrap_95_ci':quant(worker_ratio_draws),'marker_median_amortized_full_path_theory_ms':float(np.median(marker_t)/1e6),'marker_p95_amortized_full_path_theory_ms':float(np.quantile(marker_t/1e6,.95)),'gnn_seed_macro_median_amortized_full_path_theory_ms':float(np.median(gnn_t)/1e6),'gnn_seed_macro_p95_amortized_full_path_theory_ms':float(np.quantile(gnn_t/1e6,.95)),'marker_batch1_query_median_ms':float(np.median(marker_query)/1e6),'marker_batch1_query_p95_ms':float(np.quantile(marker_query,.95)/1e6),'gnn_batch1_query_median_ms':float(np.median(gnn_query)/1e6),'gnn_batch1_query_p95_ms':float(np.quantile(gnn_query,.95)/1e6),'marker_throughput_qps':float(q*1000*7/sum(x['request_total_ns'] for x in marker_runs)),'gnn_seed_macro_throughput_qps':float(q*1000*7*3/sum(run_by[('gnn',s,q,r)]['request_total_ns'] for s in SEEDS for r in range(7)))}
  marker_q256=[run_by[('marker',None,256,r)] for r in range(7)];rss['marker']=max((x['peak_rss_vmhwm_kib'] for x in marker_q256 if x.get('rss_status')=='MEASURED'),default=None)
  for s in SEEDS:
   rr=[run_by[('gnn',s,256,r)] for r in range(7)];rss[str(s)]=max((x['peak_rss_vmhwm_kib'] for x in rr if x.get('rss_status')=='MEASURED'),default=None)
 for s in ['marker',*SEEDS]:strata[s]={k:{'correct':v[0],'total':v[1],'accuracy':v[0]/v[1]} for k,v in strata[s].items()}
 quality_pass=all(quality_ci[str(s)][0]>-.01 for s in SEEDS)
 speed_ci=speed['256']['cluster_bootstrap_95_ci'];speed_pass=speed_ci[0]>=2.0;speed_fail=speed_ci[1]<2.0
 memory_measured=rss['marker'] is not None and all(rss[str(s)] is not None for s in SEEDS)
 memory_pass=memory_measured and all(rss['marker']<=rss[str(s)] for s in SEEDS)
 rss_crosscheck=all(r['rss_status']=='MEASURED' for r in timing['runs'] if r['q']==256)
 if marker_acc==1.0 and quality_pass and speed_pass and memory_pass and rss_crosscheck:decision='H3_PASS_NARROW_SYNTHETIC_TASK'
 elif marker_acc<1.0 or speed_fail or any(quality_ci[str(s)][1]<-.01 for s in SEEDS) or (memory_measured and not memory_pass):decision='H3_FAIL'
 else:decision='H3_UNCERTAIN'
 strata={str(k):v for k,v in strata.items()}
 report={'status':'PASS_R86_INDEPENDENT_REPLAY_AND_BOOTSTRAP','H3_decision':decision,'marker_accuracy':marker_acc,'GNN_accuracy_by_seed':seed_acc,'stratum_accuracy':strata,'marker_exact':marker_acc==1.0,'paired_marker_minus_gnn_95_ci':quality_ci,'quality_gate_pass':quality_pass,'speed_gnn_over_marker':speed,'speed_gate_pass_Q256':speed_pass,'peak_rss_vmhwm_kib_Q256':rss,'memory_measurements_crosschecked':rss_crosscheck,'memory_gate_pass':memory_pass,'marker_learned_parameters':0,'GNN_parameter_count':87169,'GNN_parameter_bytes':348676,'checkpoint_bytes':{str(s):checkpoints[s].stat().st_size for s in SEEDS},'operation_counts':{'marker_edge_initialization_visits':marker_edge_initialization_visits,'marker_bitset_closure_or_operations_including_edge_init':marker_closure_or_ops,'marker_fact_membership_checks':marker_fact_membership_checks,'GNN_dense_multiply_adds_per_query':1616448,'GNN_total_multiply_adds_per_seed_at_Q256':1616448*256000},'bootstrap':{'replicates':BOOT,'seed':BOOT_SEED,'unit':'theories resampled with replacement within each of five fixed 200-theory generator clusters'},'prediction_replay_rows':{'marker':256000,'gnn_per_seed':256000},'repeat_subset_consistency_rows':route_consistency,'reference_artifacts':reference_files,'inputs_sha256':sha(a.archive/'confirm_inputs.jsonl'),'gold_sha256':sha(a.archive/'confirm_gold.jsonl'),'benchmark_report_sha256':sha(a.benchmark/'benchmark_report.json'),'code_lock_sha256':sha(a.code_lock),'limitations':'One synthetic graph family and virtualized CPU. H1/H2 and historical cause NOT_TESTED. R85 dev stays closed.'}
 a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('stratum_accuracy','reference_artifacts','speed_gnn_over_marker')},indent=2))
if __name__=='__main__':main()
