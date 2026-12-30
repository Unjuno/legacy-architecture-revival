#!/usr/bin/env python3
"""One R74 Task 2 object-location route on the already opened validation split."""
import argparse, hashlib, importlib.metadata, json, os, pickle, platform, resource, sys, tarfile, time
from pathlib import Path
os.environ.update({"OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","MKL_NUM_THREADS":"1","NUMEXPR_NUM_THREADS":"1"})
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from experiments.babi_task02.runtime import parse_validation_stories,lexical_extractor
from experiments.babi_task02.runtime_object import predict_story_item_query
from experiments.babi_task03_h1_h2_h3.representations import EventStudent,SpacyEventParser
ARCHIVE=ROOT/"data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz";ARCHIVE_SHA="0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898";MEMBER="tasks_1-20_v1-2/en-valid/qa2_valid.txt"
MODEL_ROOT=ROOT/"results/r40_babi_task03_h1_h2_h3_20261205_r1"
MODEL_SHA={4101:"8f9fca5ee733878bd32a78ceba2e2ae4448a43dcae73323a5299010003e30a79",4102:"0f7549b9c1fe07f0533e8b21e207e1973e626bfaba7a45b49312882ede1061e2",4103:"d063f92ec6bf16cd3cb0a987692f5a8fb73f9941d4a4e431d377010e04ee893c"}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--method",choices=("A","D","C"),required=True);ap.add_argument("--seed",type=int,choices=tuple(MODEL_SHA));ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();out=a.output if a.output.is_absolute() else ROOT/a.output
 if out.exists():raise SystemExit(f"preserve prior output: {out}")
 if (a.method=="C")!=(a.seed is not None):raise SystemExit("C requires a registered seed; A/D do not accept one")
 out.mkdir(parents=True);t0=time.perf_counter();raw_archive=ARCHIVE.read_bytes()
 if sha(raw_archive)!=ARCHIVE_SHA:raise SystemExit("source archive hash mismatch")
 with tarfile.open(ARCHIVE,"r:gz") as tf:
  member=tf.getmember(MEMBER);f=tf.extractfile(member);raw=f.read()
 stories,errors=parse_validation_stories(raw.decode("utf-8"))
 if errors or not stories or any(not s.queries for s in stories):raise SystemExit(f"invalid source parse: {len(errors)} errors")
 source_ready=time.perf_counter();model_bytes=0
 if a.method=="A":extractor=lexical_extractor;model_seconds=0.0
 elif a.method=="D":
  start=time.perf_counter();model=SpacyEventParser();model_seconds=time.perf_counter()-start;extractor=model.parse
 else:
  p=MODEL_ROOT/f"C_seed{a.seed}.pkl";b=p.read_bytes()
  if sha(b)!=MODEL_SHA[a.seed] or len(b)!=40445:raise SystemExit("frozen artifact identity mismatch")
  start=time.perf_counter();model=pickle.loads(b)
  if not isinstance(model,EventStudent) or not model._fitted:raise SystemExit("frozen checkpoint invalid")
  model_seconds=time.perf_counter()-start;model_bytes=len(b);extractor=model.parse
 init_done=time.perf_counter();rows=[];lat=[]
 for s in stories:
  for qi,q in enumerate(s.queries):
   start=time.perf_counter();pred,diag=predict_story_item_query(s,q,extractor);elapsed=(time.perf_counter()-start)*1000
   key=f"{s.story_id}\0{qi}\0{q.line_id}\0{q.text.casefold()}"
   rows.append({"row_id":hashlib.sha256(key.encode()).hexdigest(),"story_id":s.story_id,"query_index":qi,"line_id":q.line_id,"question":q.text,"gold":q.answer,"prediction":pred,"correct":pred==q.answer,**diag})
   lat.append({"story_id":s.story_id,"query_index":qi,"latency_ms":elapsed})
 (out/"predictions.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in rows));(out/"latency.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in lat))
 modules={x.split(".")[0] for x in sys.modules};report={"study_id":"R74","split":"development_validation","source_member":MEMBER,"source_member_bytes":member.size,"source_member_sha256":sha(raw),"method":a.method,"seed":a.seed,"queries":len(rows),"stories":len(stories),"accuracy":sum(x["correct"] for x in rows)/len(rows),"unparsed_facts":sum(x["facts_unparsed"] for x in rows),"query_parse_failures":sum(x["query_parse_failed"] for x in rows),"missing_item_states":sum(x["item_state_missing"] for x in rows),"model_artifact_bytes":model_bytes,"model_load_seconds":model_seconds,"source_load_seconds":source_ready-t0,"startup_seconds_after_imports":init_done-t0,"peak_rss_bytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,"imports":{"spacy":"spacy" in modules,"torch":"torch" in modules,"transformers":"transformers" in modules,"numpy":"numpy" in modules,"sklearn":"sklearn" in modules},"environment":{"python":sys.version,"platform":platform.platform(),"numpy":importlib.metadata.version("numpy"),"scikit_learn":importlib.metadata.version("scikit-learn"),"spacy":importlib.metadata.version("spacy") if "spacy" in modules else None,"spacy_model":importlib.metadata.version("en-core-web-sm") if "spacy" in modules else None,"logical_cpus":os.cpu_count(),"backend":"single-thread CPU"}}
 (out/"worker.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n");print(json.dumps({k:report[k] for k in ("method","seed","queries","accuracy","unparsed_facts","missing_item_states","peak_rss_bytes")},sort_keys=True))
if __name__=="__main__":main()
