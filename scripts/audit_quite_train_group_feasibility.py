#!/usr/bin/env python3
"""R51: inspect only preregistered QUITE official-train group payloads.

The runner intentionally emits aggregate profiles only: no example IDs, names,
text, per-example answer values, or ProbLog statements are written.
"""
from __future__ import annotations

import argparse, csv, hashlib, io, json, math, platform, sys, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

COMMIT = "2d5197b867452da937ab9cd44091ec962da8a0b4"
ROOT = f"https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus"
META_URL = f"{ROOT}/Metadata.csv"
META_BLOB = "0d568d0e7d92151994e374c2ffc55a6e6d3de55d"
FIT = {"ALARM", "ASIA", "CHILD", "HAILFINDER", "INSURANCE", "MUNIN"}
VAL = {"SACHS", "WATER"}
NEVER = {"DIABETES", "HEPAR2"}

def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "legacy-architecture-revival-r51-audit"})
    with urllib.request.urlopen(req, timeout=45) as r:
        if r.status != 200: raise RuntimeError(f"unexpected HTTP status {r.status}")
        return r.read()

def blocks(raw: bytes) -> list[str]:
    # Match upstream reader's explicit LF/LF separator without retaining blocks.
    return raw.decode("utf-8").split("\n\n")

def main() -> None:
    ap=argparse.ArgumentParser(); ap.add_argument('--output',type=Path,required=True); a=ap.parse_args()
    meta=fetch(META_URL)
    blob=hashlib.sha1(b"blob "+str(len(meta)).encode()+b"\0"+meta).hexdigest()
    if blob != META_BLOB: raise RuntimeError(f"metadata blob mismatch: {blob}")
    rows=list(csv.DictReader(io.StringIO(meta.decode("utf-8"))))
    if not rows or not {"filename","network_name","split"}.issubset(rows[0]): raise RuntimeError("metadata schema mismatch")
    # Fail closed if the preregistered groups or official-train-only rules drift.
    by_name=defaultdict(set)
    for row in rows: by_name[row["network_name"].strip()].add(row["split"].strip().casefold())
    if FIT & VAL or FIT & NEVER or VAL & NEVER: raise RuntimeError("overlapping frozen groups")
    selected=[]
    for row in rows:
        group=row["network_name"].strip(); split=row["split"].strip().casefold()
        if split == "train" and group in FIT | VAL: selected.append((group, "fit" if group in FIT else "validation", row["filename"].strip()))
    allowed=FIT|VAL
    if any(g not in allowed or not f for g,_,f in selected): raise RuntimeError("selection allowlist violation")
    if {g for g,_,_ in selected} != allowed: raise RuntimeError("one or more preregistered groups absent from official train")

    groups=defaultdict(lambda: {"subnetworks":0,"numeric_premises":0,"premise_blocks":0,"qe_questions":0,"qe_answer_blocks":0,"evidence_items":0,"finite_answers":0,"answers_out_of_range":0,"invalid_answers":0,"premise_aligned":0,"qe_aligned":0,"json_bytes":0,"premise_bytes":0,"qe_bytes":0})
    digesters={k:hashlib.sha256() for k in ("fit_json","fit_premises","fit_qe","validation_json","validation_premises","validation_qe")}
    fetched_paths=[]
    for group,part,filename in selected:
        # This loop is protected by the frozen group allowlist. Never groups and
        # official validation/test rows cannot reach fetch().
        urls={"json":f"{ROOT}/data/{filename}.json","premises":f"{ROOT}/problog_data/premises/{filename}.pl","qe":f"{ROOT}/problog_data/evidence_query_pairs/{filename}.pl"}
        raw={k:fetch(v) for k,v in urls.items()}
        data=json.loads(raw["json"].decode("utf-8"))
        numeric=data.get("numeric_premises",[]); qes=data.get("evidence_query_pairs",[])
        pblocks=blocks(raw["premises"]); qblocks=blocks(raw["qe"])
        # Match upstream reader: numeric premise count indexes premise blocks;
        # evidence/query block count indexes QE records (not evidence subitems).
        g=groups[group]; g["subnetworks"]+=1; g["numeric_premises"]+=len(numeric); g["premise_blocks"]+=len(pblocks)
        g["qe_questions"]+=len(qes); g["qe_answer_blocks"]+=len(qblocks)
        g["evidence_items"]+=sum(len(q.get("evidences",[])) for q in qes)
        for q in qes:
            value=q.get("answer")
            if isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value):
                g["finite_answers"]+=1
                if not 0 <= value <= 1: g["answers_out_of_range"]+=1
            else: g["invalid_answers"]+=1
        g["premise_aligned"]+=int(len(numeric)==len(pblocks))
        g["qe_aligned"]+=int(len(qes)==len(qblocks))
        for kind,content in raw.items():
            size_key={"json":"json_bytes","premises":"premise_bytes","qe":"qe_bytes"}[kind]
            g[size_key]+=len(content)
            digesters[f"{part}_{kind}"].update(len(content).to_bytes(8,"big")); digesters[f"{part}_{kind}"].update(content)
        fetched_paths.extend(urls.values())
    parts={}
    for part,names in (("fit",FIT),("validation",VAL)):
        sums=Counter()
        for n in names: sums.update(groups[n])
        sub=sums["subnetworks"]
        pp=sums["premise_aligned"]/sub if sub else 0
        qp=sums["qe_aligned"]/sub if sub else 0
        parts[part]={**dict(sums),"premise_alignment_rate":pp,"qe_alignment_rate":qp,
          "all_answers_finite_and_in_range":sums["invalid_answers"]==0 and sums["answers_out_of_range"]==0 and sums["finite_answers"]==sums["qe_questions"],
          "content_sha256":{"json":digesters[f"{part}_json"].hexdigest(),"premises":digesters[f"{part}_premises"].hexdigest(),"qe":digesters[f"{part}_qe"].hexdigest()}}
    # Integrity guard against accidental fetches of any unpermitted partition/group.
    if len(fetched_paths)!=len(selected)*3: raise RuntimeError("unexpected request count")
    fit=parts["fit"]; val=parts["validation"]
    passed=(fit["numeric_premises"]>=150 and fit["qe_questions"]>=100 and val["numeric_premises"]>=30 and val["qe_questions"]>=25
      and fit["premise_alignment_rate"]>=.95 and fit["qe_alignment_rate"]>=.95 and val["premise_alignment_rate"]>=.95 and val["qe_alignment_rate"]>=.95
      and fit["all_answers_finite_and_in_range"] and val["all_answers_finite_and_in_range"])
    report={"run":"R51 QUITE train-only source-group feasibility","status":"PASS" if passed else "FAIL",
      "source_commit":COMMIT,"metadata_git_blob_sha1":blob,"metadata_sha256":hashlib.sha256(meta).hexdigest(),
      "metadata_rows_read":len(rows),"official_validation_or_test_payloads_requested":False,
      "reserved_custom_test_groups_payloads_requested":False,"reserved_custom_test_groups":sorted(NEVER),
      "selected_official_train_subnetworks":len(selected),"payload_requests":len(fetched_paths),
      "requested_path_patterns":[f"{ROOT}/data/<official-train-allowlisted-filename>.json",f"{ROOT}/problog_data/premises/<official-train-allowlisted-filename>.pl",f"{ROOT}/problog_data/evidence_query_pairs/<official-train-allowlisted-filename>.pl"],
      "group_profiles":{n:dict(groups[n]) for n in sorted(allowed)},"partitions":parts,
      "thresholds":{"fit_numeric_premises":150,"fit_qe_questions":100,"validation_numeric_premises":30,"validation_qe_questions":25,"alignment_each_partition":0.95},
      "runtime":{"python":sys.version.split()[0],"platform":platform.platform()},
      "retained_example_ids_or_text":False,"retained_answer_values":False,"models_fit_or_predictions_made":False,"test_outcome_claimed":False}
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n"); print(json.dumps(report,indent=2,sort_keys=True))

if __name__=="__main__": main()
