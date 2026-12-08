#!/usr/bin/env python3
"""Data-free scale/profile gate for controlled property-inheritance study 001."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import resource
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "results/controlled_property_inheritance_preflight_20261208_r1/preflight_manifest.json"
MINILM = "sentence-transformers/all-MiniLM-L6-v2"
FLAN = "google/flan-t5-small"
REVISIONS = {"minilm": "1110a243fdf4706b3f48f1d95db1a4f5529b4d41", "flan": "0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"}
MODEL_IDS = {"minilm": MINILM, "flan": FLAN}
DIRECT = "Facts:\n{facts}\nQuestions:\n{questions}\nReturn exactly {q} exact value tokens, one per line, in question order. Return no other text."
EXTRACT = "Extract every fact as exactly one line: relation|subject|object. Allowed relations are instance_of and has_property. Preserve every entity/category/value token exactly and output no other text.\nFacts:\n{facts}\nTriples:\n"


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def world(entity_count: int) -> dict:
    from generate_controlled_property_inheritance import build_world
    return build_world(seed=11, partition="train", entity_count=entity_count, world_index=0)


def worker(key: str, model_dir: Path, threads: int) -> dict:
    import numpy as np
    import torch
    from transformers import AutoModel, AutoModelForSeq2SeqLM, AutoTokenizer

    torch.set_num_threads(threads)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True, warn_only=True)
    expected = json.loads(META.read_text())["models"][MODEL_IDS[key]]["files"]["model.safetensors"]["lfs_sha256"]
    weight = model_dir / "model.safetensors"
    got = sha_file(weight)
    if got != expected:
        raise RuntimeError(f"weight sha mismatch: {got} != {expected}")
    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, trust_remote_code=False)
    cls = AutoModel if key == "minilm" else AutoModelForSeq2SeqLM
    model = cls.from_pretrained(model_dir, local_files_only=True, use_safetensors=True, trust_remote_code=False).to("cpu").eval()
    profiles: dict = {}
    if key == "minilm":
        for n in (16, 64):
            w = world(n)
            facts = w["inputs"]["story"]
            unpadded=tokenizer(facts,padding=False,truncation=True,max_length=64)["input_ids"]
            lengths=[len(x) for x in unpadded]
            local = {}
            for batch_size in (1, 16, 64, len(facts), 256):
                texts = [facts[i % len(facts)] for i in range(batch_size)]
                batch = tokenizer(texts, padding=True, truncation=True, max_length=64, return_tensors="pt", return_offsets_mapping=True)
                batch.pop("offset_mapping")
                def forward():
                    with torch.inference_mode():
                        out = model(**batch).last_hidden_state
                    return hashlib.sha256(out.contiguous().numpy().tobytes()).hexdigest(), int(out.numel())
                h, values = forward()
                ts=[]; cs=[]
                for _ in range(5):
                    t=time.perf_counter(); c=time.process_time(); h, values=forward(); ts.append(time.perf_counter()-t); cs.append(time.process_time()-c)
                local[str(batch_size)]={"fact_sentences":batch_size,"input_tokens":int(batch["input_ids"].numel()),"output_values":values,"output_sha256":h,"warmups":1,"timed_repetitions":5,"seconds":ts,"median_seconds":statistics.median(ts),"p95_seconds_empirical":float(np.percentile(ts,95)),"process_cpu_seconds":cs,"median_process_cpu_seconds":statistics.median(cs)}
            profiles[str(n)]={"token_lengths":{"fact_sentences":len(lengths),"mean_tokens_per_fact":statistics.mean(lengths),"max_tokens_per_fact":max(lengths)},"batch_profiles":local}
        # Optimizer cost only: random synthetic token states/labels, no task data or accuracy.
        torch.set_num_threads(1)
        lengths = tokenizer(world(64)["inputs"]["story"], padding=False, truncation=True, max_length=64)["input_ids"]
        seq_len = max(len(x) for x in lengths)
        fit_rows = 120_000  # 2,000 train worlds/seed × 24/96 facts balanced by scale.
        fit_reports=[]
        fit_start=time.perf_counter(); fit_cpu_start=time.process_time()
        for fit_seed in (11,22,33,44,55):
            torch.manual_seed(fit_seed)
            head=torch.nn.Linear(384,7)
            opt=torch.optim.AdamW(head.parameters(),lr=1e-3,weight_decay=0.01)
            losses=[]
            nsteps=0
            for epoch in range(3):
                for offset in range(0,fit_rows,256):
                    rows=min(256,fit_rows-offset)
                    x=torch.randn(rows,seq_len,384)
                    y=torch.randint(0,7,(rows,seq_len))
                    opt.zero_grad(set_to_none=True)
                    logits=head(x)
                    loss=torch.nn.functional.cross_entropy(logits.reshape(-1,7),y.reshape(-1))
                    loss.backward(); opt.step(); nsteps+=1
                    if offset==0: losses.append(float(loss.detach()))
            fit_reports.append({"seed":fit_seed,"rows_per_seed":fit_rows,"epochs":3,"batch_size":256,"sequence_length":seq_len,"optimizer_steps":nsteps,"first_batch_losses_discarded":len(losses)})
            del head,opt
        profiles["synthetic_head_fit"]={"status":"COMPLETED_NO_ACCURACY","seeds":fit_reports,"total_rows_across_seeds":fit_rows*5,"total_optimizer_steps":sum(x["optimizer_steps"] for x in fit_reports),"wall_seconds":time.perf_counter()-fit_start,"process_cpu_seconds":time.process_time()-fit_cpu_start,"threads":torch.get_num_threads(),"feature_dtype":"float32","features_and_labels":"generated in memory; random synthetic values only; no target labels or predictions inspected"}
        mlp_start=time.perf_counter(); mlp_cpu_start=time.process_time(); mlp_reports=[]
        for fit_seed in (11,22,33,44,55):
            torch.manual_seed(fit_seed)
            one_seed={"seed":fit_seed,"scales":{}}
            for n,c,v,rows_total in ((16,8,8,16_000),(64,32,32,64_000)):
                in_dim=n*c+c*v+n
                net=torch.nn.Sequential(torch.nn.Linear(in_dim,128),torch.nn.ReLU(),torch.nn.Linear(128,v))
                opt=torch.optim.AdamW(net.parameters(),lr=1e-3,weight_decay=0.01)
                steps=0
                for epoch in range(20):
                    for offset in range(0,rows_total,512):
                        rows=min(512,rows_total-offset)
                        x=torch.randint(0,2,(rows,in_dim),dtype=torch.float32)
                        y=torch.randint(0,v,(rows,))
                        opt.zero_grad(set_to_none=True); loss=torch.nn.functional.cross_entropy(net(x),y); loss.backward(); opt.step(); steps+=1
                one_seed["scales"][str(n)]={"input_dim":in_dim,"output_dim":v,"queries_per_seed":rows_total,"epochs":20,"batch_size":512,"optimizer_steps":steps}
                del net,opt
            mlp_reports.append(one_seed)
        profiles["h3_mlp_fit"]={"status":"COMPLETED_NO_ACCURACY","seeds":mlp_reports,"total_wall_seconds":time.perf_counter()-mlp_start,"total_process_cpu_seconds":time.process_time()-mlp_cpu_start,"threads":torch.get_num_threads(),"feature_dtype":"float32","features_and_labels":"generated in memory; random synthetic graph/query features and classes; no task labels or predictions inspected"}
    else:
        w=world(16); facts=w["inputs"]["story"]; questions=[q["text"] for q in w["inputs"]["questions"]]
        for q in (1,4,16):
            q_text="\n".join(f"{i+1}. {questions[i]}" for i in range(q))
            prompt=DIRECT.format(facts="\n".join(facts),questions=q_text,q=q)
            batch=tokenizer(prompt,return_tensors="pt",truncation=True,max_length=2048)
            max_new=8*q
            def generate():
                with torch.inference_mode():
                    ids=model.generate(**batch,max_new_tokens=max_new,do_sample=False,num_beams=1,use_cache=True)
                return ids, hashlib.sha256(ids.contiguous().numpy().tobytes()).hexdigest()
            ids,h=generate(); ts=[]; cs=[]
            for _ in range(5):
                t=time.perf_counter(); c=time.process_time(); ids,h=generate(); ts.append(time.perf_counter()-t); cs.append(time.process_time()-c)
            profiles.setdefault("16",{})[f"direct_q{q}"]={"fact_sentences":len(facts),"question_count":q,"input_tokens":int(batch["input_ids"].numel()),"max_input_tokens":2048,"max_new_tokens":max_new,"observed_output_tokens":int(ids.shape[-1]),"output_token_ids_sha256":h,"warmups":1,"timed_repetitions":5,"seconds":ts,"median_seconds":statistics.median(ts),"p95_seconds_empirical":float(np.percentile(ts,95)),"process_cpu_seconds":cs,"median_process_cpu_seconds":statistics.median(cs)}
        prompt=EXTRACT.format(facts="\n".join(facts)); batch=tokenizer(prompt,return_tensors="pt",truncation=True,max_length=2048); max_new=1024
        def generate():
            with torch.inference_mode():
                ids=model.generate(**batch,max_new_tokens=max_new,do_sample=False,num_beams=1,use_cache=True)
            return ids, hashlib.sha256(ids.contiguous().numpy().tobytes()).hexdigest()
        ids,h=generate(); ts=[]; cs=[]
        for _ in range(5):
            t=time.perf_counter(); c=time.process_time(); ids,h=generate(); ts.append(time.perf_counter()-t); cs.append(time.process_time()-c)
        profiles["16"]["extract"]={"fact_sentences":len(facts),"input_tokens":int(batch["input_ids"].numel()),"max_input_tokens":2048,"max_new_tokens":max_new,"observed_output_tokens":int(ids.shape[-1]),"output_token_ids_sha256":h,"warmups":1,"timed_repetitions":5,"seconds":ts,"median_seconds":statistics.median(ts),"p95_seconds_empirical":float(np.percentile(ts,95)),"process_cpu_seconds":cs,"median_process_cpu_seconds":statistics.median(cs)}
    return {"model_key":key,"model_id":MODEL_IDS[key],"revision":REVISIONS[key],"weight_sha256":got,"model_class":type(model).__name__,"tokenizer_class":type(tokenizer).__name__,"torch":torch.__version__,"transformers":importlib.metadata.version("transformers"),"numpy":np.__version__,"threads":torch.get_num_threads(),"device":"cpu","cuda_available":torch.cuda.is_available(),"profiles":profiles,"peak_rss_kib":int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)}


def run_child(key: str, model_dir: Path, threads: int) -> dict:
    env=os.environ.copy(); env.update({"TOKENIZERS_PARALLELISM":"false","OMP_NUM_THREADS":str(threads),"MKL_NUM_THREADS":str(threads),"TRANSFORMERS_OFFLINE":"1"})
    before=resource.getrusage(resource.RUSAGE_CHILDREN); started=time.perf_counter()
    cp=subprocess.run([sys.executable,str(Path(__file__).resolve()),"--worker",key,"--model-dir",str(model_dir),"--threads",str(threads)],capture_output=True,text=True,env=env,timeout=3600)
    after=resource.getrusage(resource.RUSAGE_CHILDREN); wall=time.perf_counter()-started
    if cp.returncode: raise RuntimeError(f"{key} worker failed ({cp.returncode}): {cp.stderr[-3000:]}")
    out=json.loads(cp.stdout); out["child_user_cpu_seconds"]=after.ru_utime-before.ru_utime; out["child_system_cpu_seconds"]=after.ru_stime-before.ru_stime; out["worker_wall_seconds"]=wall
    return out


def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("--report",type=Path); ap.add_argument("--threads",type=int,default=5); ap.add_argument("--worker",choices=("minilm","flan")); ap.add_argument("--model-dir",type=Path)
    a=ap.parse_args()
    if a.worker:
        if not a.model_dir: ap.error("--model-dir required")
        print(json.dumps(worker(a.worker,a.model_dir,a.threads),sort_keys=True)); return 0
    if not a.report: ap.error("--report required")
    if a.report.exists(): ap.error(f"refusing to overwrite {a.report}")
    import huggingface_hub
    from huggingface_hub import snapshot_download
    meta=json.loads(META.read_text()); start=time.perf_counter(); cpu=time.process_time(); report={"study_id":"controlled_property_inheritance_001","plan":"research/CONTROLLED_PROPERTY_INHERITANCE_SCALE_BUDGET_PLAN_001.md","amendment":"research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_003.md","scope":"data-free CPU scale profile; no accuracy or label inspection","host":{"platform":platform.platform(),"python":platform.python_version(),"cpu_threads":a.threads},"artifacts":{},"profiles":{},"data_boundary":{"registered_data_generated":False,"registered_labels_read":False,"fit_accuracy_computed":False,"task_accuracy_computed":False,"H1":"NOT_RUN","H2":"NOT_RUN","H3":"NOT_RUN"}}
    patterns={"minilm":["model.safetensors","config.json","tokenizer.json","tokenizer_config.json","special_tokens_map.json","vocab.txt"],"flan":["model.safetensors","config.json","generation_config.json","tokenizer.json","tokenizer_config.json","special_tokens_map.json","spiece.model"]}
    for key in ("minilm","flan"):
        model_dir=Path(snapshot_download(repo_id=MODEL_IDS[key],revision=REVISIONS[key],allow_patterns=patterns[key],max_workers=4))
        expected=meta["models"][MODEL_IDS[key]]["files"]["model.safetensors"]["lfs_sha256"]; got=sha_file(model_dir/"model.safetensors")
        if got!=expected: raise RuntimeError(f"{key} artifact hash mismatch")
        report["artifacts"][key]={"model_id":MODEL_IDS[key],"revision":REVISIONS[key],"model_path":"HF revision cache (path intentionally not archived)","weight_bytes":(model_dir/"model.safetensors").stat().st_size,"weight_sha256":got}
        report["profiles"][key]=run_child(key,model_dir,a.threads)
    mini=report["profiles"]["minilm"]["profiles"]
    small_cpu=mini["16"]["batch_profiles"]["256"]["median_process_cpu_seconds"]; large_cpu=mini["64"]["batch_profiles"]["256"]["median_process_cpu_seconds"]
    train_encoder_cpu=5*((24_000/256)*small_cpu+(96_000/256)*large_cpu)
    dev_encoder_cpu=5*((2_400/256)*small_cpu+(9_600/256)*large_cpu)
    conf_encoder_cpu=5*((6_000/256)*small_cpu+(24_000/256)*large_cpu)
    train_cache_bytes=(24_000*mini["16"]["token_lengths"]["mean_tokens_per_fact"]+96_000*mini["64"]["token_lengths"]["mean_tokens_per_fact"])*384*2
    h1_head_cpu=mini["synthetic_head_fit"]["process_cpu_seconds"]
    h3_fit_cpu=mini["h3_mlp_fit"]["total_process_cpu_seconds"]
    fl=report["profiles"]["flan"]["profiles"]
    direct_calls_per_q=350
    direct_cpu=sum(direct_calls_per_q*fl["16"][f"direct_q{q}"]["median_process_cpu_seconds"] for q in (1,4,16))
    extract_cpu=350*fl["16"]["extract"]["median_process_cpu_seconds"]
    base=sum((train_encoder_cpu,dev_encoder_cpu,conf_encoder_cpu,h1_head_cpu,h3_fit_cpu,direct_cpu,extract_cpu))
    adjusted=base*1.5
    decision="NOT_RUN_BUDGET_EXCEEDED_LOWER_BOUND" if adjusted>21_600 else "UNCERTAIN_UNMEASURED_PATHS"
    report["projection"]={"basis":"measured median process-CPU per batch/call × Amendment 003 workload counts; no accuracy outputs used","h1_encoder_train_5seeds_one_cached_pass_cpu_seconds":train_encoder_cpu,"h1_encoder_development_5seeds_cpu_seconds":dev_encoder_cpu,"h1_encoder_confirmation_5seeds_cpu_seconds":conf_encoder_cpu,"h1_feature_cache_bytes_per_seed_estimate":train_cache_bytes,"h1_synthetic_head_fit_5seeds_cpu_seconds":h1_head_cpu,"h3_synthetic_mlp_fit_5seeds_cpu_seconds":h3_fit_cpu,"h2_direct_calls_development_plus_confirmation":direct_calls_per_q*3,"h2_direct_cpu_seconds":direct_cpu,"h2_extraction_calls_development_plus_confirmation":350,"h2_extraction_cpu_seconds":extract_cpu,"measured_component_subtotal_cpu_seconds":base,"measured_component_subtotal_with_1_5x_margin_cpu_seconds":adjusted,"not_included_paths":["generation and independent audit at full counts","H1 finite-parser/marker/decoder and full query replay","H2 graph validation, sparse construction, marker executor and full-path serving measurements","H3 graph generator, marker executor and MLP inference for all Q cells","independent result replay and statistical bootstrap","confirmation only runs if development gates pass"],"budget_decision":decision}
    report["resources"]={"total_wall_seconds":time.perf_counter()-start,"parent_cpu_seconds":time.process_time()-cpu,"parent_peak_rss_kib":int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),"max_worker_peak_rss_kib":max(report["profiles"][k]["peak_rss_kib"] for k in ("minilm","flan")),"total_worker_process_cpu_seconds":sum(report["profiles"][k]["child_user_cpu_seconds"]+report["profiles"][k]["child_system_cpu_seconds"] for k in ("minilm","flan"))}
    report["status"]=report["projection"]["budget_decision"]
    a.report.parent.mkdir(parents=True,exist_ok=True); a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"status":report["status"],"report":str(a.report),"resources":report["resources"]},sort_keys=True)); return 0

if __name__=="__main__":
    raise SystemExit(main())
