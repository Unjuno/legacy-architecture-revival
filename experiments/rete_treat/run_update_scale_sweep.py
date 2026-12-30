from __future__ import annotations
import argparse,hashlib,json,platform,sys,time
from pathlib import Path
from update_match import ReTeStyle,TreatStyle,oracle_all
from update_match_v2 import AdaptiveJoinRecompute,make_profile
from run_update_benchmark import canon,canon_result,decode_workload,encode_workload

METHODS=[("rete_style",ReTeStyle),("treat_style",TreatStyle),("adaptive_join_recompute",AdaptiveJoinRecompute)]
SCALES={"small":{"rules":16,"facts":120,"entities":32},"large":{"rules":64,"facts":480,"entities":96}}
REGIMES=("irrelevant","isolated_alpha","join_completing","mixed_random")
SEEDS=(11,23,37,41,59)

def sha_prediction(pred): return hashlib.sha256(canon(pred).encode()).hexdigest()

def run(method,cls,path,cell):
    t0=time.perf_counter(); w=decode_workload(path); m=cls(w.rules,w.initial)
    initial=canon_result(m.result()); init_done=time.perf_counter()
    rows=[]; upd_total=0.0
    for i,(op,f) in enumerate(w.events):
        a=time.perf_counter(); m.update(op,f); result=m.result(); pred=canon_result(result); digest=sha_prediction(pred); b=time.perf_counter()
        upd_total+=b-a
        rows.append({**cell,"method":method,"event_index":i,"op":op,"fact_id":f.fid,"latency_seconds":b-a,"prediction_sha256":digest,"work_counter":m.work,"planner_postings_examined":getattr(m,"plan_counter",0),"retained_match_tuples":m.stored_tuples()})
        if method=="rete_style" and cell["repeat"]==0:
            with open(cell["prediction_path"],"a") as out:
                out.write(json.dumps({**{k:cell[k] for k in ("scale","regime","seed")},"event_index":i,"prediction":pred},sort_keys=True)+"\n")
    record={**cell,"method":method,"initial_seconds":init_done-t0,"end_to_end_seconds":init_done-t0+upd_total,"initial_prediction_sha256":sha_prediction(initial),"final_work_counter":m.work,"final_planner_postings_examined":getattr(m,"plan_counter",0),"final_retained_match_tuples":m.stored_tuples()}
    if method=="rete_style" and cell["repeat"]==0:
        with open(cell["prediction_path"],"a") as out:
            out.write(json.dumps({**{k:cell[k] for k in ("scale","regime","seed")},"event_index":-1,"prediction":initial},sort_keys=True)+"\n")
    return record,rows

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--out",required=True); args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    cfg={"scales":SCALES,"regimes":REGIMES,"seeds":SEEDS,"repeats":3,"events":60,"predicates":8,"warmup":1,"measurement":"JSON load, matcher setup, output serialization, updates timed; independent oracle outside timer; per-seed/cell state + process RSS in separate processes","python":sys.version,"platform":platform.platform()}
    (out/"config.json").write_text(json.dumps(cfg,indent=2)+"\n")
    if (out/"predictions.jsonl").exists(): raise SystemExit("refusing to overwrite prediction archive")
    workloads={}
    for scale,spec in SCALES.items():
        for regime in REGIMES:
            for seed in SEEDS:
                key=(scale,regime,seed); w=make_profile(seed,spec["rules"],spec["facts"],60,regime,8,spec["entities"])
                path=out/f"workload_{scale}_{regime}_seed{seed}.json"
                path.write_text(json.dumps(encode_workload(w),indent=2)+"\n"); workloads[key]=path
                if regime=="join_completing":
                    state={f.fid:f for f in w.initial}; before=sum(map(len,oracle_all(w.rules,state).values()))
                    for j in range(0,len(w.events),2):
                        op,f=w.events[j]; state[f.fid]=f
                        after=sum(map(len,oracle_all(w.rules,state).values()))
                        if after<=before: raise AssertionError(f"join-completing witness failed {key} pair {j//2}")
                        del state[f.fid]; before=sum(map(len,oracle_all(w.rules,state).values()))
    wp=workloads[("small","mixed_random",11)]
    for _,cls in METHODS: run("warmup",cls,wp,{"scale":"warmup","regime":"mixed_random","seed":0,"repeat":-1,"prediction_path":str(out/"warmup_predictions.jsonl")})
    raw=open(out/"raw_updates.jsonl","w"); summary=[]; shared_hash={}
    for (scale,regime,seed),path in workloads.items():
        predpath=str(out/"predictions.jsonl")
        for repeat in range(3):
            order=METHODS[repeat%3:]+METHODS[:repeat%3]
            for name,cls in order:
                cell={"scale":scale,"regime":regime,"seed":seed,"repeat":repeat,"prediction_path":predpath}
                record,rows=run(name,cls,path,cell); summary.append(record)
                for row in rows:
                    key=(scale,regime,seed,repeat,row["event_index"])
                    prev=shared_hash.setdefault(key,row["prediction_sha256"])
                    if prev!=row["prediction_sha256"]: raise AssertionError(f"method mismatch {key}")
                    raw.write(json.dumps({k:v for k,v in row.items() if k!="prediction_path"},sort_keys=True)+"\n")
            raw.flush()
        print(json.dumps({"scale":scale,"regime":regime,"seed":seed,"runs":9},sort_keys=True),flush=True)
    raw.close(); (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
if __name__=="__main__": main()
