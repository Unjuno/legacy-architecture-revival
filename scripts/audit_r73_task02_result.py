#!/usr/bin/env python3
"""Read-only integrity audit of saved R73 worker outputs; no inference rerun."""
import argparse
import collections
import hashlib
import json
import re
import statistics
import tarfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/"data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz"
ARCHIVE_SHA="0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
MEMBER="tasks_1-20_v1-2/en-valid/qa2_valid.txt"
ROUTES=("A","D","C_seed4101","C_seed4102","C_seed4103")

def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):
    value=re.sub(r"\s+"," ",s.strip().rstrip(".,?!")).casefold()
    if value.startswith(("the ","a ","an ")):value=value.split(" ",1)[1]
    return value

def source_queries(raw):
    rows=[];sid=-1;last={};query_index=collections.Counter();errors=[]
    for line_no,line in enumerate(raw.decode().splitlines(),1):
        if not line.strip():continue
        m=re.match(r"^(\d+) (.*)$",line)
        if not m:errors.append({"line":line_no,"why":"line_number"});continue
        line_id,body=int(m.group(1)),m.group(2)
        if line_id==1:
            sid+=1;query_index[sid]=0
        fields=body.split("\t")
        if len(fields)==3:
            qi=query_index[sid];query_index[sid]+=1
            question=fields[0].strip();answer=norm(fields[1])
            row_key=f"{sid}\0{qi}\0{line_id}\0{question.casefold()}"
            rows.append({"story_id":sid,"query_index":qi,"line_id":line_id,"question_sha256":sha(question.encode()),"answer":answer,"row_id":sha(row_key.encode())})
        elif len(fields)!=1:errors.append({"line":line_no,"why":"field_count"})
    return rows,errors

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--source-output",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    src=args.source_output if args.source_output.is_absolute() else ROOT/args.source_output
    out=args.output if args.output.is_absolute() else ROOT/args.output
    if out.exists():raise SystemExit("preserve existing adjudication archive")
    out.mkdir(parents=True)
    archive=ARCHIVE.read_bytes();errors=[]
    if sha(archive)!=ARCHIVE_SHA:errors.append("archive_hash")
    with tarfile.open(ARCHIVE,"r:gz") as tf:
        f=tf.extractfile(MEMBER);raw=f.read() if f else b""
    source_rows,source_errors=source_queries(raw)
    if source_errors:errors.append("source_row_parse")
    run=json.loads((src/"run_manifest.json").read_text())
    if run.get("source",{}).get("member")!=MEMBER or run.get("source",{}).get("member_sha256")!=sha(raw):errors.append("source_identity")
    if run.get("test_payload_accessed") is not False or run.get("task2_train_payload_accessed") is not False:errors.append("split_boundary")
    for rel,digest in run.get("code_sha256",{}).items():
        if sha((ROOT/rel).read_bytes())!=digest:errors.append("code_hash:"+rel)
    for seed,digest in run.get("model_sha256",{}).items():
        model=ROOT/f"results/r40_babi_task03_h1_h2_h3_20261205_r1/C_seed{seed}.pkl"
        if not model.is_file() or sha(model.read_bytes())!=digest:errors.append("model_hash:"+str(seed))
    route_summary={}
    for route in ROUTES:
        folder=src/route
        reports=json.loads((folder/"worker.json").read_text())
        predictions=[json.loads(x) for x in (folder/"predictions.jsonl").read_text().splitlines() if x]
        latencies=[json.loads(x) for x in (folder/"latency.jsonl").read_text().splitlines() if x]
        if len(predictions)!=len(source_rows) or len(latencies)!=len(source_rows):errors.append("row_count:"+route)
        for expected,observed in zip(source_rows,predictions):
            if any(observed.get(k)!=expected[k] for k in ("story_id","query_index","line_id","row_id","gold")):
                errors.append("source_row_identity:"+route)
        correct=sum(bool(x["correct"]) for x in predictions)
        none=sum(x["prediction"] is None for x in predictions)
        if correct!=0 or none!=len(source_rows):errors.append("saved_route_outcome:"+route)
        if reports.get("accuracy")!=0.0 or reports.get("query_parse_failures")!=0 or reports.get("unparsed_facts")!=0:errors.append("worker_report:"+route)
        route_summary[route]={"queries":len(predictions),"correct":correct,"accuracy":correct/len(predictions) if predictions else None,"null_predictions":none,"unparsed_facts":reports.get("unparsed_facts"),"query_parse_failures":reports.get("query_parse_failures"),"model_bytes":reports.get("model_artifact_bytes"),"peak_rss_bytes":reports.get("peak_rss_bytes"),"p50_latency_ms":statistics.median(x["latency_ms"] for x in latencies)}
    launches=json.loads((src/"launches.json").read_text())
    if len(launches)!=len(ROUTES) or any(x.get("returncode")!=0 for x in launches):errors.append("worker_launch_status")
    for route in ROUTES:
        if not any(x.get("label")==route for x in launches):errors.append("missing_worker_launch:"+route)
    analysis=json.loads((src/"analysis.json").read_text())
    if analysis.get("teacher_accuracy_gate") is not False or analysis.get("H1",{}).get("status")!="NOT_RUN_VALIDATION_GATE" or analysis.get("H2",{}).get("status")!="NOT_RUN_VALIDATION_GATE":errors.append("gate_reproduction")
    for route in ROUTES:
        if abs(analysis.get("routes",{}).get(route,{}).get("accuracy",-1))>1e-15:errors.append("analysis_accuracy:"+route)
    failure={"type":"archive_finalization_error","exception":"KeyError: 'speed_draws'","location":"bootstrap_draws serialization after analysis.json write","bootstrap_draws_file_bytes":(src/"bootstrap_draws.jsonl").stat().st_size}
    report={"study_id":"R73","audit_status":"PASS" if not errors else "FAIL","study_status":"H1_NOT_RUN_VALIDATION_GATE; H2_NOT_RUN_VALIDATION_GATE","errors":errors,"source_archive_sha256":ARCHIVE_SHA,"validation_member":MEMBER,"validation_sha256":sha(raw),"stories":len({r["story_id"] for r in source_rows}),"queries":len(source_rows),"routes":route_summary,"validation_task_semantics":"object-location questions (example: Where is the apple?); saved R73 path queried actor-current-location state","test_payload_accessed":False,"task2_train_accessed":False,"r1_finalization_failure":failure,"no_model_reexecution":True}
    (out/"adjudication.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"study_id":"R73","audit":report["audit_status"],"study":report["study_status"],"stories":report["stories"],"queries":report["queries"],"route_accuracy":{k:v["accuracy"] for k,v in route_summary.items()},"errors":len(errors)},sort_keys=True))
    if errors:raise SystemExit(1)

if __name__=="__main__":main()
