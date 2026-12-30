#!/usr/bin/env python3
"""Single generated-graph mechanics/cost check; creates no R86 confirmation records."""
from __future__ import annotations
import json,random,sys,time,hashlib,statistics,os,tempfile
from collections import Counter
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'experiments'))
from r85_gnn_adequacy.generate_fit_dev import make_graph
from r85_gnn_adequacy.model import QueryReachabilityGNN
from r85_gnn_adequacy.verify_dev import numpy_logit
from r84_marker_reachability.marker_runtime import answer_query,closure_masks
from generate_confirm import query_groups,timing_ids,bfs
from audit_confirm import marker,expected_query_ids
from common import sha

def main():
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 fixture_seed=98_600_017;edges,perm=make_graph(random.Random(fixture_seed));groups=query_groups('r86_mechanics_only',edges,perm);allq=[q for k in sorted(groups) for q in groups[k]]
 expected_ids=expected_query_ids('r86_mechanics_only',edges,perm);candidate_selection_mismatches=sum(set(expected_ids[k])!={q['query_id'] for q in groups[k]} for k in groups)
 counts={k:len(v) for k,v in groups.items()};assert counts=={'positive_depth_5':32,'positive_depth_6':32,'positive_depth_7':32,'positive_depth_8':32,'negative':128}
 mismatches=0
 for q in allq:
  dist=bfs(edges,q['facts'])[q['target']];y=int(dist is not None)
  mismatches+=int(y!=q['label'] or dist!=q['shortest_depth'] or marker(edges,q['facts'],q['target'])!=y)
 tidsets=timing_ids('fixture',groups,0);subset={q['query_id']:q for qs in groups.values() for q in qs};q_counts={}
 for q,ids in tidsets['query_ids_by_q'].items():q_counts[q]=dict(Counter(subset[i]['stratum'] for i in ids))
 assert q_counts['16']=={'positive_depth_5':2,'positive_depth_6':2,'positive_depth_7':2,'positive_depth_8':2,'negative':8}
 assert q_counts['64']=={'positive_depth_5':8,'positive_depth_6':8,'positive_depth_7':8,'positive_depth_8':8,'negative':32}
 assert len(tidsets['query_ids_by_q']['256'])==256 and len(set(tidsets['query_ids_by_q']['256']))==256 and len(tidsets['query_ids_by_q']['1'])==1 and mismatches==0
 model_path=ROOT/'results/r85_graph_equivariant_adequacy_20261207_r1/models/seed_8517.pt';payload=torch.load(model_path,map_location='cpu',weights_only=True)
 model=QueryReachabilityGNN();model.load_state_dict(payload['state_dict'],strict=True);model.eval()
 inc=torch.zeros((1,16,16),dtype=torch.float32);out=torch.zeros_like(inc)
 src=torch.tensor([e[0] for e in edges],dtype=torch.long);dst=torch.tensor([e[1] for e in edges],dtype=torch.long);inc[0,dst,src]=1.;out[0,src,dst]=1.
 state={name:t.detach().cpu().numpy().astype('float32',copy=True) for name,t in payload['state_dict'].items()}
 t0=time.perf_counter();closure=closure_masks(16,edges);marker_preds=[answer_query(closure,q['facts'],q['target']) for q in allq];marker_s=time.perf_counter()-t0
 gnn_preds=[];gnn_ns=[]
 for q in allq:
  facts=torch.zeros((1,16),dtype=torch.float32);facts[0,q['facts']]=1.;target=torch.zeros((1,16),dtype=torch.float32);target[0,q['target']]=1.
  t0=time.perf_counter_ns()
  with torch.inference_mode():logit=model(inc,out,facts,target).item()
  elapsed=time.perf_counter_ns()-t0;gnn_ns.append(elapsed);gnn_preds.append(int(logit>=0.))
  replay=numpy_logit(edges,q['facts'],q['target'],state)
  if int(replay>=0.)!=gnn_preds[-1]:raise RuntimeError('fixture PyTorch/NumPy prediction mismatch')
 # Measure representative full-row JSON and filesystem throughput in a disposable fixture file.
 fixture_row={'theory_id':'fixture','n_nodes':16,'edges':edges,'queries':[{'query_id':q['query_id'],'query_sha256':q['query_sha256'],'facts':q['facts'],'target':q['target']} for q in allq]}
 encoded=json.dumps(fixture_row,sort_keys=True,separators=(',',':'))
 parse_times=[]
 for _ in range(100):
  t0=time.perf_counter_ns();json.loads(encoded);parse_times.append(time.perf_counter_ns()-t0)
 parse_one=statistics.median(parse_times)
 output_rows={};timing_rows={};prediction_serialize_ns={};timing_serialize_ns={}
 for q in (1,16,64,256):
  selected_ids=tidsets['query_ids_by_q'][str(q)]
  answer_rows=[{'query_id':qid,'prediction':1} for qid in selected_ids]
  output_rows[q]=json.dumps({'theory_id':'fixture','answers':answer_rows},sort_keys=True,separators=(',',':'))
  timing_rows[q]=json.dumps({'theory_id':'fixture','elapsed_ns':100000,'query_count':q,'batch1_query_ns':[200000]*q},sort_keys=True,separators=(',',':'))
  ps=[];ts=[]
  for _ in range(100):
   t0=time.perf_counter_ns();json.dumps({'theory_id':'fixture','answers':answer_rows},sort_keys=True,separators=(',',':'));ps.append(time.perf_counter_ns()-t0)
   t0=time.perf_counter_ns();json.dumps({'theory_id':'fixture','elapsed_ns':100000,'query_count':q,'batch1_query_ns':[200000]*q},sort_keys=True,separators=(',',':'));ts.append(time.perf_counter_ns()-t0)
  prediction_serialize_ns[q]=statistics.median(ps);timing_serialize_ns[q]=statistics.median(ts)
 theory_rows_per_q=28_000
 projected_input_parse_hours=parse_one*112_000/1e9/3600
 projected_prediction_serialization_hours=sum(prediction_serialize_ns[q]*theory_rows_per_q for q in prediction_serialize_ns)/1e9/3600
 projected_timing_serialization_hours=sum(timing_serialize_ns[q]*theory_rows_per_q for q in timing_serialize_ns)/1e9/3600
 input_bytes=(len(encoded.encode())+1)*112_000
 prediction_bytes=sum((len(output_rows[q].encode())+1)*theory_rows_per_q for q in output_rows)
 timing_bytes=sum((len(timing_rows[q].encode())+1)*theory_rows_per_q for q in timing_rows)
 io_sample_bytes=32*1024*1024;pattern=(output_rows[256]+'\n').encode();write_start=time.perf_counter_ns()
 with tempfile.TemporaryDirectory(prefix='r86_mechanics_only_') as tmp:
  io_path=os.path.join(tmp,'fixture.jsonl')
  with open(io_path,'wb',buffering=0) as f:
   written=0
   while written<io_sample_bytes:
    block=pattern[:min(len(pattern),io_sample_bytes-written)];f.write(block);written+=len(block)
   os.fsync(f.fileno())
  write_rate=written/((time.perf_counter_ns()-write_start)/1e9)
  read_start=time.perf_counter_ns();read_bytes=0
  with open(io_path,'rb') as f:
   while True:
    block=f.read(1<<20)
    if not block:break
    read_bytes+=len(block)
  read_rate=read_bytes/((time.perf_counter_ns()-read_start)/1e9)
 projected_io_hours=(input_bytes/read_rate+(prediction_bytes+timing_bytes)/write_rate)/3600
 gnn_projected_hours=(sum(gnn_ns)/len(gnn_ns)*((1+16+64+256)*1000*7*3))/1e9/3600.0
 conservative_total_hours=2*(gnn_projected_hours+projected_input_parse_hours+projected_prediction_serialization_hours+projected_timing_serialization_hours+projected_io_hours)
 result={'status':'MECHANICS_ONLY_NO_CONFIRM_DATA','fixture_seed':fixture_seed,'nodes':16,'edges':len(edges),'query_count':len(allq),'strata':counts,'Q_subsets':q_counts,'BFS_marker_mismatches':mismatches,'independent_candidate_selection_mismatches':candidate_selection_mismatches,'fixture_marker_full_path_seconds':marker_s,'fixture_GNN_batch1_query_median_ms':sorted(gnn_ns)[len(gnn_ns)//2]/1e6,'fixture_GNN_batch1_query_p95_ms':sorted(gnn_ns)[int(.95*(len(gnn_ns)-1))]/1e6,'fixture_numpy_prediction_mismatches':0,'marker_fixture_prediction_mismatches':sum(a!=b for a,b in zip(marker_preds,[q['label'] for q in allq])),'GNN_parameter_count':sum(p.numel() for p in model.parameters()),'checkpoint_sha256':sha(model_path),'route_prediction_count_for_7_repeats_all_Q':(1+16+64+256)*1000*7*4,'GNN_prediction_count_for_7_repeats_all_Q':(1+16+64+256)*1000*7*3,'GNN_projected_inference_hours_only':gnn_projected_hours,'representative_input_row_bytes':len(encoded.encode()),'representative_prediction_row_bytes_Q256':len(output_rows[256].encode()),'representative_timing_row_bytes_Q256':len(timing_rows[256].encode()),'fixture_input_json_parse_median_ms':parse_one/1e6,'fixture_Q256_prediction_serialize_median_ms':prediction_serialize_ns[256]/1e6,'fixture_Q256_timing_serialize_median_ms':timing_serialize_ns[256]/1e6,'fixture_filesystem_write_MB_s':write_rate/1e6,'fixture_filesystem_read_MB_s':read_rate/1e6,'projected_input_parse_hours':projected_input_parse_hours,'projected_prediction_serialization_hours':projected_prediction_serialization_hours,'projected_timing_serialization_hours':projected_timing_serialization_hours,'projected_input_read_bytes':input_bytes,'projected_prediction_output_bytes':prediction_bytes,'projected_timing_output_bytes':timing_bytes,'projected_IO_hours':projected_io_hours,'conservative_2x_total_projected_wall_hours':conservative_total_hours,'notes':'Single graph and 256 queries; filesystem rates use a disposable 32-MiB fixture file; doubled estimate remains extrapolation, not an H3 result.'}
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main()
