#!/usr/bin/env python3
"""Compare a 2-state stochastic byte WFA with an order-5 KN byte LM."""
import argparse, collections, ctypes, hashlib, itertools, json, math, os, pickle, re, resource, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
import numpy as np

REV="b08601e04326c79dfdd32d625aee71d232d685c3"
BASE=f"https://huggingface.co/datasets/Salesforce/wikitext/resolve/{REV}/wikitext-2-raw-v1"
SPLITS={"train":(36718,600),"validation":(3760,60),"test":(4358,60)}
HEAD_RE=re.compile(rb"^ = [^=].*[^=] = $")
STATES=2; ALPH=256; ITER=20; SEEDS=(101,103,107); ALPHAS=(.01,.1,1.0); FLOORS=(1e-9,1e-7,1e-5); ORDER=5; DISCOUNT=.75; BOS=256; EOS=257; VOCAB=257
ROOT=Path(__file__).resolve().parents[2]
C_SOURCE=Path(__file__).with_name("probabilistic_wfa_lm.c")


def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for chunk in iter(lambda:f.read(1<<20),b""):h.update(chunk)
    return h.hexdigest()

def is_article_heading(lines,index):
    line=lines[index]
    if not line or not HEAD_RE.match(line.encode("utf-8")):return False
    previous=(index==0 or not lines[index-1] or not lines[index-1].strip())
    following=(index+1==len(lines) or not lines[index+1] or not lines[index+1].strip())
    return previous and following

def lines_to_articles(lines):
    articles=[];cur=[];seen=False
    for i,line in enumerate(lines):
        raw=(line or "").encode("utf-8")
        if is_article_heading(lines,i):
            if seen and cur:
                articles.append(b"\n".join(cur)+b"\n")
                cur=[]
            elif not seen and cur and any(x.strip() for x in cur):
                # Preserve any nonblank preamble as part of the first article.
                pass
            else:cur=[]
            cur.append(raw);seen=True
        else:cur.append(raw)
    if cur:articles.append(b"\n".join(cur)+b"\n")
    return articles

def get_data(cache,names):
    try: import pyarrow.parquet as pq
    except ImportError as e: raise RuntimeError("Install experiments/wfa_minimal/requirements_wikitext.txt before fetching data") from e
    cache=Path(cache);cache.mkdir(parents=True,exist_ok=True); splits={}; hashes={}
    for name in names:
        rows,articles=SPLITS[name]
        fn=f"{name}-00000-of-00001.parquet"; path=cache/fn
        if not path.exists(): urllib.request.urlretrieve(f"{BASE}/{fn}",path)
        hashes[name]="sha256:"+file_sha(path)
        table=pq.read_table(path,columns=["text"]); lines=table.column("text").to_pylist()
        if len(lines)!=rows: raise RuntimeError(f"{name}: expected {rows} rows, got {len(lines)}")
        seqs=lines_to_articles(lines)
        if len(seqs)!=articles:
            raise RuntimeError(f"{name}: fixed heading rule produced {len(seqs)} article groups, expected {articles}; protocol says NOT_RUN")
        splits[name]=seqs
    return splits,hashes


def get_test_lines(cache):
    try: import pyarrow.parquet as pq
    except ImportError as e: raise RuntimeError("Install experiments/wfa_minimal/requirements_wikitext.txt before fetching data") from e
    path=Path(cache)/"test-00000-of-00001.parquet"
    if not path.exists():urllib.request.urlretrieve(f"{BASE}/{path.name}",path)
    digest="sha256:"+file_sha(path)
    lines=pq.read_table(path,columns=["text"]).column("text").to_pylist()
    if len(lines)!=SPLITS["test"][0]:raise RuntimeError(f"test: expected {SPLITS['test'][0]} rows, got {len(lines)}")
    return lines,digest


def load_c():
    out=Path(tempfile.gettempdir())/f"legacy_wfa_lm_{sha(C_SOURCE.read_bytes())[:12]}.so"
    subprocess.run(["gcc","-O3","-fPIC","-shared",str(C_SOURCE),"-lm","-o",str(out)],check=True)
    lib=ctypes.CDLL(str(out)); fn=lib.bw_fit
    fn.argtypes=[ctypes.POINTER(ctypes.c_uint8),ctypes.POINTER(ctypes.c_uint64),ctypes.c_size_t,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_double,ctypes.POINTER(ctypes.c_double),ctypes.POINTER(ctypes.c_double),ctypes.POINTER(ctypes.c_double),ctypes.POINTER(ctypes.c_double)]
    fn.restype=ctypes.c_int
    return fn,out


