#!/usr/bin/env python3
"""R79: aggregate-only QE input-schema audit for QUITE fit groups."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,platform,subprocess,sys,urllib.request
from collections import Counter,defaultdict
from pathlib import Path

COMMIT="2d5197b867452da937ab9cd44091ec962da8a0b4"
ROOT=f"https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus"
META_BLOB="0d568d0e7d92151994e374c2ffc55a6e6d3de55d"
FIT={"ALARM","ASIA","CHILD","INSURANCE","MUNIN"}

def fetch(url:str)->bytes:
 req=urllib.request.Request(url,headers={"User-Agent":"legacy-architecture-revival-r79-audit"})
 with urllib.request.urlopen(req,timeout=60) as r:
  if r.status!=200:raise RuntimeError(f"unexpected HTTP {r.status}")
  return r.read()
def sha(raw:bytes)->str:return hashlib.sha256(raw).hexdigest()
def sha_file(path:Path)->str:return sha(path.read_bytes())
def dtype(x):
 if x is None:return "null"
 if isinstance(x,bool):return "boolean"
 if isinstance(x,str):return "string"
 if isinstance(x,list):return "array"
 if isinstance(x,dict):return "object"
 if isinstance(x,(int,float)):return "number"
 return "other"
def textiness(x):
 if isinstance(x,str):return bool(x.strip())
 if isinstance(x,dict):return bool(x) and all(textiness(v) for v in x.values())
 if isinstance(x,list):return bool(x) and all(textiness(v) for v in x)
 return False
def schema(x,counter,prefix,depth=0):
 counter[prefix+"="+dtype(x)]+=1
 if depth>=3:return
 if isinstance(x,dict):
  for k,v in x.items():
   if isinstance(k,str):schema(v,counter,prefix+"."+k,depth+1)
 elif isinstance(x,list):
  for v in x:schema(v,counter,prefix+"[]",depth+1)

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--registered-commit",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 repo=Path(__file__).resolve().parents[1]
 head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=repo,text=True).strip()
 dirty=subprocess.check_output(["git","status","--porcelain"],cwd=repo,text=True).strip()
 if head!=a.registered_commit or dirty:raise SystemExit("CLEAN_REGISTERED_COMMIT_REQUIRED")
 meta=fetch(f"{ROOT}/Metadata.csv");blob=hashlib.sha1(b"blob "+str(len(meta)).encode()+b"\0"+meta).hexdigest()
 if blob!=META_BLOB:raise RuntimeError("metadata Git blob mismatch")
 rows=list(csv.DictReader(io.StringIO(meta.decode())))
 selected=[(r["network_name"].strip(),r["filename"].strip()) for r in rows if r["split"].strip().casefold()=="train" and r["network_name"].strip() in FIT]
 if {g for g,_ in selected}!=FIT or len(selected)!=8:raise RuntimeError("R56 fit allowlist mismatch")
 groups=defaultdict(Counter);field_types=Counter();field_names=Counter();hashes={};total=Counter();align=0;bytes_read=0
 for group,fn in selected:
  jb=fetch(f"{ROOT}/data/{fn}.json");pl=fetch(f"{ROOT}/problog_data/evidence_query_pairs/{fn}.pl");bytes_read+=len(jb)+len(pl)
  hashes[f"{group}:{fn}:json"]=sha(jb);hashes[f"{group}:{fn}:qe_pl"]=sha(pl)
  data=json.loads(jb.decode());qes=data.get("evidence_query_pairs",[]);blocks=pl.decode().split("\n\n")
  g=groups[group];g["subnetworks"]+=1;g["qe_records"]+=len(qes);g["qe_target_blocks"]+=len(blocks);g["count_aligned_subnetworks"]+=int(len(qes)==len(blocks));align+=int(len(qes)==len(blocks))
  for row in qes:
   total["rows"]+=1
   for k in sorted(row):
    field_names[k]+=1
    if k in ("query","evidences"):
     schema(row[k],field_types,k)
   query=row.get("query");evidences=row.get("evidences")
   ok=textiness(query) and textiness(evidences)
   total["usable_query_and_evidence_fields"]+=int(ok)
   total["query_nonempty"]+=int(textiness(query));total["evidence_nonempty"]+=int(textiness(evidences))
   g["usable_query_and_evidence_fields"]+=int(ok)
 report={"run":"R79 QUITE train-only QE schema audit","status":"PASS_SCHEMA_FEASIBILITY" if align==8 and total["rows"]>=100 and total["usable_query_and_evidence_fields"]>=.95*max(1,total["rows"]) else "FAIL_SCHEMA_FEASIBILITY",
  "source_commit":COMMIT,"registered_commit":head,"runner_sha256":sha_file(Path(__file__).resolve()),"protocol_sha256":sha_file(repo/"research/R79_QUITE_TRAIN_QE_SCHEMA_AUDIT.md"),"metadata_git_blob_sha1":blob,"metadata_sha256":sha(meta),
  "groups_requested":sorted(FIT),"selected_subnetworks":len(selected),"aligned_subnetworks":align,"total_qe_records":total["rows"],"usable_query_and_evidence_fields":total["usable_query_and_evidence_fields"],"query_nonempty":total["query_nonempty"],"evidence_nonempty":total["evidence_nonempty"],
  "field_names_seen":dict(sorted(field_names.items())),"query_evidence_field_type_counts":dict(sorted(field_types.items())),"group_profiles":{g:dict(groups[g]) for g in sorted(FIT)},"source_file_sha256":dict(sorted(hashes.items())),"payload_bytes":bytes_read,
  "official_validation_or_test_requested":False,"HAILFINDER_requested":False,"WEP_or_additional_QE_requested":False,"reserved_DIABETES_HEPAR2_requested":False,"answer_values_or_ids_or_text_retained":False,"model_fit_or_prediction":False,
  "runtime":{"python":sys.version.split()[0],"platform":platform.platform()},"interpretation":"Field/schema feasibility only; no semantic alignment or parser accuracy claim."}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n");print(json.dumps(report,indent=2,sort_keys=True))
if __name__=="__main__":main()
