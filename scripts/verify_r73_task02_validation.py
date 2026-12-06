#!/usr/bin/env python3
"""Independent replay and audit of the R73 validation-only run."""
import argparse
import collections
import hashlib
import itertools
import json
import pickle
import re
import subprocess
import sys
import tarfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz"
ARCHIVE_SHA = "0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
VALID_MEMBER = "tasks_1-20_v1-2/en-valid/qa2_valid.txt"
TEST_MEMBER = "tasks_1-20_v1-2/en-valid/qa2_test.txt"
MODEL_ROOT = ROOT / "results/r40_babi_task03_h1_h2_h3_20261205_r1"
MODEL_SHA = {4101:"8f9fca5ee733878bd32a78ceba2e2ae4448a43dcae73323a5299010003e30a79",4102:"0f7549b9c1fe07f0533e8b21e207e1973e626bfaba7a45b49312882ede1061e2",4103:"d063f92ec6bf16cd3cb0a987692f5a8fb73f9941d4a4e431d377010e04ee893c"}
D_MODEL_BYTES = 15_241_693
SEED = 7302
DRAWS = 10_000


def sha(b): return hashlib.sha256(b).hexdigest()

def clean(s):
    t=re.sub(r"\s+"," ",s.strip().rstrip(".,?!")).casefold()
    if t.startswith(("the ","a ","an ")):t=t.split(" ",1)[1]
    return t

def parse_source(raw):
    out=[]; cur=None; sid=-1; errors=[]
    for lineno,line in enumerate(raw.decode().splitlines(),1):
        if not line.strip():continue
        m=re.match(r"^(\d+) (.*)$",line)
        if not m:errors.append((lineno,"line"));continue
        line_id,body=int(m.group(1)),m.group(2)
        if line_id==1:
            if cur is not None:out.append(cur)
            sid+=1;cur={"story_id":sid,"facts":[],"queries":[]}
        if cur is None:errors.append((lineno,"story"));continue
        fields=body.split("\t")
        if len(fields)==1:cur["facts"].append((line_id,fields[0].strip()))
        elif len(fields)==3:
            try:support=[int(x) for x in fields[2].split()]
            except ValueError:support=[];errors.append((lineno,"support"))
            cur["queries"].append({"line_id":line_id,"question":fields[0].strip(),"answer":clean(fields[1]),"support_ids":support})
        else:errors.append((lineno,"fields"))
    if cur is not None:out.append(cur)
    return out,errors

def query_actor(text):
    m=re.fullmatch(r"Where is (.+?)\?",text.strip(),re.I)
    return clean(m.group(1)) if m else None

def predict(story,q,extractor):
    actor=query_actor(q["question"])
    if actor is None:return None,{"query_parse_failed":True,"facts_seen":0,"facts_unparsed":0}
    loc={};seen=bad=0
    for line_id,text in story["facts"]:
        if line_id>=q["line_id"]:continue
        seen+=1;e=extractor(text,line_id)
        if e is None:bad+=1;continue
        if e.kind=="move":
            dst=e.location
            if dst=="there":dst=loc.get(e.actor)
            if dst:loc[e.actor]=clean(dst)
    return loc.get(actor),{"query_parse_failed":False,"facts_seen":seen,"facts_unparsed":bad}

def load_route(method,seed):
    if method=="A":
        from experiments.babi_task03_h1_h2_h3.core import lexical_event
        return lexical_event
    if method=="D":
        from experiments.babi_task03_h1_h2_h3.representations import SpacyEventParser
        return SpacyEventParser().parse
    from experiments.babi_task03_h1_h2_h3.representations import EventStudent
    raw=(MODEL_ROOT/f"C_seed{seed}.pkl").read_bytes()
    if sha(raw)!=MODEL_SHA[seed]:raise ValueError("C hash")
    obj=pickle.loads(raw)
    if not isinstance(obj,EventStudent) or not obj._fitted:raise ValueError("C type")
    return obj.parse

def per_story(rows,field):
    d=collections.defaultdict(list)
    for x in rows:d[x["story_id"]].append(float(x[field]))
    return {k:float(np.mean(v)) for k,v in d.items()}

