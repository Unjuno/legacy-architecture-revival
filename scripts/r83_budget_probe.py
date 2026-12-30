import json, time, tempfile, resource, platform, os
from pathlib import Path
import torch
from experiments.r83_logic_inference.generator import generate_theory
from experiments.r83_logic_inference.feature_extractor import BGEOrderedSpanEncoder
from experiments.r83_logic_inference.baseline_a import classify_pair
from experiments.r83_logic_inference.evaluate import _rules_from_predictions, _answer_queries, _graph_bytes
from experiments.r83_logic_inference.semantics import Rule, Theory
from scripts.verify_r83_generated import verify_split

ROOT=Path(__file__).resolve().parents[1]
CUES=json.loads((ROOT/'experiments/r83_logic_inference/cue_families.json').read_text())
MODEL=Path('/tmp/r83_bge_small_en_v1_5')
torch.set_num_threads(2)
rec={"platform":platform.platform(),"cpu_count":os.cpu_count(),"affinity":sorted(os.sched_getaffinity(0)),"torch_threads":torch.get_num_threads(),"seed_theory_id":202000}
# one development-shape generation
st=time.process_time(); wt=time.perf_counter(); inp,gold=generate_theory('development',202000,202000,CUES); rec['one_theory_generation']={"cpu_s":time.process_time()-st,"wall_s":time.perf_counter()-wt,"premises":len(inp['premises']),"queries":len(inp['queries'])}
# independent verifier in temp one-record dev pair (requires split fixed count, so call exact per-record checks by loading code cost is reported separately)
with tempfile.TemporaryDirectory() as td:
 p=Path(td); (p/'i.jsonl').write_text(json.dumps(inp)+'\n'); (p/'g.jsonl').write_text(json.dumps(gold)+'\n')
 # Time generation of graph and independent closure/auditor core per-record by invoking verifier’s independent oracle routines
 from scripts.verify_r83_generated import oracle_all_pairs, independently_parse
 edges=[tuple(e) for e in gold['gold_edges']]
 st=time.process_time(); wt=time.perf_counter()
 dist,inf=oracle_all_pairs(inp['aliases'],edges)
 for row in inp['premises']:
  pass
 for q in inp['queries']:
  assert (dist[q['start']][q['target']]<inf)==gold['query_labels'][q['query_id']]
 rec['one_record_independent_oracle_check']={"cpu_s":time.process_time()-st,"wall_s":time.perf_counter()-wt,"checks":len(inp['queries'])}
 # fit-style independent parser/edge scorer A and full B serving path
 texts=[x['text'] for x in inp['premises']]; pairs=[tuple(x['candidate_pair']) for x in inp['premises']]
 st=time.process_time(); wt=time.perf_counter(); a_labels=[classify_pair(t,*pair) for t,pair in zip(texts,pairs)]; a_rules=_rules_from_predictions(inp['premises'],a_labels); a_answers=_answer_queries(a_rules,inp['queries'])
 rec['A_complete_theory_route']={"cpu_s":time.process_time()-st,"wall_s":time.perf_counter()-wt,"graph_bytes":_graph_bytes(a_rules)}
 st=time.process_time(); wt=time.perf_counter(); enc=BGEOrderedSpanEncoder(MODEL,threads=2); rec['model_load_s']={"cpu_s":time.process_time()-st,"wall_s":time.perf_counter()-wt}
 # fake deterministic head with simple prediction interface to measure encoder + downstream bookkeeping absent model fit
 class Head:
  def predict(self,x): return __import__('numpy').array(['A_TO_B']*len(x))
 st=time.process_time(); wt=time.perf_counter(); features=enc.encode(texts,pairs,batch_size=32); b_labels=Head().predict(features).tolist(); b_rules=_rules_from_predictions(inp['premises'],b_labels); b_answers=_answer_queries(b_rules,inp['queries'])
 rec['B_theory_route_features_and_downstream_fake_head']={"cpu_s":time.process_time()-st,"wall_s":time.perf_counter()-wt,"feature_rows":int(features.shape[0]),"feature_dim":int(features.shape[1]),"graph_bytes":_graph_bytes(b_rules)}
 rec['peak_rss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 print(json.dumps(rec,indent=2))
