#!/usr/bin/env python3
"""R21b search comparison with lossless factored candidate output."""
from __future__ import annotations
import argparse,hashlib,json,platform,random,resource,statistics,subprocess,sys,time
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from experiments.faustus_minimal.marker_states import PATTERNS,propagate_with_stats
from experiments.faustus_r21.run import make_graph,serial_graph,deserialize,query_search,accepted_set,load_file
from experiments.faustus_r21b.factored import descriptors,signature
SEEDS=(1103,1201,1301,1409,1511,1601,1709,1801,1901,2003); NODES=(200,800); DEGREES=(2,8,32); MARKERS=40; BOOT_SEED=20261205; BOOT_DRAWS=20000

def method(raw,name):
 t0=time.perf_counter_ns(); graph,origins,_=deserialize(raw); build=time.perf_counter_ns()-t0
 t1=time.perf_counter_ns()
 if name=="M": accepted,stats=propagate_with_stats(graph,origins)
 else: accepted,stats=query_search(graph,origins)
 recognize=time.perf_counter_ns()-t1
 t2=time.perf_counter_ns(); records=accepted_set(accepted); fact=descriptors(records); ac,ah=signature(records); dc,dh=signature(fact); grouping=time.perf_counter_ns()-t2
 return {"accepted_count":ac,"accepted_sha256":ah,"descriptor_count":dc,"descriptor_sha256":dh,"build_ns":build,"recognition_ns":recognize,"grouping_ns":grouping,"full_ns":build+recognize+grouping,"stats":stats}
def path_run(path,name):
 t=time.perf_counter_ns();raw=load_file(path);res=method(raw,name);res["full_ns"]+=time.perf_counter_ns()-t-sum(res[k] for k in ("build_ns","recognition_ns","grouping_ns"));return res
def pctl(xs,p):
 s=sorted(xs);return s[min(len(s)-1,round((len(s)-1)*p))]
def summary(rows):
 perseed=defaultdict(list)
 for r in rows:perseed[r["seed"]].append(statistics.median(r["Q_reps_ns"])/statistics.median(r["M_reps_ns"]))
 vals=[statistics.mean(perseed[s]) for s in sorted(perseed)];rng=random.Random(BOOT_SEED);draws=[statistics.mean(rng.choice(vals) for _ in vals) for i in range(BOOT_DRAWS)]
 m=[statistics.median(r["M_reps_ns"]) for r in rows];q=[statistics.median(r["Q_reps_ns"]) for r in rows]
 return {"instances":len(rows),"exact_output_pass":all(r["accepted_exact"] and r["descriptor_exact"] for r in rows),"q_over_m_mean":statistics.mean(vals),"q_over_m_ci95":[pctl(draws,.025),pctl(draws,.975)],"M_full_route_ns_p50_p95":[pctl(m,.5),pctl(m,.95)],"Q_full_route_ns_p50_p95":[pctl(q,.5),pctl(q,.95)],"M_throughput_per_second_from_p50":1e9/pctl(m,.5),"Q_throughput_per_second_from_p50":1e9/pctl(q,.5),"seed_clusters":len(vals),"bootstrap_draws":BOOT_DRAWS,"bootstrap_seed":BOOT_SEED}