def pack_articles(articles):
    raw=b"".join(articles); offsets=np.zeros(len(articles)+1,dtype=np.uint64)
    pos=0
    for i,s in enumerate(articles):pos+=len(s);offsets[i+1]=pos
    return np.frombuffer(raw,dtype=np.uint8).copy(),offsets


def init_wfa(seed,alpha):
    rng=np.random.Generator(np.random.PCG64(seed)); pi=rng.gamma(1.,1.,STATES);pi/=pi.sum()
    stop=np.empty(STATES); trans=np.empty((ALPH,STATES,STATES))
    for i in range(STATES):
        row=rng.gamma(1.,1.,1+ALPH*STATES);row/=row.sum();stop[i]=row[0];trans[:,i,:]=row[1:].reshape(ALPH,STATES)
    return pi,stop,trans


def train_wfa(fn,train,alpha,seed):
    data,offsets=pack_articles(train);pi,stop,trans=init_wfa(seed,alpha);trace=np.empty(ITER+1)
    code=fn(data.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)),offsets.ctypes.data_as(ctypes.POINTER(ctypes.c_uint64)),len(train),STATES,ALPH,ITER,alpha,pi.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),stop.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),trans.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),trace.ctypes.data_as(ctypes.POINTER(ctypes.c_double)))
    if code:raise RuntimeError(f"C Baum-Welch returned error {code}")
    return {"pi":pi,"stop":stop,"trans":trans,"log_likelihood_trace":trace,"seed":seed,"alpha":alpha}


def score_wfa(model,articles):
    pi=model["pi"];stop=model["stop"];trans=model["trans"];scores=[]
    for text in articles:
        v0=float(pi[0]);v1=float(pi[1]);ll=0.0
        for byte in text:
            a=trans[byte];w0=v0*a[0,0]+v1*a[1,0];w1=v0*a[0,1]+v1*a[1,1];z=w0+w1
            if z<=0 or not math.isfinite(z):return -math.inf
            ll+=math.log(z);v0=w0/z;v1=w1/z
        e=v0*stop[0]+v1*stop[1]
        if e<=0:return -math.inf
        scores.append(ll+math.log(e))
    return scores

def bpb(scores,articles):return -sum(scores)/math.log(2)/sum(map(len,articles))


def validate_wfa(model):
    trans=model["trans"];stop=model["stop"];pi=model["pi"]
    row_sums=trans.sum(axis=(0,2))+stop;total=trans.sum(axis=0);rho=float(max(abs(np.linalg.eigvals(total))))
    mass=float(pi@np.linalg.solve(np.eye(STATES)-total,stop)) if rho<1 else None
    valid=bool(np.all(np.isfinite(trans)) and np.all(trans>=0) and np.all(stop>=0) and np.all(pi>=0) and np.max(np.abs(row_sums-1))<1e-10 and rho<1 and mass is not None and abs(mass-1)<1e-8)
    return {"valid":valid,"max_row_sum_error":float(np.max(np.abs(row_sums-1))),"spectral_radius":rho,"infinite_string_mass":mass}


def build_ngram(articles):
    raw=[None]+[collections.Counter() for _ in range(ORDER)]
    for seq in articles:
        hist=0
        for _ in range(ORDER-1):hist=(hist<<9)|BOS
        mask4=(1<<(9*(ORDER-1)))-1
        for tok in itertools.chain(seq,(EOS,)):
            for k in range(1,ORDER+1):
                ctx=hist&((1<<(9*(k-1)))-1) if k>1 else 0
                key=(ctx<<9)|tok
                raw[k][key]+=1
            hist=((hist<<9)|tok)&mask4
    eff=[None]+[None]*ORDER;eff[ORDER]=raw[ORDER]
    for k in range(ORDER,1,-1):
        dest=collections.Counter();mask=(1<<(9*(k-1)))-1
        for key in raw[k]:dest[key&mask]+=1
        eff[k-1]=dest
    total=[None]*(ORDER+1);types=[None]*(ORDER+1)
    for k in range(1,ORDER+1):
        sums=collections.Counter();n_types=collections.Counter()
        if k==1:
            total[1]=sum(eff[1].values());types[1]={};continue
        for key,count in eff[k].items():
            ctx=key>>9;sums[ctx]+=count;n_types[ctx]+=1
        total[k]=sums;types[k]=n_types
    return {"eff":eff,"total":total,"types":types,"floor":None,"discount":DISCOUNT,"order":ORDER,"vocab":VOCAB}


