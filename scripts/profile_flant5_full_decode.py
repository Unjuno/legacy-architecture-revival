#!/usr/bin/env python3
"""Resource-only forced-output-length probe for pinned FLAN-T5-small."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MODEL="google/flan-t5-small"
REVISION="0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"
META=ROOT/"results/controlled_property_inheritance_preflight_20261208_r1/preflight_manifest.json"
ATTEMPT002=ROOT/"results/controlled_property_inheritance_scale_budget_20261208_attempt002/scale_budget_profile.json"
DIRECT="Facts:\n{facts}\nQuestions:\n{questions}\nReturn exactly {q} exact value tokens, one per line, in question order. Return no other text."
EXTRACT="Extract every fact as exactly one line: relation|subject|object. Allowed relations are instance_of and has_property. Preserve every entity/category/value token exactly and output no other text.\nFacts:\n{facts}\nTriples:\n"

def sha_file(path:Path)->str:
 h=hashlib.sha256()
 with path.open("rb") as f:
  for block in iter(lambda:f.read(1<<20),b""):h.update(block)
 return h.hexdigest()

def run(model_dir:Path,threads:int)->dict:
 import numpy as np
 import torch
 from transformers import AutoModelForSeq2SeqLM,AutoTokenizer
 from generate_controlled_property_inheritance import build_world
 torch.set_num_threads(threads);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True,warn_only=True)
 meta=json.loads(META.read_text())["models"][MODEL]; expected=meta["files"]["model.safetensors"]["lfs_sha256"]
 weight=model_dir/"model.safetensors";got=sha_file(weight)
 if got!=expected:raise RuntimeError("pinned FLAN weight hash mismatch")
 tokenizer=AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
 model=AutoModelForSeq2SeqLM.from_pretrained(model_dir,local_files_only=True,use_safetensors=True,trust_remote_code=False).to("cpu").eval()
 lines=[]
 for s in range(64):
  for o in range(32):lines.append(f"instance_of|entity_{s:02d}|category_{o:02d}\n")
 for s in range(32):
  for o in range(32):lines.append(f"has_property|category_{s:02d}|value_{o:02d}\n")
 line_tokens=[len(tokenizer.encode(x,add_special_tokens=False)) for x in lines]
 answer_tokens=[len(tokenizer.encode(f"value_{i:02d}",add_special_tokens=False)) for i in range(32)]
 if max(line_tokens)!=17 or max(answer_tokens)>4:raise RuntimeError("tokenized format bound changed; stop before profiling")
 world=build_world(seed=11,partition="train",entity_count=16,world_index=0);facts=world["inputs"]["story"];qs=[q["text"] for q in world["inputs"]["questions"]]
 profiles={}
 for q in (1,4,16):
  qblock="\n".join(f"{i+1}. {qs[i]}" for i in range(q));prompt=DIRECT.format(facts="\n".join(facts),questions=qblock,q=q)
  inputs=tokenizer(prompt,return_tensors="pt",truncation=True,max_length=2048);cap=8*q
  def generate():
   with torch.inference_mode():ids=model.generate(**inputs,min_new_tokens=cap,max_new_tokens=cap,do_sample=False,num_beams=1,use_cache=True)
   return int(ids.shape[-1]-1),hashlib.sha256(ids.contiguous().numpy().tobytes()).hexdigest()
  count,digest=generate();wall=[];cpu=[]
  for _ in range(10):
   t=time.perf_counter();c=time.process_time();count,digest=generate();wall.append(time.perf_counter()-t);cpu.append(time.process_time()-c)
  profiles[f"direct_q{q}"]={"input_tokens":int(inputs["input_ids"].numel()),"question_count":q,"min_new_tokens":cap,"max_new_tokens":cap,"observed_output_tokens":count,"output_token_ids_sha256":digest,"timed_repetitions":10,"wall_seconds":wall,"process_cpu_seconds":cpu,"median_wall_seconds":statistics.median(wall),"median_process_cpu_seconds":statistics.median(cpu),"p95_process_cpu_seconds_empirical":float(np.percentile(cpu,95))}
 prompt=EXTRACT.format(facts="\n".join(facts));inputs=tokenizer(prompt,return_tensors="pt",truncation=True,max_length=2048);cap=24*max(line_tokens)
 def generate_extract():
  with torch.inference_mode():ids=model.generate(**inputs,min_new_tokens=cap,max_new_tokens=cap,do_sample=False,num_beams=1,use_cache=True)
  return int(ids.shape[-1]-1),hashlib.sha256(ids.contiguous().numpy().tobytes()).hexdigest()
 count,digest=generate_extract();wall=[];cpu=[]
 for _ in range(10):
  t=time.perf_counter();c=time.process_time();count,digest=generate_extract();wall.append(time.perf_counter()-t);cpu.append(time.process_time()-c)
 profiles["extract_24_records"]={"input_tokens":int(inputs["input_ids"].numel()),"fact_sentences":len(facts),"max_tokens_per_record":max(line_tokens),"min_new_tokens":cap,"max_new_tokens":cap,"observed_output_tokens":count,"output_token_ids_sha256":digest,"timed_repetitions":10,"wall_seconds":wall,"process_cpu_seconds":cpu,"median_wall_seconds":statistics.median(wall),"median_process_cpu_seconds":statistics.median(cpu),"p95_process_cpu_seconds_empirical":float(np.percentile(cpu,95))}
 return {"model_id":MODEL,"revision":REVISION,"weight_bytes":weight.stat().st_size,"weight_sha256":got,"tokenizer_max_record_tokens":max(line_tokens),"tokenizer_max_value_tokens":max(answer_tokens),"record_forms_checked":len(lines),"output_text_retained":False,"token_counts_and_digests_only":True,"torch":torch.__version__,"transformers":__import__("transformers").__version__,"numpy":np.__version__,"threads":torch.get_num_threads(),"profiles":profiles,"peak_rss_kib":int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)}

def main()->int:
 ap=argparse.ArgumentParser();ap.add_argument("--report",type=Path,required=True);ap.add_argument("--threads",type=int,default=5);a=ap.parse_args()
 if a.report.exists():ap.error(f"refusing to overwrite {a.report}")
 from huggingface_hub import snapshot_download
 m=json.loads(META.read_text());entry=m["models"][MODEL]
 model_dir=Path(snapshot_download(repo_id=MODEL,revision=REVISION,allow_patterns=["model.safetensors","config.json","generation_config.json","tokenizer.json","tokenizer_config.json","special_tokens_map.json","spiece.model"],max_workers=4))
 start=time.perf_counter();cpu=time.process_time();profile=run(model_dir,a.threads)
 baseline=json.loads(ATTEMPT002.read_text());p=baseline["projection"]
 non_t5=sum(p[k] for k in ("h1_encoder_train_5seeds_one_cached_pass_cpu_seconds","h1_encoder_development_5seeds_cpu_seconds","h1_encoder_confirmation_5seeds_cpu_seconds","h1_synthetic_head_fit_5seeds_cpu_seconds","h3_synthetic_mlp_fit_5seeds_cpu_seconds"))
 direct=sum(350*profile["profiles"][f"direct_q{q}"]["median_process_cpu_seconds"] for q in (1,4,16))
 extract=350*profile["profiles"]["extract_24_records"]["median_process_cpu_seconds"]
 subtotal=non_t5+direct+extract;adjusted=subtotal*1.5
 decision="NOT_RUN_BUDGET_EXCEEDED_LOWER_BOUND" if adjusted>21600 else "UNCERTAIN_UNMEASURED_PATHS"
 report={"study_id":"controlled_property_inheritance_001","amendment":"research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_004.md","scope":"forced-max decode resource probe only; no answer/extraction text inspected","host":{"platform":platform.platform(),"python":platform.python_version(),"threads":a.threads},"data_boundary":{"registered_data_generated":False,"registered_labels_read":False,"task_accuracy_scored":False,"output_text_retained":False,"H1":"NOT_RUN","H2":"NOT_RUN","H3":"NOT_RUN"},"profile":profile,"projection":{"basis":"forced-full CPU decode medians × 350 KB samples per Q/extraction + attempt002 measured H1/H3 components","h1_h3_non_t5_component_cpu_seconds":non_t5,"h2_direct_calls_per_q":350,"h2_direct_cpu_seconds":direct,"h2_extraction_calls":350,"h2_extraction_cpu_seconds":extract,"measured_subtotal_cpu_seconds":subtotal,"measured_subtotal_with_1_5x_margin_cpu_seconds":adjusted,"unmeasured_paths":["generation and independent audit at full counts","H1 finite-parser/marker/decoder and complete query inference","H2 graph validation/build and marker serving","H3 marker executor and all-Q MLP inference","independent result replay and bootstrap"],"budget_decision":decision},"resources":{"total_wall_seconds":time.perf_counter()-start,"parent_process_cpu_seconds":time.process_time()-cpu,"parent_peak_rss_kib":int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)}}
 report["status"]=decision;a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print(json.dumps({"status":report["status"],"report":str(a.report),"projection":report["projection"]},sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
