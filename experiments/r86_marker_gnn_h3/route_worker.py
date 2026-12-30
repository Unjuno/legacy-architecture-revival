#!/usr/bin/env python3
"""One isolated R86 input-only request path. Gold is never opened."""
from __future__ import annotations
import argparse,hashlib,json,os,resource,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'experiments'))
for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[name]='1'
from common import ROOT,sha,verify_lock,verify_checkpoint_set
from r84_marker_reachability.marker_runtime import answer_query,closure_masks

def main():
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--data-audit',type=Path,required=True);p.add_argument('--code-lock',type=Path,required=True);p.add_argument('--route',choices=['marker','gnn'],required=True);p.add_argument('--seed',type=int,choices=[8517,8529,8543]);p.add_argument('--q',type=int,choices=[1,16,64,256],required=True);p.add_argument('--repeat',type=int,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--timings',type=Path,required=True);a=p.parse_args()
 lock=verify_lock(a.code_lock); paths=verify_checkpoint_set(lock); audit=json.loads(a.data_audit.read_text())
 if audit.get('status')!='PASS_R86_CONFIRM_DATA_AUDIT' or audit.get('code_lock_sha256')!=sha(a.code_lock): raise ValueError('passing matching R86 data audit required')
 if audit.get('data_hashes',{}).get('confirm_inputs.jsonl')!=sha(a.archive/'confirm_inputs.jsonl'): raise ValueError('audit input hash mismatch')
 if audit.get('data_hashes',{}).get('timing_subsets.jsonl')!=sha(a.archive/'timing_subsets.jsonl'): raise ValueError('audit timing-subset hash mismatch')
 if a.route=='gnn' and a.seed is None: raise ValueError('GNN route requires seed')
 if a.route=='marker' and a.seed is not None: raise ValueError('marker route has no seed')
 if a.out.exists() or a.timings.exists(): raise SystemExit('refusing existing worker output')
 load_ns=0;model=None;parameter_count=0;model_state_bytes=0
 if a.route=='gnn':
  from threadpoolctl import threadpool_limits
  from r85_gnn_adequacy.model import QueryReachabilityGNN
  import torch
  threadpool_limits(limits=1); torch.set_num_threads(1); torch.set_num_interop_threads(1)
  ck=paths[a.seed];t=time.perf_counter_ns();payload=torch.load(ck,map_location='cpu',weights_only=True)
  if payload.get('seed')!=a.seed or payload.get('width')!=64 or payload.get('rounds')!=8: raise ValueError('frozen checkpoint metadata mismatch')
  model=QueryReachabilityGNN();model.load_state_dict(payload['state_dict'],strict=True);model.eval();load_ns=time.perf_counter_ns()-t
  parameter_count=sum(x.numel() for x in model.parameters());model_state_bytes=sum(x.numel()*x.element_size() for x in model.parameters())
 request_start=time.perf_counter_ns();side_start=time.perf_counter_ns()
 side=[json.loads(s) for s in (a.archive/'timing_subsets.jsonl').read_text().splitlines()]
 ids={x['theory_id']:set(x['query_ids_by_q'][str(a.q)]) for x in side}
 sidecar_ns=time.perf_counter_ns()-side_start
 rows=[];outputs=[]; per_theory=[]; selected=0;marker_state=[]
 t_read=time.perf_counter_ns();raw=(a.archive/'confirm_inputs.jsonl').read_text(encoding='utf-8').splitlines();input_read_ns=time.perf_counter_ns()-t_read
 parse_ns=validation_ns=query_selection_ns=adjacency_or_closure_ns=query_input_build_ns=inference_or_marker_ns=serialization_ns=0
 for line in raw:
  ttheory=time.perf_counter_ns();t0=time.perf_counter_ns();theory=json.loads(line);parse_ns+=time.perf_counter_ns()-t0
  t0=time.perf_counter_ns()
  if set(theory)!={'theory_id','seed_cluster_index','cluster_seed','graph_index','trial','rng_seed','n_nodes','edges','queries'} or theory['n_nodes']!=16: raise ValueError('input record schema/node count invalid')
  if any(len(e)!=2 or e[0] not in range(16) or e[1] not in range(16) or e[0]==e[1] for e in theory['edges']): raise ValueError('input edge invalid')
  if len(theory['queries'])!=256: raise ValueError('input query count invalid')
  validation_ns+=time.perf_counter_ns()-t0
  t0=time.perf_counter_ns()
  allowed=ids[theory['theory_id']]
  qs=[q for q in theory['queries'] if q['query_id'] in allowed]
  if len(qs)!=len(allowed): raise ValueError('query subset mismatch')
  if any(set(q)!={'query_id','query_sha256','facts','target'} or not q['facts'] or q['facts']!=sorted(set(q['facts'])) or q['target'] not in range(16) or any(n not in range(16) for n in q['facts']) for q in qs): raise ValueError('input query schema invalid')
  query_selection_ns+=time.perf_counter_ns()-t0
  t0=time.perf_counter_ns()
  if a.route=='marker': closure=closure_masks(16,theory['edges']);marker_state.append(sum((x.bit_length()+7)//8 for x in closure))
  else:
   inc=torch.zeros((1,16,16),dtype=torch.float32);out=torch.zeros_like(inc)
   if theory['edges']:
    src=torch.tensor([e[0] for e in theory['edges']],dtype=torch.long);dst=torch.tensor([e[1] for e in theory['edges']],dtype=torch.long)
    inc[0,dst,src]=1.;out[0,src,dst]=1.
  adjacency_or_closure_ns+=time.perf_counter_ns()-t0
  answers=[]
  per_query_ns=[]
  for q in qs:
   query_start=time.perf_counter_ns()
   if a.route=='marker':
    t0=time.perf_counter_ns();value=answer_query(closure,q['facts'],q['target']);inference_or_marker_ns+=time.perf_counter_ns()-t0
   else:
    t0=time.perf_counter_ns()
    fact=torch.zeros((1,16),dtype=torch.float32);fact[0,q['facts']]=1.
    target=torch.zeros((1,16),dtype=torch.float32);target[0,q['target']]=1.
    query_input_build_ns+=time.perf_counter_ns()-t0
    t0=time.perf_counter_ns()
    with torch.inference_mode(): logit=model(inc,out,fact,target).item()
    inference_or_marker_ns+=time.perf_counter_ns()-t0
    value=int(logit>=0.)
   answers.append({'query_id':q['query_id'],'prediction':int(value)})
   per_query_ns.append(time.perf_counter_ns()-query_start)
  t0=time.perf_counter_ns();outputs.append(json.dumps({'theory_id':theory['theory_id'],'answers':answers},sort_keys=True,separators=(',',':')));serialization_ns+=time.perf_counter_ns()-t0
  per_theory.append({'theory_id':theory['theory_id'],'elapsed_ns':time.perf_counter_ns()-ttheory,'query_count':len(answers),'batch1_query_ns':per_query_ns})
  selected+=len(answers)
 t0=time.perf_counter_ns();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text('\n'.join(outputs)+'\n');a.timings.parent.mkdir(parents=True,exist_ok=True);a.timings.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in per_theory));write_ns=time.perf_counter_ns()-t0
 request_ns=time.perf_counter_ns()-request_start;rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 report={'route':a.route,'seed':a.seed,'q':a.q,'repeat':a.repeat,'selected_queries':selected,'theories':len(per_theory),'request_total_ns':request_ns,'throughput_queries_per_s':selected/(request_ns/1e9),'components_ns':{'sidecar_read_and_parse':sidecar_ns,'input_file_read':input_read_ns,'json_parse':parse_ns,'input_validation':validation_ns,'query_selection':query_selection_ns,'adjacency_or_closure_construction':adjacency_or_closure_ns,'per_query_feature_tensor_build':query_input_build_ns,'marker_answer_or_gnn_forward':inference_or_marker_ns,'output_serialization':serialization_ns,'output_file_write':write_ns},'model_load_ns_outside_request':load_ns,'learned_parameters':parameter_count,'model_parameter_bytes':model_state_bytes,'checkpoint_bytes':paths[a.seed].stat().st_size if a.route=='gnn' else 0,'marker_state_bytes_mean':sum(marker_state)/len(marker_state) if marker_state else 0,'peak_rss_ru_maxrss_kib':rss,'output_sha256':sha(a.out),'timings_sha256':sha(a.timings),'output_path':str(a.out),'timings_path':str(a.timings),'input_sha256':sha(a.archive/'confirm_inputs.jsonl'),'data_audit_sha256':sha(a.data_audit),'pid':os.getpid(),'request_boundary':'after process import/model load; before confirmation input file read; includes sidecar parsing, input parse/validation, query filtering, adjacency/tensor construction, inference/closure, decoding, serialization and file write'}
 print(json.dumps(report,sort_keys=True),flush=True);sys.stdin.readline()
if __name__=='__main__':main()