def ng_prob(model,history,tok,floor):
    eff=model["eff"];D=model["discount"];order=model["order"]
    def recurse(k,ctx):
        if k==1:
            key=tok;den=model["total"][1]
            p=eff[1].get(key,0)/den if den else 0.0
            return (1-floor)*p+floor/VOCAB
        ctx=ctx&((1<<(9*(k-1)))-1);key=(ctx<<9)|tok
        den=model["total"][k].get(ctx,0);n=model["types"][k].get(ctx,0)
        if den<=0:return recurse(k-1,ctx&((1<<(9*(k-2)))-1))
        count=eff[k].get(key,0)
        lower=recurse(k-1,ctx&((1<<(9*(k-2)))-1))
        return max(count-D,0.0)/den+(D*n/den)*lower
    return recurse(order,history)


def score_ng(model,articles,floor):
    out=[]
    for seq in articles:
        history=0
        for _ in range(ORDER-1):history=(history<<9)|BOS
        mask4=(1<<(9*(ORDER-1)))-1;ll=0.0
        for tok in itertools.chain(seq,(EOS,)):
            p=ng_prob(model,history,tok,floor)
            if p<=0 or not math.isfinite(p):return -math.inf
            ll+=math.log(p);history=((history<<9)|tok)&mask4
        out.append(ll)
    return out


def deep_size(obj,seen=None):
    if seen is None:seen=set()
    oid=id(obj)
    if oid in seen:return 0
    seen.add(oid);size=sys.getsizeof(obj)
    if isinstance(obj,dict):size+=sum(deep_size(k,seen)+deep_size(v,seen) for k,v in obj.items())
    elif isinstance(obj,(tuple,list,set,frozenset)):size+=sum(deep_size(x,seen) for x in obj)
    elif isinstance(obj,np.ndarray):size+=obj.nbytes
    return size


def self_check():
    fn,libpath=load_c();train=[b"abba",b"ba",b"",b"abab"]
    model=train_wfa(fn,train,.1,101);ng=build_ngram(train)
    w=score_wfa(model,[b"abba",b""]);g=score_ng(ng,[b"abba",b""],1e-7)
    total=model["trans"].sum(axis=(0,2))+model["stop"]
    rho=max(abs(np.linalg.eigvals(model["trans"].sum(axis=0))))
    contexts=[]
    for values in ((BOS,)*4,(BOS,BOS,97,98),(97,98,98,97)):
        ctx=0
        for value in values:ctx=(ctx<<9)|value
        contexts.append(ctx)
    support=(*range(ALPH),EOS)
    probs=[sum(ng_prob(ng,h,t,1e-7) for t in support) for h in contexts]
    assert np.isfinite(w).all() and np.isfinite(g).all() and np.allclose(total,1,atol=1e-10) and rho<1 and np.allclose(probs,1,atol=1e-10)
    groups=lines_to_articles([""," = Article A = ","","Text.",""," = = Section = = ","Body.",""," = Article B = ",""])
    assert len(groups)==2
    return {"status":"PASS","synthetic_sequences":len(train),"wfa_scores_finite":True,"ngram_scores_finite":True,"wfa_rows_normalized":True,"wfa_spectral_radius":float(rho),"ngram_probability_sums":probs,"article_heading_fixture_count":len(groups),"compiled_c_sha256":file_sha(C_SOURCE)}


