#!/usr/bin/env python3
"""Independent R6 archive audit. Does not import the matcher implementation."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path


def canonical(x): return json.dumps(x,sort_keys=True,separators=(",",":"))
def sha(x): return hashlib.sha256(canonical(x).encode()).hexdigest()

def gold(rules, facts):
    # Direct source-WME scans, independent of the production alpha/beta indexes.
    result={}
    ordered=[facts[k] for k in sorted(facts)]
    for rule in rules:
        found=set()
        def walk(i, env, ids):
            if i==len(rule["conditions"]):
                found.add(tuple(ids)); return
            cond=rule["conditions"][i]
            for f in ordered:
                if f["pred"]!=cond["pred"] or len(f["args"])!=len(cond["args"]): continue
                e=dict(env); ok=True
                for term,value in zip(cond["args"],f["args"]):
                    if isinstance(term,int):
                        if term!=value: ok=False; break
                    elif term in e and e[term]!=value: ok=False; break
                    else: e[term]=value
                if ok: walk(i+1,e,ids+[f["fid"]])
        walk(0,{},[])
        result[str(rule["rid"])]=[list(t) for t in sorted(found)]
    return result

def main(root):
    root=Path(root)
    summary=json.loads((root/"summary.json").read_text())
    rows=[json.loads(x) for x in (root/"raw_updates.jsonl").read_text().splitlines()]
    config=json.loads((root/"config.json").read_text())
    seeds=config["seeds"]
    repeats=sorted({x.get("repeat",-1) for x in summary})
    n_events=config["events"]
    assert len(summary)==len(seeds)*len(repeats)*3, f"unexpected summary rows {len(summary)}"
    assert len(rows)==len(seeds)*len(repeats)*3*n_events, f"unexpected update rows {len(rows)}"
    failures=[]
    per_seed={}
    for seed in seeds:
        d=json.loads((root/f"workload_seed_{seed}.json").read_text())
        rules=d["rules"]
        for rep in repeats:
            for name in ("rete_style","treat_style","indexed_recompute"):
                rec=next(x for x in summary if x["seed"]==seed and x.get("repeat",-1)==rep and x["method"]==name)
                facts={f["fid"]:f for f in d["initial"]}
                g=gold(rules,facts)
                if rec["initial_prediction"]!=g: failures.append((seed,rep,name,"initial"))
                if rec["initial_prediction_sha256"]!=sha(g): failures.append((seed,rep,name,"initial_sha"))
                for i,event in enumerate(d["events"]):
                    f=event["fact"]
                    if event["op"]=="insert":
                        assert f["fid"] not in facts
                        facts[f["fid"]]=f
                    else:
                        assert f["fid"] in facts and facts[f["fid"]]==f
                        del facts[f["fid"]]
                    expected=gold(rules,facts)
                    row=next(x for x in rows if x["seed"]==seed and x.get("repeat",-1)==rep and x["method"]==name and x["event_index"]==i)
                    if row["prediction"]!=expected or not row["exact_oracle"]: failures.append((seed,rep,name,i))
                    if row["prediction_sha256"]!=sha(expected): failures.append((seed,rep,name,i,"sha"))
                    per_seed.setdefault((seed,rep,i),{})[name]=row["prediction_sha256"]
    parity=all(len(set(x.values()))==1 for x in per_seed.values())
    if failures: raise SystemExit(f"FAIL {len(failures)} mismatches; first={failures[0]}")
    if not parity: raise SystemExit("FAIL methods disagree")
    print(json.dumps({"status":"R6_INDEPENDENT_AUDIT_PASS","summary_rows":len(summary),"update_predictions_audited":len(rows),"independent_mismatches":0,"cross_method_parity":parity,"seeds":len(seeds),"repeats":len(repeats),"independent_mismatches":0},indent=2))

if __name__=="__main__": main(sys.argv[1])
