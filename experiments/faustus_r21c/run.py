#!/usr/bin/env python3
"""R21c path-provenance symmetry comparison; see frozen research protocol."""
from __future__ import annotations
import argparse, hashlib, json, platform, random, statistics, sys, time
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.faustus_minimal.marker_states import ACCEPT, TRANSITIONS, propagate_with_stats
from experiments.faustus_r21.run import make_graph, serial_graph, deserialize, query_search, accepted_set, load_file
from experiments.faustus_r21b.factored import descriptors, signature

SEEDS=(2101,2203,2309,2411,2503,2609,2711,2801,2903,3001)
NODES=(200,800); DEGREES=(2,8,32); MARKERS=40
BOOT_SEED=20261207; BOOT_DRAWS=20000

def propagate_no_paths(graph, origins):
    """Combined marker DFA preserving target output, with no path allocation."""
    accepted=defaultdict(list)
    stats={"state_expansions":0,"edge_transition_attempts":0}
    queue=deque((marker,concept,0) for marker,concept in origins.items())
    visited=set()
    while queue:
        marker,concept,state=queue.popleft()
        key=(marker,concept,state)
        if key in visited: continue
        visited.add(key);stats["state_expansions"]+=1
        for shape in ACCEPT.get(state,()):accepted[concept].append((marker,shape,()))
        outgoing=graph.get(concept,());stats["edge_transition_attempts"]+=len(outgoing)
        for label,inverse,target in outgoing:
            nxt=TRANSITIONS.get((state,(label,inverse)))
            if nxt is not None:queue.append((marker,target,nxt))
    return accepted,stats

def method(raw,name):
    t0=time.perf_counter_ns();graph,origins,_=deserialize(raw);build=time.perf_counter_ns()-t0
    t1=time.perf_counter_ns()
    if name=="M0":accepted,stats=propagate_no_paths(graph,origins)
    elif name=="Mpath":accepted,stats=propagate_with_stats(graph,origins)
    else:accepted,stats=query_search(graph,origins)
    recognize=time.perf_counter_ns()-t1
    t2=time.perf_counter_ns();records=accepted_set(accepted);fact=descriptors(records)
    ac,ah=signature(records);dc,dh=signature(fact);group=time.perf_counter_ns()-t2
    return {"accepted_count":ac,"accepted_sha256":ah,"descriptor_count":dc,"descriptor_sha256":dh,
            "components_ns":[build,recognize,group],"full_ns":build+recognize+group,"stats":stats}

def timed(path,name):
    t=time.perf_counter_ns();raw=load_file(path);r=method(raw,name)
    r["full_ns"]+=time.perf_counter_ns()-t-sum(r["components_ns"])
    return r

def pct(xs,p):
    s=sorted(xs);return s[min(len(s)-1,round((len(s)-1)*p))]

def summarize(rows, numerator, denominator):
    clusters=defaultdict(list)
    for r in rows:clusters[r["seed"]].append(statistics.median(r[numerator])/statistics.median(r[denominator]))
    seedvals=[statistics.mean(clusters[s]) for s in sorted(clusters)]
    rng=random.Random(BOOT_SEED)
    draws=[statistics.mean(rng.choice(seedvals) for _ in seedvals) for _ in range(BOOT_DRAWS)]
    return {"mean_ratio":statistics.mean(seedvals),"ci95":[pct(draws,.025),pct(draws,.975)],
            "seed_clusters":len(seedvals),"bootstrap_draws":BOOT_DRAWS,"bootstrap_seed":BOOT_SEED}