def benchmark(args):
    with open(args.model_file,"rb") as f:model=pickle.load(f)
    lines,_=get_test_lines(args.cache)
    if len(lines)!=SPLITS["test"][0]:raise RuntimeError("test row count changed")
    timers=[];nbytes=0
    for rep in range(11):
        start=time.perf_counter();articles=lines_to_articles(lines)
        if len(articles)!=SPLITS["test"][1]:raise RuntimeError("test article grouping mismatch")
        scores=score_wfa(model,articles) if args.benchmark_kind=="wfa" else score_ng(model,articles,model["selected_floor"])
        elapsed=time.perf_counter()-start
        nbytes=sum(map(len,articles))
        if rep:timers.append(elapsed)
    timers.sort();median=timers[len(timers)//2]
    return {"kind":args.benchmark_kind,"median_seconds_10_repeats":median,"bytes_per_second":nbytes/median,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"article_count":len(articles)}


def run(args):
    out=args.out;out.mkdir(parents=True,exist_ok=False);splits,hashes=get_data(args.cache,("train","validation"))
    fn,libpath=load_c();train=splits["train"];val=splits["validation"]
    start=time.perf_counter();wfa_fits=[];best_wfa=None
    for seed in SEEDS:
        for alpha in ALPHAS:
            model=train_wfa(fn,train,alpha,seed);vscore=score_wfa(model,val);score=bpb(vscore,val)
            wfa_fits.append({"seed":seed,"alpha":alpha,"validation_bpb":score,"training_log_likelihood_trace":model["log_likelihood_trace"].tolist()})
            if best_wfa is None or score<best_wfa[0]:best_wfa=(score,model)
    wfa_fit_seconds=time.perf_counter()-start
    ng_start=time.perf_counter();ng=build_ngram(train);ng_fit_seconds=time.perf_counter()-ng_start
    ng_valid=[]
    for floor in FLOORS:ng_valid.append({"floor":floor,"validation_bpb":bpb(score_ng(ng,val,floor),val)})
    best_floor=min(ng_valid,key=lambda x:x["validation_bpb"])["floor"]
    wfa_checks=validate_wfa(best_wfa[1])
    if not wfa_checks["valid"]:raise RuntimeError("selected WFA failed probability validation; protocol status NOT_RUN")
    # Open test only after both configurations have been selected.
    test_lines,test_hash=get_test_lines(args.cache);test=lines_to_articles(test_lines)
    if len(test)!=SPLITS["test"][1]:raise RuntimeError(f"test: fixed heading rule produced {len(test)} article groups, expected {SPLITS['test'][1]}; protocol says NOT_RUN")
    splits["test"]=test
    hashes["test"]=test_hash
    # one test evaluation after validation selection
    wfa_test=score_wfa(best_wfa[1],test);ng_test=score_ng(ng,test,best_floor)
    per_article=[]
    for i,(wa,na,article) in enumerate(zip(wfa_test,ng_test,test)):
        per_article.append({"article_index":i,"utf8_bytes":len(article),"wfa_bits_per_byte":-wa/math.log(2)/len(article) if article else None,"ngram_bits_per_byte":-na/math.log(2)/len(article) if article else None})
    rng=np.random.default_rng(20261204);deltas=np.array([x["wfa_bits_per_byte"]-x["ngram_bits_per_byte"] for x in per_article if x["utf8_bytes"]>0]);boots=np.mean(deltas[rng.integers(0,len(deltas),(10000,len(deltas)))],axis=1);ci=np.quantile(boots,[.025,.975]).tolist()
    # Benchmark the selected models in isolated subprocesses; checkpoints remain temporary.
    with tempfile.TemporaryDirectory(prefix="legacy_wfa_lm_") as td:
        wfile=Path(td)/"wfa.pkl";nfile=Path(td)/"ngram.pkl"
        with wfile.open("wb") as f:pickle.dump(best_wfa[1],f,protocol=5)
        ng["selected_floor"]=best_floor
        with nfile.open("wb") as f:pickle.dump(ng,f,protocol=5)
        wbytes=wfile.stat().st_size;nbytes=nfile.stat().st_size
        children={}
        for kind,path in (("wfa",wfile),("ngram",nfile)):
            cmd=[sys.executable,str(Path(__file__).resolve()),"--benchmark-kind",kind,"--model-file",str(path),"--cache",str(args.cache)]
            children[kind]=json.loads(subprocess.run(cmd,check=True,capture_output=True,text=True).stdout)
    wmed=children["wfa"]["median_seconds_10_repeats"];nmed=children["ngram"]["median_seconds_10_repeats"]
    wrss=children["wfa"]["peak_rss_kib"];nrss=children["ngram"]["peak_rss_kib"]
    diff=float(np.mean(deltas));aggregate_diff=bpb(wfa_test,test)-bpb(ng_test,test);speed=nmed/wmed
    if ci[1]<=.10 and speed>=2 and wbytes<=nbytes and wrss<=nrss and wfa_checks["valid"]:status="PASS"
    elif ci[0]>.10 or speed<=1:status="FAIL"
    else:status="UNCERTAIN"
    summary={"status":status,"protocol":"research/R2_WIKITEXT_CHARACTER_LM_PLAN.md","dataset_revision":REV,"dataset_config":"wikitext-2-raw-v1","source_file_sha256":hashes,
             "rows_by_split":{k:SPLITS[k][0] for k in splits},"article_counts":{k:len(v) for k,v in splits.items()},
             "model_selection":{"wfa_validation_bpb":best_wfa[0],"wfa_seed":best_wfa[1]["seed"],"wfa_alpha":best_wfa[1]["alpha"],"ngram_validation":ng_valid,"ngram_floor":best_floor},
             "test_wfa_bpb":bpb(wfa_test,test),"test_ngram_bpb":bpb(ng_test,test),"test_difference_wfa_minus_ngram_bpb":diff,"aggregate_test_difference_wfa_minus_ngram_bpb":aggregate_diff,"paired_article_bootstrap_95_ci":ci,
             "median_inference_seconds_10_repeats":{"wfa":wmed,"ngram":nmed},"throughput_bytes_per_second":{"wfa":children["wfa"]["bytes_per_second"],"ngram":children["ngram"]["bytes_per_second"]},"wfa_speedup_over_ngram":speed,
             "serialized_model_bytes":{"wfa":wbytes,"ngram":nbytes},"inference_process_peak_rss_kib":{"wfa":wrss,"ngram":nrss},"parent_peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             "wfa_probability_valid":wfa_checks,
             "offline_fit_seconds":{"wfa_9_fits":wfa_fit_seconds,"ngram":ng_fit_seconds},"cpu_model":next((x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),"unknown"),
             "python":sys.version,"numpy":np.__version__,"pyarrow":__import__("pyarrow").__version__,"gcc":subprocess.run(["gcc","--version"],capture_output=True,text=True,check=True).stdout.splitlines()[0],
             "thread_env":{k:os.getenv(k) for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS")},
             "cpu_freq_governor":Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read_text().strip() if Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").exists() else None,
             "article_heading_rule":HEAD_RE.pattern.decode(),"attribution":"Merity, Xiong, Bradbury, and Socher (2016); Wikipedia; Salesforce WikiText release; dataset card lists CC BY-SA 3.0 and GFDL"}
    (out/"per_article_metrics.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in per_article))
    (out/"wfa_validation_selection.json").write_text(json.dumps(wfa_fits,indent=2)+"\n")
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    manifest={"protocol_commit":"9f10beb","script_sha256":file_sha(Path(__file__)),"c_source_sha256":file_sha(C_SOURCE),"dataset_revision":REV,"source_file_sha256":hashes,"row_counts":{k:SPLITS[k][0] for k in splits},"article_counts":{k:len(v) for k,v in splits.items()}}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    sums=[]
    for path in sorted(p for p in out.rglob("*") if p.is_file() and p.name!="SHA256SUMS"):
        sums.append(f"{file_sha(path)}  {path.relative_to(out)}")
    (out/"SHA256SUMS").write_text("\n".join(sums)+"\n")
    print(json.dumps(summary,indent=2))


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--self-check",action="store_true");ap.add_argument("--out",type=Path);ap.add_argument("--cache",type=Path,default=Path("/tmp/legacy_wikitext2_cache"));ap.add_argument("--benchmark-kind",choices=("wfa","ngram"));ap.add_argument("--model-file",type=Path);args=ap.parse_args()
    if args.self_check:print(json.dumps(self_check(),indent=2));return
    if args.benchmark_kind:
        if args.model_file is None:ap.error("--model-file required for benchmark mode")
        print(json.dumps(benchmark(args)));return
    if args.out is None:ap.error("--out required")
    run(args)
if __name__=="__main__":main()
