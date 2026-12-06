#!/usr/bin/env python3
"""Independent source, prediction, bootstrap, threshold and archive audit for R74."""
import argparse,collections,hashlib,json,pickle,re,sys,tarfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));ARCHIVE=ROOT/"data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz";ARCHIVE_SHA="0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898";MEMBER="tasks_1-20_v1-2/en-valid/qa2_valid.txt";MODEL_ROOT=ROOT/"results/r40_babi_task03_h1_h2_h3_20261205_r1";MODEL_SHA={4101:"8f9fca5ee733878bd32a78ceba2e2ae4448a43dcae73323a5299010003e30a79",4102:"0f7549b9c1fe07f0533e8b21e207e1973e626bfaba7a45b49312882ede1061e2",4103:"d063f92ec6bf16cd3cb0a987692f5a8fb73f9941d4a4e431d377010e04ee893c"};D_BYTES=15241693;SEED=7302;DRAWS=10000
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):
 s=re.sub(r"\s+"," ",s.strip().rstrip(".,?!")).casefold()
 return s.split(" ",1)[1] if s.startswith(("the ","a ","an ")) else s
def parse(raw):
 out=[];cur=None;sid=-1;errors=[]
 for ln,line in enumerate(raw.decode().splitlines(),1):
  if not line.strip():continue
  m=re.match(r"^(\d+) (.*)$",line)
  if not m:errors.append((ln,"line"));continue
  lid,body=int(m.group(1)),m.group(2)
  if lid==1:
   if cur is not None:out.append(cur)
   sid+=1;cur={"story_id":sid,"facts":[],"queries":[]}
  if cur is None:errors.append((ln,"story"));continue
  f=body.split("\t")
  if len(f)==1:cur["facts"].append((lid,f[0].strip()))
  elif len(f)==3:
   try:sup=[int(x) for x in f[2].split()]
   except ValueError:sup=[];errors.append((ln,"support"))
   cur["queries"].append({"line_id":lid,"question":f[0].strip(),"answer":norm(f[1]),"support_ids":sup})
  else:errors.append((ln,"fields"))
 if cur is not None:out.append(cur)
 return out,errors