def worker(manifest_path,name):
 man=json.loads(Path(manifest_path).read_text()); root=Path(manifest_path).parent; count=0
 for inp in man:
  path=root/inp["path"];raw=load_file(path);method(raw,name);count+=1
 print(json.dumps({"method":name,"inputs_processed":count,"maxrss_platform_units":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))
def run(outdir):
 out=Path(outdir);out.mkdir(parents=True,exist_ok=False);indir=out/"inputs";indir.mkdir();inputs=[];rows=[]
 for seed in SEEDS:
  for n in NODES:
   for d in DEGREES:
    g,o,p=make_graph(seed,n,d);raw=serial_graph(g,o,{"seed":seed,"nodes":n,"degree":d,"properties":p});rel=f"inputs/s{seed}_n{n}_d{d}.json";blob=(json.dumps(raw,sort_keys=True,separators=(",",":"))+"\n").encode();(out/rel).write_bytes(blob);inputs.append({"path":rel,"seed":seed,"nodes":n,"degree":d,"bytes":len(blob),"sha256":hashlib.sha256(blob).hexdigest()})
 (out/"inputs_manifest.json").write_text(json.dumps(inputs,indent=2)+"\n");(out/"metrics.json").write_text("[]\n")
 for inp in inputs:
  path=out/inp["path"];raw=load_file(path);M=method(raw,"M");Q=method(raw,"Q")
  r={**{k:inp[k] for k in ("seed","nodes","degree")},"path":inp["path"],"input_sha256":inp["sha256"],"accepted_M":M["accepted_count"],"accepted_Q":Q["accepted_count"],"accepted_hash_M":M["accepted_sha256"],"accepted_hash_Q":Q["accepted_sha256"],"descriptor_M":M["descriptor_count"],"descriptor_Q":Q["descriptor_count"],"descriptor_hash_M":M["descriptor_sha256"],"descriptor_hash_Q":Q["descriptor_sha256"],"accepted_exact":(M["accepted_count"],M["accepted_sha256"])==(Q["accepted_count"],Q["accepted_sha256"]),"descriptor_exact":(M["descriptor_count"],M["descriptor_sha256"])==(Q["descriptor_count"],Q["descriptor_sha256"]),"M_stats":M["stats"],"Q_stats":Q["stats"],"M_components_ns":[M[k] for k in ("build_ns","recognition_ns","grouping_ns")],"Q_components_ns":[Q[k] for k in ("build_ns","recognition_ns","grouping_ns")],"M_reps_ns":[],"Q_reps_ns":[]}
  if not r["accepted_exact"] or not r["descriptor_exact"]: raise AssertionError((r["path"],"correctness mismatch"))
  for rep in range(10):
   for name in (("M","Q") if rep%2==0 else ("Q","M")):r[name+"_reps_ns"].append(path_run(path,name)["full_ns"])
  rows.append(r);(out/"metrics.json").write_text(json.dumps(rows,indent=2)+"\n")
 summ=summary(rows);(out/"summary.json").write_text(json.dumps(summ,indent=2)+"\n")
 rss={}
 for name in ("M","Q"):
  proc=subprocess.run([sys.executable,__file__,"worker","--manifest",str(out/"inputs_manifest.json"),"--method",name],capture_output=True,text=True,check=True);rss[name]=json.loads(proc.stdout)
 (out/"rss.json").write_text(json.dumps(rss,indent=2)+"\n")
 manifest={"protocol":"research/R21B_FACTORED_SEARCH_PLAN.md","protocol_commit":"5289876151e016381ae4059dcf91ba684a570cc1","python":sys.version,"platform":platform.platform(),"machine":platform.machine(),"seeds":SEEDS,"nodes":NODES,"degrees":DEGREES,"markers":MARKERS,"bootstrap_draws":BOOT_DRAWS,"bootstrap_seed":BOOT_SEED,"code_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),"timing":"10 alternated paired full-route repetitions including JSON parse, graph build, recognition and factored candidate representation"}
 (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
 sums=[]
 for p in sorted(out.rglob('*')):
  if p.is_file() and p.name!="sha256sums.txt":sums.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out)}")
 (out/"sha256sums.txt").write_text("\n".join(sums)+"\n");print(json.dumps(summ,indent=2))
def main():
 ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest="cmd",required=True);r=sub.add_parser("run");r.add_argument("--out",required=True);w=sub.add_parser("worker");w.add_argument("--manifest",required=True);w.add_argument("--method",choices=("M","Q"),required=True);a=ap.parse_args();run(a.out) if a.cmd=="run" else worker(a.manifest,a.method)
if __name__=="__main__":main()
