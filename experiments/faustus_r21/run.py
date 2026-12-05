#!/usr/bin/env python3
"""R21 registered FAUSTUS marker-vs-independent-pattern-search comparison."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, resource, statistics, subprocess, sys, time
from collections import defaultdict, deque
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.faustus_minimal.marker_states import PATTERNS, TRANSITIONS, ACCEPT, COLLISIONS, propagate_with_stats
BASE_SEEDS=(101,211,307,401,503,601,701,809,907,1009)
NODE_COUNTS=(200,800)
DEGREES=(2,4,8,16,32)
MARKER_COUNT=40
BOOTSTRAP_SEED=20261205
BOOTSTRAP_DRAWS=20000
LINK_TYPES=(("I",False),("D",False),("S",False),("C",False),("F",True),("S",True),("V",False),("C",True))
# Independently represented Table-2 languages (must not use TRANSITIONS).
REGEX={
 "Elaboration":(("I",False),("D*",False),("S",False),("C",False),("D*",False)),
 "Ref":(("I",False),("D*",False)),
 "Filler":(("F",True),("S",True),("I",False),("D*",False)),
 "View":(("I",False),("D*",False),("V",False),("D*",False),("C",True)),
 "Constraint":(("I",False),("D*",False),("S",False)),
}

def expand(rng,pat):
 out=[]
 for label,inv in pat:
  if label.endswith('*'): out.extend([(label[:-1],inv)]*rng.randrange(3))
  else: out.append((label,inv))
 return out

def make_graph(base_seed,nodes,degree):
 rng=random.Random(base_seed*1_000_000+nodes*1_000+degree)
 graph={n:[(lab,inv,rng.randrange(nodes)) for _ in range(degree) for lab,inv in (rng.choice(LINK_TYPES),)] for n in range(nodes)}
 origins={}; prop_by_marker={}; next_node=MARKER_COUNT; hub=nodes-1; props=tuple(PATTERNS)
 # Eight markers per path property; at least every Table-3 pairing can collide.
 for i in range(MARKER_COUNT):
  marker=f"m{i:03d}"; prop=props[i%len(props)]; word=expand(rng,PATTERNS[prop]); origins[marker]=i; prop_by_marker[marker]=prop
  cur=i
  for j,(lab,inv) in enumerate(word):
   if j==len(word)-1: nxt=hub
   else: nxt=next_node; next_node+=1
   graph[cur].append((lab,inv,nxt)); cur=nxt
 if next_node>=hub: raise ValueError("reserved witness nodes exceed graph capacity")
 return graph,origins,prop_by_marker

def serial_graph(graph,origins,meta):
 return {"nodes":len(graph),"edges":[[u,l,i,v] for u,es in graph.items() for l,i,v in es],"origins":origins,"meta":meta}

def deserialize(raw):
 g=defaultdict(list); nodes=set()
 for u,l,i,v in raw["edges"]: g[u].append((l,i,v)); nodes.update((u,v))
 for u in range(raw["nodes"]): g.setdefault(u,[])
 for u in g: g[u].sort()
 return dict(g),raw["origins"],len(nodes)

def accepted_set(acc):
 return {(m,c,p) for c,rows in acc.items() for m,p,_path in rows}

def signatures(acc):
 aset=accepted_set(acc); ah=hashlib.sha256()
 for row in sorted(aset): ah.update((json.dumps(row,separators=(",",":"))+"\n").encode())
 ch=hashlib.sha256(); ccount=0
 for concept,entries in sorted(acc.items()):
  byshape=defaultdict(list)
  for marker,shape,_path in entries: byshape[shape].append(marker)
  local=set()
  for pair,classes in COLLISIONS.items():
   pair_shapes=sorted(pair); left=pair_shapes[0]; right=pair_shapes[-1]
   if left==right:
    vals=sorted(byshape[left])
    for i,a in enumerate(vals):
     for b in vals[i+1:]:
      if a!=b:
       for cls in classes: local.add((concept,*sorted((a,b)),cls))
   else:
    for a in byshape[left]:
     for b in byshape[right]:
      if a!=b:
       for cls in classes: local.add((concept,*sorted((a,b)),cls))
  for row in sorted(local): ch.update((json.dumps(row,separators=(",",":"))+"\n").encode()); ccount+=1
 return len(aset),ah.hexdigest(),ccount,ch.hexdigest()

def query_search(graph,origins):
 """Independent BFS controlled by Table-2 regex interpreter."""
 out=defaultdict(list); stats={"state_expansions":0,"edge_transition_attempts":0}
 for marker,origin in origins.items():
  for prop,pattern in REGEX.items():
   # pattern position is an index; D* uses a loop branch and an epsilon branch.
   q=deque([(origin,0)]); seen={(origin,0)}
   while q:
    node,pos=q.popleft(); stats["state_expansions"]+=1
    if pos==len(pattern):
     out[node].append((marker,prop,()))
     continue
    label,inv=pattern[pos]
    if label=="D*":
     key=(node,pos+1)
     if key not in seen: seen.add(key); q.append(key)
     stats["edge_transition_attempts"]+=len(graph.get(node,()))
     for el,ei,target in graph.get(node,()):
      key=(target,pos)
      if (el,ei)==("D",inv) and key not in seen: seen.add(key); q.append(key)
    else:
     stats["edge_transition_attempts"]+=len(graph.get(node,()))
     for el,ei,target in graph.get(node,()):
      key=(target,pos+1)
      if (el,ei)==(label,inv) and key not in seen: seen.add(key); q.append(key)
 return out,stats

def run_method(raw,method):
 t0=time.perf_counter_ns(); graph,origins,_=deserialize(raw); build_ns=time.perf_counter_ns()-t0
 t1=time.perf_counter_ns()
 if method=="M": acc,mstats=propagate_with_stats(graph,origins)
 else: acc,mstats=query_search(graph,origins)
 recognize_ns=time.perf_counter_ns()-t1
 t2=time.perf_counter_ns()
 ac,ah,cc,ch=signatures(acc); collision_ns=time.perf_counter_ns()-t2
 return {"accepted_count":ac,"accepted_sha256":ah,"candidate_count":cc,"candidate_sha256":ch,"build_ns":build_ns,"recognition_ns":recognize_ns,"collision_ns":collision_ns,"full_ns":build_ns+recognize_ns+collision_ns,"stats":mstats}

def run_path(path,method):
 t0=time.perf_counter_ns(); raw=load_file(path); res=run_method(raw,method); res["full_ns"]+=time.perf_counter_ns()-t0-res["build_ns"]-res["recognition_ns"]-res["collision_ns"]
 return res

def load_file(path): return json.loads(Path(path).read_text())
def worker(path,method):
 raw=load_file(path); res=run_method(raw,method)
 print(json.dumps({k:v for k,v in res.items() if k not in ("accepted","candidates")},sort_keys=True))

def percentile(xs,p):
 s=sorted(xs); return s[min(len(s)-1,int(round((len(s)-1)*p)))]

def bootstrap_ratio(rows):
 clusters=defaultdict(list)
 for r in rows: clusters[r["seed"]].append(statistics.median(r["Q_reps_ns"])/statistics.median(r["M_reps_ns"]))
 seeds=sorted(clusters); vals=[statistics.mean(clusters[s]) for s in seeds]; rng=random.Random(BOOTSTRAP_SEED); draws=[]
 for _ in range(BOOTSTRAP_DRAWS): draws.append(statistics.mean(rng.choice(vals) for _ in vals))
 return {"mean_M_over_Q":statistics.mean(vals),"ci95_low":percentile(draws,.025),"ci95_high":percentile(draws,.975),"seed_cluster_count":len(seeds),"draws":BOOTSTRAP_DRAWS,"bootstrap_seed":BOOTSTRAP_SEED}

def run(outdir):
 outdir=Path(outdir); outdir.mkdir(parents=True,exist_ok=False); rawdir=outdir/"inputs"; rawdir.mkdir()
 rows=[]; inputs=[]
 for seed in BASE_SEEDS:
  for n in NODE_COUNTS:
   for d in DEGREES:
    graph,origins,props=make_graph(seed,n,d); meta={"seed":seed,"nodes":n,"base_out_degree":d,"marker_properties":props}
    raw=serial_graph(graph,origins,meta); path=rawdir/f"s{seed}_n{n}_d{d}.json"; blob=(json.dumps(raw,sort_keys=True,separators=(",",":"))+"\n").encode(); path.write_bytes(blob)
    inputs.append({"path":str(path.relative_to(outdir)),"sha256":hashlib.sha256(blob).hexdigest(),"bytes":len(blob),**meta})
 (outdir/"inputs_manifest.json").write_text(json.dumps(inputs,indent=2)+"\n")
 (outdir/"metrics.json").write_text("[]\n")
 for inp in inputs:
  path=outdir/inp["path"]; raw=load_file(path); M=run_method(raw,"M"); Q=run_method(raw,"Q")
  row={**{k:inp[k] for k in ("seed","nodes","base_out_degree")},"input_path":inp["path"],"input_sha256":inp["sha256"],"accepted_M":M["accepted_count"],"accepted_Q":Q["accepted_count"],"accepted_sha256_M":M["accepted_sha256"],"accepted_sha256_Q":Q["accepted_sha256"],"candidate_M":M["candidate_count"],"candidate_Q":Q["candidate_count"],"candidate_sha256_M":M["candidate_sha256"],"candidate_sha256_Q":Q["candidate_sha256"],"accepted_exact":(M["accepted_count"],M["accepted_sha256"])==(Q["accepted_count"],Q["accepted_sha256"]),"candidates_exact":(M["candidate_count"],M["candidate_sha256"])==(Q["candidate_count"],Q["candidate_sha256"]),"M_stats":M["stats"],"Q_stats":Q["stats"],"M_build_ns":M["build_ns"],"Q_build_ns":Q["build_ns"],"M_recognition_ns":M["recognition_ns"],"Q_recognition_ns":Q["recognition_ns"],"M_collision_ns":M["collision_ns"],"Q_collision_ns":Q["collision_ns"],"M_reps_ns":[],"Q_reps_ns":[]}
  if not row["accepted_exact"] or not row["candidates_exact"]: raise AssertionError((inp,"exact mismatch"))
  # Five alternating pairs: the ten measured repetitions follow one fixed order per input.
  for rep in range(10):
   order=("M","Q") if rep%2==0 else ("Q","M")
   for method in order:
    res=run_path(path,method); dt=res["full_ns"]
    row[method+"_reps_ns"].append(dt)
  rows.append(row)
  (outdir/"metrics.json").write_text(json.dumps(rows,indent=2)+"\n")
 ratios=bootstrap_ratio(rows)
 summary={"instances":len(rows),"exact_output_pass":all(x["accepted_exact"] and x["candidates_exact"] for x in rows),"timing_ratio":ratios,"limitations":["synthetic planted graphs","not H1 H2 or H3","host-specific Python implementation","path recognizer only; no KODIAK semantics/agenda"]}
 (outdir/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
 manifest={"protocol":"research/R21_FAUSTUS_SEARCH_COMPARATOR_PLAN.md","protocol_commit":"e1a002e","python":platform.python_version(),"platform":platform.platform(),"machine":platform.machine(),"seeds":BASE_SEEDS,"nodes":NODE_COUNTS,"degrees":DEGREES,"marker_count":MARKER_COUNT,"bootstrap_draws":BOOTSTRAP_DRAWS,"bootstrap_seed":BOOTSTRAP_SEED,"timing":"10 paired alternated repetitions per input; full route wrapper includes JSON parse, graph index build, recognizer and Table-3 grouping","code_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),"input_count":len(inputs)}
 (outdir/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
 sums=[]
 for p in sorted(outdir.rglob("*")):
  if p.is_file() and p.name!="sha256sums.txt": sums.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(outdir)}")
 (outdir/"sha256sums.txt").write_text("\n".join(sums)+"\n")
 print(json.dumps(summary,indent=2))

def main():
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
 r=sub.add_parser("run"); r.add_argument("--out",required=True)
 w=sub.add_parser("worker"); w.add_argument("--input",required=True); w.add_argument("--method",choices=("M","Q"),required=True)
 a=ap.parse_args()
 if a.cmd=="run": run(a.out)
 else: worker(a.input,a.method)
if __name__=="__main__": main()
