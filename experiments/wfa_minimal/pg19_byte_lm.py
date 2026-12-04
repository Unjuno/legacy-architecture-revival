#!/usr/bin/env python3
"""Registered PG-19 long-book screen; stores no corpus text or model checkpoint."""
import argparse, collections, ctypes, hashlib, itertools, json, math, os, pickle, platform, resource, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.wfa_minimal import wikitext_byte_lm as core

REV="4d28bd77e66947ad3835cf78ed7aaeb4dd87ad8b"
HF=f"https://huggingface.co/datasets/deepmind/pg19/resolve/{REV}"
ASSET="https://storage.googleapis.com/deepmind-gutenberg/"
EXPECTED={
    "train":(28602,"145b5f0896cc2fff3231222874a0f324ee04559144ecf25a873d294eb161719c"),
    "validation":(50,"e66d9f76a39a7a73a62270e98395c9532d306ecd2b7a10ae4098dcdd133d179b"),
    "test":(100,"c84c08139695f3312df83239a1a41e7b9cde1baf7c08bfcf230ae09eaaf18d8c"),
}
TRAIN_CAP=16*1024*1024
TRAIN_STOP_MARGIN=64*1024
RANK_PREFIX="legacy-architecture-revival/pg19/train-v1/"
SEEDS=(101,103,107); ALPHAS=(.01,.1,1.0); FLOORS=(1e-9,1e-7,1e-5)
BOOT_SEED=20261205; BOOT_REPS=10000

def digest(b):return hashlib.sha256(b).hexdigest()
def file_digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1<<20),b""):h.update(chunk)
    return h.hexdigest()

