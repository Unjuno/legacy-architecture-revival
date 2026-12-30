#!/usr/bin/env python3
"""Run frozen A/D/C routes on R74's declared development validation split."""
import argparse,hashlib,json,os,platform,subprocess,sys,time
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];WORKER=ROOT/"scripts/run_r74_task02_worker.py";ROUTES=[("D",None),("C",4101),("A",None),("C",4102),("C",4103)];D_BYTES=15241693;DRAWS=10000;SEED=7302
def sha(b):return hashlib.sha256(b).hexdigest()
def jsonl(p):return [json.loads(x) for x in p.read_text().splitlines() if x]
def ci(x):return [float(v) for v in np.quantile(x,[.025,.975],method="linear")]
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();out=a.output if a.output.is_absolute() else ROOT/a.output
 if out.exists():raise SystemExit(f"preserve existing output: {out}")
 out.mkdir(parents=True);archive=ROOT/"data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz";raw=archive.read_bytes()
 import tarfile
 with tarfile.open(archive,"r:gz") as tf:m=tf.getmember("tasks_1-20_v1-2/en-valid/qa2_valid.txt");payload=tf.extractfile(m).read()
 ident={"archive_sha256":sha(raw),"member":m.name,"member_size":m.size,"member_sha256":sha(payload)};(out/"validation_source.json").write_text(json.dumps(ident,indent=2,sort_keys=True)+"\n")
 paths=[WORKER,ROOT/"scripts/run_r74_task02_validation.py",ROOT/"scripts/verify_r74_task02_validation.py",ROOT/"experiments/babi_task02/runtime.py",ROOT/"experiments/babi_task02/runtime_object.py",ROOT/"experiments/babi_task03_h1_h2_h3/core.py",ROOT/"experiments/babi_task03_h1_h2_h3/representations.py"]
 code={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths};results={};launches=[]
 for method,seed in ROUTES:
  label=method if seed is None else f"C_seed{seed}";dest=out/label;cmd=[sys.executable,str(WORKER),"--method",method,"--output",str(dest)]+([] if seed is None else ["--seed",str(seed)])
  env=os.environ.copy();env.update({"OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","MKL_NUM_THREADS":"1","NUMEXPR_NUM_THREADS":"1"});t=time.perf_counter();p=subprocess.run(cmd,cwd=ROOT,env=env,text=True,capture_output=True);wall=time.perf_counter()-t
  launches.append({"label":label,"command":cmd,"returncode":p.returncode,"wall_seconds":wall,"stdout":p.stdout,"stderr":p.stderr})
  if p.returncode:
   (out/"launches.json").write_text(json.dumps(launches,indent=2,sort_keys=True)+"\n");raise SystemExit(f"route failed; preserved at {out}: {label}")
  results[label]={"wall":wall,"worker":json.loads((dest/"worker.json").read_text()),"pred":jsonl(dest/"predictions.jsonl"),"lat":jsonl(dest/"latency.jsonl")}
 (out/"launches.json").write_text(json.dumps(launches,indent=2,sort_keys=True)+"\n")
 (out/"run_manifest.json").write_text(json.dumps({"study_id":"R74","split":"development_validation","validation_is_independent_confirmation":False,"routes":[k for k in results],"source":ident,"code_sha256":code,"model_sha256":{str(s):sha((ROOT/f"results/r40_babi_task03_h1_h2_h3_20261205_r1/C_seed{s}.pkl").read_bytes()) for s in (4101,4102,4103)},"bootstrap_draws":DRAWS,"bootstrap_seed":SEED,"hardware":{"platform":platform.platform(),"python":sys.version,"logical_cpus":os.cpu_count()},"test_payload_accessed":False,"task2_train_payload_accessed":False},indent=2,sort_keys=True)+"\n")
 ids={k:{(x["story_id"],x["query_index"]):x for x in v["pred"]} for k,v in results.items()};stories=sorted({x["story_id"] for x in results["D"]["pred"]});rng=np.random.default_rng(SEED);ix=rng.integers(0,len(stories),size=(DRAWS,len(stories)))
 metrics={}
 for label,v in results.items():
  lat=[x["latency_ms"] for x in v["lat"]];w=v["worker"];metrics[label]={"queries":len(v["pred"]),"stories":len({x["story_id"] for x in v["pred"]}),"accuracy":float(np.mean([x["correct"] for x in v["pred"]])),"unparsed_facts":w["unparsed_facts"],"query_parse_failures":w["query_parse_failures"],"missing_item_states":w["missing_item_states"],"latency_ms":{"p50":float(np.percentile(lat,50)),"p95":float(np.percentile(lat,95))},"mean_query_latency_ms":float(np.mean(lat)),"startup_worker_seconds":v["wall"],"model_bytes":w["model_artifact_bytes"],"peak_rss_bytes":w["peak_rss_bytes"],"imports":w["imports"]}
 story_acc={k:{s:float(np.mean([x["correct"] for x in v["pred"] if x["story_id"]==s])) for s in stories} for k,v in results.items()};story_lat={k:{s:float(np.mean([x["latency_ms"] for x in v["lat"] if x["story_id"]==s])) for s in stories} for k,v in results.items()}
 h1draw=np.mean(np.array([np.mean([story_acc[f"C_seed{s}"][sid]-story_acc["A"][sid] for s in (4101,4102,4103)]) for sid in stories])[ix],axis=1);delta=metrics["C_seed4101"]["accuracy"] # placeholder to keep calculations below explicit
 h1point=float(np.mean([metrics[f"C_seed{s}"]["accuracy"] for s in (4101,4102,4103)])-metrics["A"]["accuracy"]);h1ci=ci(h1draw)
 h2={}
 for seed in (4101,4102,4103):
  lab=f"C_seed{seed}";loss=np.array([story_acc["D"][s]-story_acc[lab][s] for s in stories]);speed=np.array([story_lat["D"][s] for s in stories])/np.array([story_lat[lab][s] for s in stories]);ld=loss[ix].mean(axis=1);sd=np.array([np.mean(np.array([story_lat["D"][s] for s in stories])[j])/np.mean(np.array([story_lat[lab][s] for s in stories])[j]) for j in ix]);h2[lab]={"D_minus_C_loss_pp":100*(metrics["D"]["accuracy"]-metrics[lab]["accuracy"]),"quality_loss_ci95_pp":[100*x for x in ci(ld)],"D_over_C_mean_query_latency_ratio":float(metrics["D"]["mean_query_latency_ms"]/metrics[lab]["mean_query_latency_ms"]),"speed_ratio_ci95":ci(sd),"startup_worker_ratio":metrics["D"]["startup_worker_seconds"]/metrics[lab]["startup_worker_seconds"],"C_model_bytes":metrics[lab]["model_bytes"],"D_model_bytes":D_BYTES,"C_peak_rss_bytes":metrics[lab]["peak_rss_bytes"],"D_peak_rss_bytes":metrics["D"]["peak_rss_bytes"],"C_attention_free":not any(metrics[lab]["imports"][k] for k in ("spacy","torch","transformers"))}
 teacher=metrics["D"]["accuracy"]>=.95;h1pass=teacher and metrics["A"]["accuracy"]<.995 and 100*h1point>=5 and 100*h1ci[0]>0;h2pass=teacher and all(v["quality_loss_ci95_pp"][1]<=1 and v["speed_ratio_ci95"][0]>=2 and v["startup_worker_ratio"]>=2 and v["C_model_bytes"]<=D_BYTES and v["C_peak_rss_bytes"]<=v["D_peak_rss_bytes"] and v["C_attention_free"] for v in h2.values())
 report={"study_id":"R74","split":"development_validation","status":"DEVELOPMENT_GATE_PASS" if h2pass else "NOT_RUN_VALIDATION_GATE","teacher_accuracy_gate":teacher,"H1":{"mean_C_minus_A_pp":100*h1point,"paired_story_bootstrap_ci95_pp":[100*x for x in h1ci],"A_accuracy":metrics["A"]["accuracy"],"C_mean_accuracy":float(np.mean([metrics[f"C_seed{s}"]["accuracy"] for s in (4101,4102,4103)])),"candidate_gate_pass":h1pass,"status":"READY_FOR_TEST_CANDIDATE" if h1pass else ("NOT_INFORMATIVE_CEILING" if metrics["A"]["accuracy"]>=.995 else "NOT_RUN_VALIDATION_GATE")},"H2":{"per_seed":h2,"candidate_gate_pass":h2pass,"status":"READY_FOR_TEST_CANDIDATE" if h2pass else "NOT_RUN_VALIDATION_GATE"},"H3":"NOT_RUN","routes":metrics,"bootstrap":{"draws":DRAWS,"seed":SEED,"cluster":"story_id","interval":"paired percentile 95%"},"data_status":"already opened under R73; development evidence only, not independent confirmation","limits":["not test or independent confirmation","within synthetic bAbI task only","one CPU host; energy not measured"]}
 (out/"analysis.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n");(out/"bootstrap_draws.jsonl").write_text("".join(json.dumps({"seed":"H1_mean","draw":i,"C_minus_A":float(x)},sort_keys=True)+"\n" for i,x in enumerate(h1draw))+"".join(json.dumps({"seed":k,"draw":i,"quality_loss_pp":float(loss),"speed_ratio":float(speed)},sort_keys=True)+"\n" for k,v in h2.items() for i,(loss,speed) in enumerate(zip(np.array([story_acc['D'][s]-story_acc[k][s] for s in stories])[ix].mean(axis=1)*100,[np.mean(np.array([story_lat['D'][s] for s in stories])[j])/np.mean(np.array([story_lat[k][s] for s in stories])[j]) for j in ix],strict=True))))
 sums=[]
 for p in sorted(x for x in out.rglob("*") if x.is_file() and x.name not in {"SHA256SUMS","independent_verification.json","independent_verification_r2.json"}):sums.append(f"{sha(p.read_bytes())}  {p.relative_to(ROOT).as_posix()}")
 (out/"SHA256SUMS").write_text("\n".join(sums)+"\n");print(json.dumps({"study_id":"R74","status":report["status"],"H1":report["H1"]["status"],"H2":report["H2"]["status"],"accuracy":{k:v["accuracy"] for k,v in metrics.items()},"stories":len(stories)},sort_keys=True))
if __name__=="__main__":main()