def run(outdir):
    out=Path(outdir);out.mkdir(parents=True,exist_ok=False);(out/"inputs").mkdir()
    inputs=[]
    for seed in SEEDS:
        for n in NODES:
            for d in DEGREES:
                g,o,p=make_graph(seed,n,d);raw=serial_graph(g,o,{"seed":seed,"nodes":n,"degree":d,"properties":p})
                rel=f"inputs/s{seed}_n{n}_d{d}.json";blob=(json.dumps(raw,sort_keys=True,separators=(",",":"))+"\n").encode()
                (out/rel).write_bytes(blob);inputs.append({"path":rel,"seed":seed,"nodes":n,"degree":d,"bytes":len(blob),"sha256":hashlib.sha256(blob).hexdigest()})
    (out/"inputs_manifest.json").write_text(json.dumps(inputs,indent=2)+"\n")
    rows=[];(out/"metrics.json").write_text("[]\n")
    for inp in inputs:
        path=out/inp["path"];r={**{k:inp[k] for k in ("seed","nodes","degree")},"path":inp["path"],"input_sha256":inp["sha256"]}
        outputs={name:method(load_file(path),name) for name in ("M0","Mpath","Q0")}
        for name,result in outputs.items():
            r[f"accepted_{name}"]=result["accepted_count"];r[f"accepted_hash_{name}"]=result["accepted_sha256"]
            r[f"descriptor_{name}"]=result["descriptor_count"];r[f"descriptor_hash_{name}"]=result["descriptor_sha256"]
            r[f"{name}_stats"]=result["stats"];r[f"{name}_components_ns"]=result["components_ns"]
            r[f"{name}_reps_ns"]=[]
        for a,b in (("M0","Mpath"),("M0","Q0"),("Mpath","Q0")):
            if (outputs[a]["accepted_count"],outputs[a]["accepted_sha256"],outputs[a]["descriptor_count"],outputs[a]["descriptor_sha256"]) != (outputs[b]["accepted_count"],outputs[b]["accepted_sha256"],outputs[b]["descriptor_count"],outputs[b]["descriptor_sha256"]):
                raise AssertionError((inp["path"],a,b,"output mismatch"))
        for rep in range(10):
            order=("M0","Q0") if rep%2==0 else ("Q0","M0")
            for name in order:r[f"{name}_reps_ns"].append(timed(path,name)["full_ns"])
            r["Mpath_reps_ns"].append(timed(path,"Mpath")["full_ns"])
        rows.append(r);(out/"metrics.json").write_text(json.dumps(rows,indent=2)+"\n")
    summary={"instances":len(rows),"M0_Q0_exact_output":True,
             "Q0_over_M0":summarize(rows,"Q0_reps_ns","M0_reps_ns"),
             "Mpath_over_M0_secondary":summarize(rows,"Mpath_reps_ns","M0_reps_ns"),
             "interpretation":"Synthetic mechanism comparison; no H1/H2/H3 or historical-cause conclusion."}
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    manifest={"protocol":"research/R21C_PROVENANCE_SYMMETRY_PLAN.md","protocol_commit":"5c00277",
              "python":sys.version,"platform":platform.platform(),"machine":platform.machine(),
              "seeds":SEEDS,"nodes":NODES,"degrees":DEGREES,"markers":MARKERS,
              "code_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "timing":"10 alternating M0/Q0 full-route pairs plus 10 Mpath diagnostics per input; includes file read, JSON parse, graph build, recognition and factored output"}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    sums=[f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out)}" for p in sorted(out.rglob("*")) if p.is_file() and p.name!="sha256sums.txt"]
    (out/"sha256sums.txt").write_text("\n".join(sums)+"\n")
    print(json.dumps(summary,indent=2))

def mechanics():
    for seed,n,d in ((71,200,2),(72,200,8),(73,200,32)):
        g,o,p=make_graph(seed,n,d);raw=serial_graph(g,o,{"seed":seed,"nodes":n,"degree":d,"properties":p})
        out={name:method(raw,name) for name in ("M0","Mpath","Q0")}
        vals={(r["accepted_count"],r["accepted_sha256"],r["descriptor_count"],r["descriptor_sha256"]) for r in out.values()}
        assert len(vals)==1,(seed,vals)
    print("PASS: path-free marker, path-retaining marker and regex BFS agree on 3 mechanics graphs")

def main():
    ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest="cmd",required=True)
    sub.add_parser("mechanics");r=sub.add_parser("run");r.add_argument("--out",required=True)
    a=ap.parse_args();mechanics() if a.cmd=="mechanics" else run(a.out)
if __name__=="__main__":main()