def get_extractor(method,seed):
 if method=="A":from experiments.babi_task03_h1_h2_h3.core import lexical_event;return lexical_event
 if method=="D":from experiments.babi_task03_h1_h2_h3.representations import SpacyEventParser;return SpacyEventParser().parse
 from experiments.babi_task03_h1_h2_h3.representations import EventStudent
 b=(MODEL_ROOT/f"C_seed{seed}.pkl").read_bytes()
 if sha(b)!=MODEL_SHA[seed]:raise ValueError("checkpoint hash")
 obj=pickle.loads(b)
 if not isinstance(obj,EventStudent) or not obj._fitted:raise ValueError("checkpoint type")
 return obj.parse
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);ap.add_argument("--verification-name",default="independent_verification.json");a=ap.parse_args();out=a.output if a.output.is_absolute() else ROOT/a.output;dest=out/a.verification_name
 if dest.exists():raise SystemExit("preserve prior verifier result")
 from experiments.babi_task02.runtime import Fact,Query,Story
 from experiments.babi_task02.runtime_object import predict_story_item_query
 errors=[];archive=ARCHIVE.read_bytes()
 if sha(archive)!=ARCHIVE_SHA:errors.append("archive_hash")
 with tarfile.open(ARCHIVE,"r:gz") as tf:
  f=tf.extractfile(MEMBER);vraw=f.read();tm=tf.getmember("tasks_1-20_v1-2/en-valid/qa2_test.txt")
 if tm.size<=0:errors.append("test_metadata")
 source={"archive_sha256":sha(archive),"member":MEMBER,"member_size":len(vraw),"member_sha256":sha(vraw)}
 if json.loads((out/"validation_source.json").read_text())!=source:errors.append("source_identity")
 stories,parse_errors=parse(vraw)
 if parse_errors:errors.append("source_parse")
 manifest=json.loads((out/"run_manifest.json").read_text())
 if manifest.get("source")!=source or manifest.get("test_payload_accessed") is not False or manifest.get("task2_train_payload_accessed") is not False or manifest.get("validation_is_independent_confirmation") is not False:errors.append("manifest_data_boundary")
 for rel,h in manifest.get("code_sha256",{}).items():
  if sha((ROOT/rel).read_bytes())!=h:errors.append("code_hash:"+rel)
 entries={}
 audit_outputs={"independent_verification.json","independent_verification_r2.json","independent_verification_r3.json"}
 for line in (out/"SHA256SUMS").read_text().splitlines():
  h,rel=line.split("  ",1);p=(ROOT/rel).resolve()
  try:p.relative_to(out.resolve())
  except ValueError:errors.append("checksum_escape");continue
  if not p.is_file() or sha(p.read_bytes())!=h:errors.append("checksum:"+rel)
  entries[rel]=h
 expected={p.relative_to(ROOT).as_posix() for p in out.rglob("*") if p.is_file() and p.name not in ({"SHA256SUMS"}|audit_outputs)}
 if set(entries)!=expected:errors.append("checksum_coverage")
 labels=("A","D","C_seed4101","C_seed4102","C_seed4103");preds={};lats={};workers={}
 for label in labels:
  folder=out/label;workers[label]=json.loads((folder/"worker.json").read_text());preds[label]=[json.loads(x) for x in (folder/"predictions.jsonl").read_text().splitlines() if x];lats[label]=[json.loads(x) for x in (folder/"latency.jsonl").read_text().splitlines() if x];method="C" if label.startswith("C_") else label;seed=int(label.split("seed")[1]) if label.startswith("C_") else None;ex=get_extractor(method,seed);expected_rows=[];expected_keys=set()
  for s in stories:
   ss=Story(s["story_id"],[Fact(l,t) for l,t in s["facts"]],[])
   for qi,q in enumerate(s["queries"]):
    qq=Query(q["line_id"],q["question"],q["answer"],tuple(q["support_ids"]));pred,diag=predict_story_item_query(ss,qq,ex);key=f"{s['story_id']}\0{qi}\0{q['line_id']}\0{q['question'].casefold()}"
    expected_rows.append({"row_id":hashlib.sha256(key.encode()).hexdigest(),"story_id":s["story_id"],"query_index":qi,"line_id":q["line_id"],"question":q["question"],"gold":q["answer"],"prediction":pred,"correct":pred==q["answer"],**diag});expected_keys.add((s["story_id"],qi))
  if preds[label]!=expected_rows:errors.append("replay:"+label)
  if {(r["story_id"],r["query_index"]) for r in lats[label]}!=expected_keys:errors.append("latency_coverage:"+label)
  if workers[label]["queries"]!=len(expected_rows) or workers[label]["stories"]!=len(stories):errors.append("worker_coverage:"+label)
 maps={k:{(x["story_id"],x["query_index"]):x for x in v} for k,v in preds.items()};story_ids=sorted({r["story_id"] for r in preds["D"]});rng=np.random.default_rng(SEED);ix=rng.integers(0,len(story_ids),size=(DRAWS,len(story_ids)));analysis=json.loads((out/"analysis.json").read_text());metric={k:float(np.mean([x["correct"] for x in v])) for k,v in preds.items()}
 for k in labels:
  if set(maps[k])!=set(maps["D"]):errors.append("row_identity:"+k)
  if abs(metric[k]-analysis["routes"][k]["accuracy"])>1e-12:errors.append("accuracy:"+k)
 storyacc={k:{s:float(np.mean([r["correct"] for r in v if r["story_id"]==s])) for s in story_ids} for k,v in preds.items()};storylat={k:{s:float(np.mean([r["latency_ms"] for r in lats[k] if r["story_id"]==s])) for s in story_ids} for k in labels};drawfile=[json.loads(x) for x in (out/"bootstrap_draws.jsonl").read_text().splitlines() if x]
 h1d=np.mean(np.array([np.mean([storyacc[f"C_seed{z}"][s]-storyacc["A"][s] for z in (4101,4102,4103)]) for s in story_ids])[ix],axis=1);h1ci=np.quantile(h1d,[.025,.975],method="linear")
 expected_h1=100*(np.mean([metric[f"C_seed{z}"] for z in (4101,4102,4103)])-metric["A"])
 if abs(analysis["H1"]["mean_C_minus_A_pp"]-expected_h1)>1e-10 or not np.allclose(analysis["H1"]["paired_story_bootstrap_ci95_pp"],100*h1ci,atol=1e-10):errors.append("H1_analysis")
 h1saved=np.array([r["C_minus_A"] for r in drawfile if r["seed"]=="H1_mean"])
 if not np.array_equal(h1saved,h1d):errors.append("H1_draws")
 h2pass=metric["D"]>=.95
 for seed in (4101,4102,4103):
  k=f"C_seed{seed}";loss=np.array([storyacc["D"][s]-storyacc[k][s] for s in story_ids]);speed=np.array([storylat["D"][s] for s in story_ids]);cspeed=np.array([storylat[k][s] for s in story_ids]);ld=loss[ix].mean(axis=1);sd=speed[ix].mean(axis=1)/cspeed[ix].mean(axis=1);d=analysis["H2"]["per_seed"][k]
  if not np.allclose(d["quality_loss_ci95_pp"],100*np.quantile(ld,[.025,.975],method="linear"),atol=1e-10) or not np.allclose(d["speed_ratio_ci95"],np.quantile(sd,[.025,.975],method="linear"),atol=1e-12):errors.append("H2_ci:"+k)
  saved=[x for x in drawfile if x["seed"]==k]
  if len(saved)!=DRAWS or not np.array_equal(np.array([x["quality_loss_pp"] for x in saved]),100*ld) or not np.array_equal(np.array([x["speed_ratio"] for x in saved]),sd):errors.append("H2_draws:"+k)
  wall={x["label"]:x["wall_seconds"] for x in json.loads((out/"launches.json").read_text())}
  if abs(wall["D"]/wall[k]-d["startup_worker_ratio"])>1e-10:errors.append("startup_ratio:"+k)
  h2pass &= np.quantile(ld,.975,method="linear")<=.01 and np.quantile(sd,.025,method="linear")>=2 and d["startup_worker_ratio"]>=2 and workers[k]["model_artifact_bytes"]<=D_BYTES and workers[k]["peak_rss_bytes"]<=workers["D"]["peak_rss_bytes"] and not any(workers[k]["imports"].get(x,False) for x in ("spacy","torch","transformers"))
 h1pass=metric["D"]>=.95 and metric["A"]<.995 and expected_h1>=5 and 100*h1ci[0]>0
 if (analysis["H1"]["status"]=="READY_FOR_TEST_CANDIDATE")!=h1pass:errors.append("H1_gate")
 if (analysis["H2"]["status"]=="READY_FOR_TEST_CANDIDATE")!=h2pass:errors.append("H2_gate")
 if analysis["status"]!=("DEVELOPMENT_GATE_PASS" if h2pass else "NOT_RUN_VALIDATION_GATE"):errors.append("overall_gate")
 result={"study_id":"R74","status":"PASS" if not errors else "FAIL","errors":errors,"validation_stories":len(stories),"validation_queries":sum(len(x["queries"]) for x in stories),"routes_replayed":len(labels),"H1_candidate_ready":bool(h1pass),"H2_candidate_ready":bool(h2pass),"test_payload_opened":False,"task2_train_payload_opened":False,"validation_independent_confirmation":False}
 dest.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n");print(json.dumps({"study_id":"R74","verification":result["status"],"errors":len(errors),"stories":len(stories),"queries":result["validation_queries"],"H1_ready":bool(h1pass),"H2_ready":bool(h2pass)},sort_keys=True))
 if errors:raise SystemExit(1)
if __name__=="__main__":main()