def fetch(url,path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        tmp=path.with_suffix(path.suffix+".partial")
        urllib.request.urlretrieve(url,tmp);tmp.replace(path)
    return path.read_bytes()

def manifest(cache,split):
    expected_n,expected_sha=EXPECTED[split]
    raw=fetch(f"{HF}/data/{split}_files.txt",Path(cache)/"manifests"/f"{split}_files.txt")
    if digest(raw)!=expected_sha:raise RuntimeError(f"{split} manifest SHA-256 mismatch")
    files=raw.decode("utf-8").splitlines()
    if len(files)!=expected_n or len(set(files))!=expected_n:raise RuntimeError(f"{split} manifest count/uniqueness mismatch")
    if any(not x.startswith(split+"/") or not x.endswith(".txt") for x in files):raise RuntimeError(f"unsafe {split} asset path")
    return files,digest(raw)

def book(cache,relpath):
    path=Path(cache)/"books"/relpath
    raw=fetch(ASSET+relpath,path)
    raw.decode("utf-8",errors="strict")
    return raw,file_digest(path)

def selected_training(cache,files):
    ranked=sorted(files,key=lambda x:(hashlib.sha256((RANK_PREFIX+x).encode()).hexdigest(),x))
    chosen=[]; hashes={}; total=0
    for relpath in ranked:
        raw,d=book(cache,relpath)
        if total+len(raw)<=TRAIN_CAP:
            chosen.append((relpath,raw));hashes[relpath]={"sha256":d,"bytes":len(raw)};total+=len(raw)
            if TRAIN_CAP-total<TRAIN_STOP_MARGIN:break
    if not chosen:raise RuntimeError("deterministic train selection produced no books")
    return [raw for _,raw in chosen],hashes,total

def selected_split(cache,files):
    seqs=[]; hashes={}
    for relpath in files:
        raw,d=book(cache,relpath);seqs.append(raw);hashes[relpath]={"sha256":d,"bytes":len(raw)}
    return seqs,hashes

def fit_select(train,val,fn):
    start=time.perf_counter();wfa_rows=[];best=None
    for seed in SEEDS:
        for alpha in ALPHAS:
            model=core.train_wfa(fn,train,alpha,seed)
            score=core.bpb(core.score_wfa(model,val),val)
            wfa_rows.append({"seed":seed,"alpha":alpha,"validation_bpb":score,"log_likelihood_trace":model["log_likelihood_trace"].tolist()})
            if best is None or score<best[0]:best=(score,model)
    wfa_fit_seconds=time.perf_counter()-start
    start=time.perf_counter();ng=core.build_ngram(train);ng_fit_seconds=time.perf_counter()-start
    floor_rows=[{"floor":f,"validation_bpb":core.bpb(core.score_ng(ng,val,f),val)} for f in FLOORS]
    best_floor=min(floor_rows,key=lambda x:x["validation_bpb"])["floor"]
    checks=core.validate_wfa(best[1])
    if not checks["valid"]:raise RuntimeError("selected WFA failed stochastic probability validity")
    ng["selected_floor"]=best_floor
    return best[1],ng,{"wfa_fits":wfa_rows,"selected_wfa":{"seed":best[1]["seed"],"alpha":best[1]["alpha"],"validation_bpb":best[0]},"ngram_floor_candidates":floor_rows,"selected_ngram_floor":best_floor,"wfa_probability_validity":checks,"offline_fit_seconds":{"wfa_nine_fits":wfa_fit_seconds,"ngram":ng_fit_seconds}}

def bootstrap(deltas):
    rng=np.random.default_rng(BOOT_SEED);a=np.asarray(deltas,dtype=float)
    means=np.mean(a[rng.integers(0,len(a),(BOOT_REPS,len(a)))],axis=1)
    return np.quantile(means,[.025,.975]).tolist()

def test_metrics(wfa,ng,test):
    ws=core.score_wfa(wfa,test);ns=core.score_ng(ng,test,ng["selected_floor"])
    rows=[]
    for i,(wb,nb,s) in enumerate(zip(ws,ns,test)):
        if not s:raise RuntimeError("empty book encountered; protocol requires finite BPB")
        rows.append({"book_index":i,"utf8_bytes":len(s),"wfa_bits_per_byte":-wb/math.log(2)/len(s),"ngram_bits_per_byte":-nb/math.log(2)/len(s)})
    ds=[x["wfa_bits_per_byte"]-x["ngram_bits_per_byte"] for x in rows]
    sizes=[x["utf8_bytes"] for x in rows]
    point=float(np.mean(ds));ci=bootstrap(ds);weighted=float(np.average(ds,weights=sizes))
    lengths=np.asarray(sizes);cuts=np.quantile(lengths,[1/3,2/3]);strata=[]
    for name,mask in (("shortest_tercile",lengths<=cuts[0]),("middle_tercile",(lengths>cuts[0])&(lengths<=cuts[1])),("longest_tercile",lengths>cuts[1])):
        ix=np.flatnonzero(mask);strata.append({"label":name,"book_count":int(len(ix)),"mean_wfa_minus_ngram_bpb":float(np.mean(np.asarray(ds)[ix]))})
    summary={"test_wfa_bpb":float(-sum(ws)/math.log(2)/sum(sizes)),"test_ngram_bpb":float(-sum(ns)/math.log(2)/sum(sizes)),"mean_paired_book_difference_wfa_minus_ngram_bpb":point,"byte_weighted_difference_wfa_minus_ngram_bpb":weighted,"paired_book_bootstrap_95_ci":ci,"book_length_terciles":strata,"test_books":len(rows),"test_utf8_bytes":int(sum(sizes))}
    return rows,summary

def governor():
    p=Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor")
    try:return p.read_text().strip()
    except OSError:return None

def bench_worker(args):
    with open(args.model,"rb") as f:model=pickle.load(f)
    files=json.loads(Path(args.test_list).read_text());cache=Path(args.cache)
    kind=args.kind;timings=[];nbytes=0;books_n=0
    for rep in range(4):
        t0=time.perf_counter();seqs=[]
        for rel in files:
            raw=(cache/"books"/rel).read_bytes();raw.decode("utf-8",errors="strict");seqs.append(raw)
        scores=core.score_wfa(model,seqs) if kind=="wfa" else core.score_ng(model,seqs,model["selected_floor"])
        elapsed=time.perf_counter()-t0;nbytes=sum(map(len,seqs));books_n=len(seqs)
        if rep:timings.append(elapsed)
    timings.sort();median=timings[1]
    print(json.dumps({"kind":kind,"median_seconds_three_repeats":median,"throughput_bytes_per_second":nbytes/median,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"books":books_n,"bytes":nbytes}))

def run(args):
    out=Path(args.out);out.mkdir(parents=True,exist_ok=False);cache=Path(args.cache);cache.mkdir(parents=True,exist_ok=True)
    train_files,train_manifest_sha=manifest(cache,"train")
    val_files,val_manifest_sha=manifest(cache,"validation")
    test_files,test_manifest_sha=manifest(cache,"test")
    train,train_book_hashes,train_bytes=selected_training(cache,train_files)
    if train_bytes>TRAIN_CAP:raise RuntimeError("train-byte cap exceeded")
    val,val_book_hashes=selected_split(cache,val_files)
    fn,_=core.load_c();wfa,ng,selection=fit_select(train,val,fn)
    # Fetch test text only after all model selection is complete.
    test,test_book_hashes=selected_split(cache,test_files)
    rows,test_summary=test_metrics(wfa,ng,test)
    with tempfile.TemporaryDirectory(prefix="pg19_wfa_bench_") as td:
        td=Path(td);wm=td/"wfa.pkl";nm=td/"ngram.pkl";tl=td/"test.json"
        wm.write_bytes(pickle.dumps(wfa,protocol=pickle.HIGHEST_PROTOCOL));nm.write_bytes(pickle.dumps(ng,protocol=pickle.HIGHEST_PROTOCOL));tl.write_text(json.dumps(test_files))
        bres={}
        for kind,path in (("wfa",wm),("ngram",nm)):
            p=subprocess.run([sys.executable,str(Path(__file__).resolve()),"--bench-worker","--kind",kind,"--model",str(path),"--test-list",str(tl),"--cache",str(cache)],check=True,capture_output=True,text=True)
            bres[kind]=json.loads(p.stdout.splitlines()[-1])
        sizes={"wfa":wm.stat().st_size,"ngram":nm.stat().st_size}
    ratio=bres["wfa"]["throughput_bytes_per_second"]/bres["ngram"]["throughput_bytes_per_second"]
    lower=test_summary["paired_book_bootstrap_95_ci"][0]
    status="FAIL" if lower>.10 or ratio<=1 else ("PASS" if test_summary["paired_book_bootstrap_95_ci"][1]<=.10 and ratio>=2 and sizes["wfa"]<=sizes["ngram"] and bres["wfa"]["peak_rss_kib"]<=bres["ngram"]["peak_rss_kib"] else "UNCERTAIN")
    summary={**test_summary,"status":status,"throughput_bytes_per_second":{"wfa":bres["wfa"]["throughput_bytes_per_second"],"ngram":bres["ngram"]["throughput_bytes_per_second"]},"wfa_speedup_over_ngram":ratio,"serialized_model_bytes":sizes,"inference_process_peak_rss_kib":{"wfa":bres["wfa"]["peak_rss_kib"],"ngram":bres["ngram"]["peak_rss_kib"]},"benchmark_median_seconds":{"wfa":bres["wfa"]["median_seconds_three_repeats"],"ngram":bres["ngram"]["median_seconds_three_repeats"]}}
    (out/"per_book_metrics.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in rows))
    (out/"selection.json").write_text(json.dumps(selection,indent=2,sort_keys=True)+"\n")
    (out/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    source={"dataset_revision":REV,"manifests":{"train":{"sha256":train_manifest_sha,"count":len(train_files)},"validation":{"sha256":val_manifest_sha,"count":len(val_files)},"test":{"sha256":test_manifest_sha,"count":len(test_files)}},"selected_train_books":train_book_hashes,"validation_books":val_book_hashes,"test_books":test_book_hashes}
    (out/"source_manifest.json").write_text(json.dumps(source,indent=2,sort_keys=True)+"\n")
    info={"protocol":"research/R2_PG19_SCREEN_PLAN.md","protocol_commit":"19487c2 (sampling-rule refinement committed separately before fitting)","runner_sha256":file_digest(Path(__file__)),"wikitext_runner_sha256":file_digest(Path(__file__).with_name("wikitext_byte_lm.py")),"c_source_sha256":file_digest(core.C_SOURCE),"dataset_revision":REV,"train_byte_cap":TRAIN_CAP,"train_stop_margin":TRAIN_STOP_MARGIN,"selected_train_bytes":train_bytes,"selected_train_book_count":len(train),"validation_book_count":len(val),"test_book_count":len(test),"python":sys.version,"numpy":np.__version__,"cpu_model":next((x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),platform.processor()),"cpu_freq_governor":governor(),"thread_env":{k:os.environ.get(k) for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS")},"c_compiler":"gcc (see reproduction environment)","attribution":"Rae et al. (2019); Project Gutenberg; Google DeepMind PG-19; dataset card license metadata Apache-2.0"}
    (out/"manifest.json").write_text(json.dumps(info,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"status":status,"result_dir":str(out),"summary":summary},indent=2))

def main():
    p=argparse.ArgumentParser();p.add_argument("--cache",default="/tmp/legacy_pg19_cache");p.add_argument("--out",default="results/pg19_byte_lm_20261204");p.add_argument("--self-check",action="store_true");p.add_argument("--bench-worker",action="store_true");p.add_argument("--kind",choices=("wfa","ngram"));p.add_argument("--model");p.add_argument("--test-list");a=p.parse_args()
    if a.self_check:
        result=core.self_check()
        assert result["status"]=="PASS"
        print(json.dumps({"status":"PASS","reused_wfa_core_self_check":result["status"],"train_cap":TRAIN_CAP,"manifest_counts":{k:v[0] for k,v in EXPECTED.items()}},indent=2));return
    if a.bench_worker:bench_worker(a);return
    run(a)
if __name__=="__main__":main()
