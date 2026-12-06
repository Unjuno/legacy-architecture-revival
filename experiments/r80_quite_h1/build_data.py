#!/usr/bin/env python3
"""Build R80 fit plus development pairs; confirmation is intentionally unsupported."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,platform,re,subprocess,sys,urllib.request
from collections import Counter,defaultdict
from pathlib import Path

COMMIT="2d5197b867452da937ab9cd44091ec962da8a0b4"
ROOT=f"https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus"
META_BLOB="0d568d0e7d92151994e374c2ffc55a6e6d3de55d"
FIT={"ALARM","ASIA","CHILD","INSURANCE","MUNIN"}
DEV={"HAILFINDER"}
ALLOWED=FIT|DEV

def get(url):
 req=urllib.request.Request(url,headers={"User-Agent":"legacy-architecture-revival-r80-builder"})
 with urllib.request.urlopen(req,timeout=60) as r:
  if r.status!=200:raise RuntimeError(f"unexpected HTTP {r.status}")
  return r.read()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def file_sha(path):return sha(Path(path).read_bytes())
def strip_comments(block):
 return "\n".join(line for line in block.splitlines() if not line.lstrip().startswith("%" )).strip()
def blocks(raw):return raw.decode("utf-8").split("\n\n")
def source_input(kind,row):
 if kind=="premise":
  x=row.get("content")
  if not isinstance(x,str) or not x.strip():raise ValueError("premise content missing")
  return x.strip()
 q=row.get("query");ev=row.get("evidences")
 if not isinstance(q,str) or not q.strip() or not isinstance(ev,list) or not ev or any(not isinstance(v,str) or not v.strip() for v in ev):
  raise ValueError("QE input schema mismatch")
 return "EVIDENCE:\n"+"\n".join(v.strip() for v in ev)+"\nQUERY:\n"+q.strip()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--stage",choices=["development"],required=True);ap.add_argument("--registered-commit",required=True);ap.add_argument("--out",type=Path,required=True);a=ap.parse_args()
 repo=Path(__file__).resolve().parents[2]
 head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=repo,text=True).strip()
 dirty=subprocess.check_output(["git","status","--porcelain"],cwd=repo,text=True).strip()
 if head!=a.registered_commit or dirty:raise SystemExit("CLEAN_REGISTERED_COMMIT_REQUIRED")
 if a.out.exists() and any(a.out.iterdir()):raise SystemExit("REFUSE_NONEMPTY_OUTPUT")
 meta=get(f"{ROOT}/Metadata.csv");blob=hashlib.sha1(b"blob "+str(len(meta)).encode()+b"\0"+meta).hexdigest()
 if blob!=META_BLOB:raise RuntimeError("metadata Git blob mismatch")
 metadata=list(csv.DictReader(io.StringIO(meta.decode())))
 selected=[r for r in metadata if r["split"].strip().casefold()=="train" and r["network_name"].strip() in ALLOWED]
 if {r["network_name"].strip() for r in selected}!=ALLOWED:raise RuntimeError("R80 source-group allowlist mismatch")
 all_rows={"train":[],"development":[]};network_manifest={};source_hashes={};file_bytes=0
 for row in selected:
  group=row["network_name"].strip();filename=row["filename"].strip();part="train" if group in FIT else "development"
  jp=get(f"{ROOT}/data/{filename}.json");pp=get(f"{ROOT}/problog_data/premises/{filename}.pl");qp=get(f"{ROOT}/problog_data/evidence_query_pairs/{filename}.pl");file_bytes+=len(jp)+len(pp)+len(qp)
  source_hashes[f"{filename}.json"]=sha(jp);source_hashes[f"premises/{filename}.pl"]=sha(pp);source_hashes[f"qe/{filename}.pl"]=sha(qp)
  data=json.loads(jp.decode());prem=data.get("numeric_premises",[]);qes=data.get("evidence_query_pairs",[]);pb=blocks(pp);qb=blocks(qp)
  if len(prem)!=len(pb) or len(qes)!=len(qb):raise RuntimeError(f"source alignment mismatch for {filename}")
  sid=f"{group}:{filename}";profile={"group":group,"file":filename,"premise_records":len(prem),"premise_blocks":len(pb),"qe_records":len(qes),"qe_blocks":len(qb)}
  network_manifest[sid]=profile
  for kind,records,target_blocks in (("premise",prem,pb),("qe",qes,qb)):
   for i,(record,target_block) in enumerate(zip(records,target_blocks)):
    ex={"group":group,"subnetwork":filename,"split":part,"kind":kind,"record_index":i,"input":source_input(kind,record),"target":strip_comments(target_block)}
    if not ex["target"]:raise RuntimeError(f"empty target block {sid} {kind} {i}")
    if kind=="qe" and part=="development":
     ans=record.get("answer")
     if isinstance(ans,bool) or not isinstance(ans,(int,float)):raise RuntimeError("development QE answer schema mismatch")
     # R55 established that the negative sentinel corresponds to inconsistent evidence.
     ex["answer_status"]="undefined_posterior" if ans<0 else "numeric"
     if ans>=0:ex["answer"]=float(ans)
    all_rows[part].append(ex)
 out=a.out;out.mkdir(parents=True,exist_ok=False)
 for part,rows in all_rows.items():
  (out/f"{part}.jsonl").write_text("".join(json.dumps(x,sort_keys=True,ensure_ascii=False)+"\n" for x in rows))
 split_meta={}
 for part in all_rows:
  p=out/f"{part}.jsonl";split_meta[p.name]={"rows":len(all_rows[part]),"bytes":p.stat().st_size,"sha256":file_sha(p)}
 manifest={"study":"R80 QUITE pretrained representation H1","stage":"DEVELOPMENT_ONLY","source_commit":COMMIT,"metadata_git_blob_sha1":blob,"metadata_sha256":sha(meta),"registered_commit":head,
  "builder_sha256":file_sha(Path(__file__).resolve()),"runner_sha256":file_sha(repo/"experiments/r80_quite_h1/run_h1.py"),"verifier_sha256":file_sha(repo/"experiments/r80_quite_h1/verify_h1.py"),"protocol_sha256":file_sha(repo/"research/R80_QUITE_H1_PRETRAINED_PGM_PROTOCOL.md"),
  "fit_groups":sorted(FIT),"development_groups":sorted(DEV),"confirmation_created":False,"confirmation_scored":False,"official_test_requested":False,"subnetworks":network_manifest,"source_file_sha256":source_hashes,"payload_bytes":file_bytes,"splits":split_meta,
  "runtime":{"python":sys.version.split()[0],"platform":platform.platform()},"retained_source_rows":True,"license":"CC BY 4.0 per pinned official README; retain attribution"}
 (out/"data_manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
 print(json.dumps({"stage":manifest["stage"],"fit_pairs":len(all_rows["train"]),"development_pairs":len(all_rows["development"]),"confirmation_created":False,"status":"READY_FOR_FROZEN_RUNNER"},indent=2))
if __name__=="__main__":main()
