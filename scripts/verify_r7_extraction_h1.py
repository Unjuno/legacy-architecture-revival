#!/usr/bin/env python3
"""Independent archive verifier and registered analysis for R7 synthetic H1."""
from __future__ import annotations
import argparse,hashlib,json,random
from pathlib import Path

def answer(graph,query):
    active={query["start"]}
    for rel in query["relations"]:
        nxt=set()
        for s,r,o in graph:
            if s in active and r==rel:nxt.add(o)
        active=nxt
    return sorted(active)

def boot_ci(values,seed,reps=10000):
    rng=random.Random(seed);n=len(values);stats=[]
    for _ in range(reps):stats.append(sum(values[rng.randrange(n)] for _ in range(n))/n)
    stats.sort();return [stats[int(.025*reps)],stats[int(.975*reps)-1]]

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--examples",required=True);ap.add_argument("--predictions",required=True);ap.add_argument("--environment",required=True);ap.add_argument("--out",required=True);a=ap.parse_args()
    exs=[json.loads(x) for x in Path(a.examples).read_text().splitlines() if x.strip()];rows=[json.loads(x) for x in Path(a.predictions).read_text().splitlines() if x.strip()];env=json.loads(Path(a.environment).read_text());errs=[]
    if len(exs)!=1000:errs.append(f"expected 1000 examples, got {len(exs)}")
    byid={x["example_id"]:x for x in exs};rowmap={x["example_id"]:x for x in rows}
    if len(byid)!=len(exs) or len(rowmap)!=len(rows) or set(byid)!=set(rowmap):errs.append("example/prediction ID mismatch or duplicate")
    if env.get("input_sha256")!=hashlib.sha256(Path(a.examples).read_bytes()).hexdigest():errs.append("input hash mismatch")
    for eid,ex in byid.items():
        if any(f["template_id"] not in [2,3,4,5] for f in ex["facts"]):errs.append(f"held-out template violation {eid}");break
        if answer(ex["gold_triples"],ex["query"])!=[ex["gold_answer"]]:errs.append(f"gold query mismatch {eid}");break
        row=rowmap.get(eid)
        if row:
            if row["answer_a"]!=answer(row["a_triples"],ex["query"]):errs.append(f"A execution mismatch {eid}")
            if row["answer_b"]!=answer(row["b_triples"],ex["query"]):errs.append(f"B execution mismatch {eid}")
            if row["a_exact"]!=(row["answer_a"]==[ex["gold_answer"]]) or row["b_exact"]!=(row["answer_b"]==[ex["gold_answer"]]):errs.append(f"accuracy field mismatch {eid}")
            if row["gold_triples"]!=ex["gold_triples"]:errs.append(f"gold triple mismatch {eid}")
            if len(row["raw_model_outputs"])!=len(ex["facts"]):errs.append(f"raw output count mismatch {eid}")
    n=min(len(exs),len(rows));rows=[rowmap[e["example_id"]] for e in exs[:n] if e["example_id"] in rowmap]
    aa=sum(bool(x["a_exact"]) for x in rows)/n if n else 0;ba=sum(bool(x["b_exact"]) for x in rows)/n if n else 0;diff=[int(x["b_exact"])-int(x["a_exact"]) for x in rows];ci=boot_ci(diff,20261207) if n else [0,0]
    tp=fp=fn=valid=total=0
    for ex,row in zip(exs,rows):
        gold={tuple(t) for t in ex["gold_triples"]};pred={tuple(t) for t in row["b_triples"]};tp+=len(gold&pred);fp+=len(pred-gold);fn+=len(gold-pred);valid+=sum(bool(x["valid"]) for x in row["raw_model_outputs"]);total+=len(row["raw_model_outputs"])
    p=tp/(tp+fp) if tp+fp else 0;r=tp/(tp+fn) if tp+fn else 0;vr=valid/total if total else 0;adequate=p>=.90 and r>=.90 and vr>=.98
    status=("PASS" if ba-aa>=.05 and ci[0]>0 else "FAIL" if ci[1]<.05 else "UNCERTAIN") if adequate else "FAIL"
    if errs:status="UNCERTAIN / AUDIT_FAIL"
    report={"audit":"PASS" if not errs else "FAIL","errors":errs,"n":n,"accuracy_A":aa,"accuracy_B":ba,"paired_difference_B_minus_A":ba-aa,"paired_example_bootstrap_95_ci":ci,"bootstrap_replicates":10000,"bootstrap_rng_seed":20261207,"triple_micro_precision":p,"triple_micro_recall":r,"valid_output_rate":vr,"teacher_adequacy_gate":adequate,"H1_status":status,"oracle_accuracy":1.0,"seed_rows":{str(s):sum(x["seed"]==s for x in rows) for s in sorted({x["seed"] for x in rows})}}
    Path(a.out).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n");print(json.dumps(report,indent=2,sort_keys=True));raise SystemExit(0 if not errs else 1)
if __name__=="__main__":main()