def ci(x):return [float(v) for v in np.quantile(x,[.025,.975],method="linear")]

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);ap.add_argument("--verification-name",default="independent_verification.json");args=ap.parse_args()
    out=args.output if args.output.is_absolute() else ROOT/args.output
    dest=out/args.verification_name
    if dest.exists():raise SystemExit("preserve prior verifier output")
    errors=[]
    archive=ARCHIVE.read_bytes()
    if sha(archive)!=ARCHIVE_SHA:errors.append("archive_hash")
    with tarfile.open(ARCHIVE,"r:gz") as tf:
        vm=tf.extractfile(VALID_MEMBER);vraw=vm.read() if vm else b""
        try: tm=tf.getmember(TEST_MEMBER)
        except KeyError: tm=None
        # Check test member metadata only; do not open its byte stream.
        if tm is None or tm.size<=0:errors.append("task2_test_member_metadata")
    source=json.loads((out/"validation_source.json").read_text())
    if source!={"archive_sha256":ARCHIVE_SHA,"member":VALID_MEMBER,"member_size":len(vraw),"member_sha256":sha(vraw)}:errors.append("validation_source_identity")
    stories,parse_errors=parse_source(vraw)
    if parse_errors:errors.append("source_parse_errors")
    code_manifest=json.loads((out/"run_manifest.json").read_text())
    if code_manifest.get("test_payload_accessed") is not False or code_manifest.get("task2_train_payload_accessed") is not False:errors.append("data_boundary")
    if code_manifest.get("source")!=source:errors.append("run_source_identity")
    for rel,digest in code_manifest.get("code_sha256",{}).items():
        if sha((ROOT/rel).read_bytes())!=digest:errors.append("code_hash:"+rel)
    manifest_entries={}
    for line in (out/"SHA256SUMS").read_text().splitlines():
        digest,rel=line.split("  ",1);path=(ROOT/rel).resolve()
        try:path.relative_to(out.resolve())
        except ValueError:errors.append("checksum_path_escape");continue
        if not path.is_file() or sha(path.read_bytes())!=digest:errors.append("checksum_mismatch:"+rel)
        if rel in manifest_entries:errors.append("checksum_duplicate:"+rel)
        manifest_entries[rel]=digest
    expected_manifest={p.relative_to(ROOT).as_posix() for p in out.rglob("*") if p.is_file() and p.name!="SHA256SUMS"}
    if set(manifest_entries)!=expected_manifest:errors.append("checksum_coverage")
    worker_reports={};pred_rows={};lat_rows={};
    for label in ("A","D","C_seed4101","C_seed4102","C_seed4103"):
        folder=out/label
        worker_reports[label]=json.loads((folder/"worker.json").read_text())
        pred_rows[label]=[json.loads(x) for x in (folder/"predictions.jsonl").read_text().splitlines() if x]
        lat_rows[label]=[json.loads(x) for x in (folder/"latency.jsonl").read_text().splitlines() if x]
        meth="C" if label.startswith("C_") else label
        seed=int(label.split("seed")[1]) if label.startswith("C_") else None
        if worker_reports[label].get("method")!=meth or worker_reports[label].get("seed")!=seed or worker_reports[label].get("source_member")!=VALID_MEMBER:errors.append("worker_identity:"+label)
        extractor=load_route(meth,seed)
        expected=[];expected_lat_keys=set()
        for story in stories:
            for qi,q in enumerate(story["queries"]):
                pred,diag=predict(story,q,extractor)
                key=f"{story['story_id']}\0{qi}\0{q['line_id']}\0{q['question'].casefold()}"
                expected.append({"row_id":hashlib.sha256(key.encode()).hexdigest(),"story_id":story["story_id"],"query_index":qi,"line_id":q["line_id"],"gold":q["answer"],"prediction":pred,"correct":pred==q["answer"],**diag})
                expected_lat_keys.add((story["story_id"],qi))
        if pred_rows[label]!=expected:errors.append("prediction_replay:"+label)
        if {(r["story_id"],r["query_index"]) for r in lat_rows[label]}!=expected_lat_keys:errors.append("latency_coverage:"+label)
        if worker_reports[label].get("queries")!=len(expected) or worker_reports[label].get("stories")!=len(stories):errors.append("worker_coverage:"+label)
    grouped={label:per_story(rows,"correct") for label,rows in pred_rows.items()}
    latency_grouped={label:per_story(lat_rows[label],"latency_ms") for label in lat_rows}
    shared=sorted(grouped["D"])
    rng=np.random.default_rng(SEED);boot_idx=rng.integers(0,len(shared),size=(DRAWS,len(shared)))
    metric={label:float(np.mean([r["correct"] for r in pred_rows[label]])) for label in pred_rows}
    h2={}
    for seed in (4101,4102,4103):
        label=f"C_seed{seed}"
        loss=np.array([grouped["D"][sid]-grouped[label][sid] for sid in shared])
        dl=np.array([latency_grouped["D"][sid] for sid in shared]);cl=np.array([latency_grouped[label][sid] for sid in shared])
        loss_draw=loss[boot_idx].mean(axis=1)
        speed_draw=dl[boot_idx].mean(axis=1)/cl[boot_idx].mean(axis=1)
        actual=json.loads((out/"analysis.json").read_text())["H2"]["per_seed"][label]
        if [round(x*100,12) for x in ci(loss_draw)]!=[round(x,12) for x in actual["quality_loss_ci95_pp"]]:errors.append("quality_bootstrap:"+label)
        if [round(x,12) for x in ci(speed_draw)]!=[round(x,12) for x in actual["speed_ratio_ci95"]]:errors.append("speed_bootstrap:"+label)
        if not np.array_equal(np.array([json.loads(x)["speed_ratio"] for x in (out/"bootstrap_draws.jsonl").read_text().splitlines() if json.loads(x).get("seed")==label]),speed_draw):errors.append("saved_speed_draws:"+label)
        startup=json.loads((out/"launches.json").read_text())
        wall={x["label"]:x["wall_seconds"] for x in startup}
        if abs(wall["D"]/wall[label]-actual["startup_worker_ratio"])>1e-12:errors.append("startup_ratio:"+label)
        h2[label]={"quality_loss_ci95_pp":[100*x for x in ci(loss_draw)],"speed_ratio_ci95":ci(speed_draw)}
    h1_by_story=[]
    for sid in shared:
        vals=[]
        for seed in (4101,4102,4103):
            label=f"C_seed{seed}"
            vals.append(grouped[label][sid]-grouped["A"][sid])
        h1_by_story.append(float(np.mean(vals)))
    h1_draw=np.array(h1_by_story)[boot_idx].mean(axis=1)
    analysis=json.loads((out/"analysis.json").read_text())
    h1_expected=100*(np.mean([metric[f"C_seed{s}"] for s in (4101,4102,4103)])-metric["A"])
    if abs(h1_expected-analysis["H1"]["metrics"]["mean_C_minus_A_pp"])>1e-12:errors.append("H1_point_estimate")
    if [round(x*100,12) for x in ci(h1_draw)]!=[round(x,12) for x in analysis["H1"]["metrics"]["paired_story_bootstrap_ci95_pp"]]:errors.append("H1_bootstrap")
    teacher_ok=metric["D"]>=.95
    h1_pass=teacher_ok and metric["A"]<.995 and h1_expected>=5 and 100*ci(h1_draw)[0]>0
    h2_pass=teacher_ok
    for seed in (4101,4102,4103):
        label=f"C_seed{seed}";act=analysis["H2"]["per_seed"][label];dworker=worker_reports["D"];cworker=worker_reports[label]
        h2_pass &= ci(np.array([grouped["D"][s]-grouped[label][s] for s in shared])[boot_idx].mean(axis=1))[1]<=.01
        h2_pass &= ci(np.array([latency_grouped["D"][s] for s in shared])[boot_idx].mean(axis=1)/np.array([latency_grouped[label][s] for s in shared])[boot_idx].mean(axis=1))[0]>=2
        h2_pass &= act["startup_worker_ratio"]>=2 and cworker["model_artifact_bytes"]<=D_MODEL_BYTES and cworker["peak_rss_bytes"]<=dworker["peak_rss_bytes"]
        h2_pass &= not any(cworker["imports"].get(k,False) for k in ("spacy","torch","transformers"))
    if (analysis["H2"]["status"]=="READY_FOR_TEST")!=bool(h2_pass):errors.append("H2_gate")
    if (analysis["H1"]["status"]=="READY_FOR_TEST")!=bool(h1_pass):errors.append("H1_gate")
    # Verify H2 CI and route accuracy details exactly enough to catch report drift.
    for label,acc in metric.items():
        if abs(analysis["routes"][label]["accuracy"]-acc)>1e-15:errors.append("accuracy_summary:"+label)
    result={"study_id":"R73","status":"PASS" if not errors else "FAIL","errors":errors,"validation_stories":len(stories),"validation_queries":sum(len(s["queries"]) for s in stories),"routes_replayed":len(pred_rows),"H1_candidate_ready":bool(h1_pass),"H2_candidate_ready":bool(h2_pass),"test_payload_opened":False,"task2_train_payload_opened":False}
    dest.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"study_id":"R73","verification":result["status"],"errors":len(errors),"stories":len(stories),"queries":result["validation_queries"],"H1_ready":bool(h1_pass),"H2_ready":bool(h2_pass)},sort_keys=True))
    if errors:raise SystemExit(1)

if __name__=="__main__":main()
