from __future__ import annotations
import argparse, hashlib, json, platform, statistics, sys, time, tracemalloc
from pathlib import Path
from update_match import ReTeStyle, TreatStyle, RecomputeStyle, make_workload, oracle_all

METHODS = [("rete_style", ReTeStyle), ("treat_style", TreatStyle), ("indexed_recompute", RecomputeStyle)]

def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))

def canon_result(result):
    return {str(rid): [list(t) for t in sorted(tokens)] for rid, tokens in sorted(result.items())}

def digest(result):
    return hashlib.sha256(canon(canon_result(result)).encode()).hexdigest()

def encode_workload(w):
    return {"rules":[{"rid":r.rid,"conditions":[{"pred":c.pred,"args":list(c.args)} for c in r.conditions]} for r in w.rules],
            "initial":[{"fid":f.fid,"pred":f.pred,"args":list(f.args)} for f in w.initial],
            "events":[{"op":op,"fact":{"fid":f.fid,"pred":f.pred,"args":list(f.args)}} for op,f in w.events]}

def decode_workload(path):
    d=json.loads(Path(path).read_text())
    from update_match import Fact, Condition, Rule, Workload
    rules=tuple(Rule(r["rid"],tuple(Condition(c["pred"],tuple(c["args"])) for c in r["conditions"])) for r in d["rules"])
    initial=tuple(Fact(f["fid"],f["pred"],tuple(f["args"])) for f in d["initial"])
    events=tuple((e["op"],Fact(e["fact"]["fid"],e["fact"]["pred"],tuple(e["fact"]["args"]))) for e in d["events"])
    return Workload(rules,initial,events)

def run_one(method_name, cls, workload_path):
    t0=time.perf_counter()
    workload=decode_workload(workload_path)
    matcher=cls(workload.rules, workload.initial)
    init=matcher.result()
    init_s=time.perf_counter()
    facts={f.fid:f for f in workload.initial}
    initial_exact=(canon_result(init)==canon_result(oracle_all(workload.rules,facts)))
    rows=[]
    update_seconds=0.0
    for i,(op,fact) in enumerate(workload.events):
        u0=time.perf_counter()
        matcher.update(op,fact)
        result=matcher.result()
        prediction=canon_result(result)
        result_digest=hashlib.sha256(canon(prediction).encode()).hexdigest()
        u1=time.perf_counter()
        update_seconds += u1-u0
        if op=="insert": facts[fact.fid]=fact
        else: del facts[fact.fid]
        oracle=oracle_all(workload.rules,facts)
        exact=(canon_result(result)==canon_result(oracle))
        rows.append({"event_index":i,"op":op,"fact_id":fact.fid,"latency_seconds":u1-u0,
                     "exact_oracle":exact,"prediction_sha256":result_digest,
                     "prediction":prediction,
                     "retained_match_tuples":matcher.stored_tuples(),"work_counter":matcher.work})
    return {"method":method_name,"initial_exact_oracle":initial_exact,
            "initial_prediction_sha256":digest(init),"initial_prediction":canon_result(init),
            "initial_seconds":init_s-t0,"end_to_end_seconds":(init_s-t0)+update_seconds,
            "final_work_counter":matcher.work,"final_retained_match_tuples":matcher.stored_tuples()},rows

def measure_memory(cls, workload_path):
    tracemalloc.start()
    workload=decode_workload(workload_path)
    matcher=cls(workload.rules,workload.initial)
    matcher.result()
    facts={f.fid:f for f in workload.initial}
    for op,fact in workload.events:
        matcher.update(op,fact); matcher.result()
        if op=="insert": facts[fact.fid]=fact
        else: del facts[fact.fid]
    _,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",required=True)
    p.add_argument("--seeds",type=int,nargs="+",default=[11,23,37,41,59])
    p.add_argument("--rules",type=int,default=16)
    p.add_argument("--initial-facts",type=int,default=120)
    p.add_argument("--events",type=int,default=60)
    args=p.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    cfg={"seeds":args.seeds,"rules":args.rules,"initial_facts":args.initial_facts,"events":args.events,
         "python":sys.version,"platform":platform.platform(),"measurement":"3 timed repetitions per seed, one discarded warm-up per method; input JSON decoding + matcher initialization + exact update path timed; independent oracle outside timing; tracemalloc separate replay"}
    (out/"config.json").write_text(json.dumps(cfg,indent=2)+"\n")
    # One discarded warm-up per method on a fixed generated workload.
    warm=make_workload(0,args.rules,args.initial_facts,args.events)
    warm_path=out/"warmup_workload.json"
    warm_path.write_text(json.dumps(encode_workload(warm),indent=2)+"\n")
    for name,cls in METHODS:
        run_one(name,cls,warm_path)
    raw=open(out/"raw_updates.jsonl","w")
    summary=[]
    for seed in args.seeds:
        w=make_workload(seed,args.rules,args.initial_facts,args.events)
        workload_path=out/f"workload_seed_{seed}.json"
        workload_path.write_text(json.dumps(encode_workload(w),indent=2)+"\n")
        for rep in range(3):
            order=METHODS[rep%len(METHODS):]+METHODS[:rep%len(METHODS)]
            for name,cls in order:
                record,rows=run_one(name,cls,workload_path)
                record.update({"seed":seed,"repeat":rep})
                summary.append(record)
                for row in rows:
                    raw.write(json.dumps({"seed":seed,"repeat":rep,"method":name,**row},sort_keys=True)+"\n")
                raw.flush()
                print(json.dumps({k:v for k,v in record.items() if k!="initial_prediction"},sort_keys=True),flush=True)
        for name,cls in METHODS:
            mem=measure_memory(cls,workload_path)
            for record in summary:
                if record["seed"]==seed and record["method"]==name:
                    record["tracemalloc_peak_bytes"] = mem
    raw.close()
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")

if __name__=="__main__": main()
