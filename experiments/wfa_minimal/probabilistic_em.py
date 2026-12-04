#!/usr/bin/env python3
"""Fit a stochastic finite automaton with Baum-Welch on complete strings."""
import argparse, hashlib, itertools, json, math, os, platform, random, resource, sys, time
from pathlib import Path
import numpy as np

ALPH = ("a", "b")
SEEDS = (61, 67, 71, 73, 79)
SIZES = (100, 500, 2000, 10000)
NSTATES = 2
ITERATIONS = 100
MAXLEN = 8
BOOT_N = 10000
BOOT_SEED = 161803
PI_SRC = np.array([.6, .4])
BETA_SRC = np.array([.54, .50])
A_SRC = {"a":np.array([[.28,.04],[.02,.25]]), "b":np.array([[.12,.02],[.08,.15]])}


def exact_source(x):
    v=PI_SRC.copy()
    for c in x: v=v@A_SRC[c]
    return float(v@BETA_SRC)


def sample_one(rng):
    state=0 if rng.random()<PI_SRC[0] else 1; out=[]
    while True:
        x=rng.random()
        if x<BETA_SRC[state]: return "".join(out)
        x-=BETA_SRC[state]
        for c in ALPH:
            for j,w in enumerate(A_SRC[c][state]):
                if x<w: out.append(c); state=j; break
                x-=w
            else: continue
            break
        else: raise AssertionError("source transition probabilities do not sum to one")


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def init_model(seed,n):
    rng=np.random.Generator(np.random.PCG64(seed+1_000_003*n))
    pi=rng.gamma(1.0,1.0,size=NSTATES); pi/=pi.sum()
    beta=np.empty(NSTATES); mats={c:np.empty((NSTATES,NSTATES)) for c in ALPH}
    for i in range(NSTATES):
        row=rng.gamma(1.0,1.0,size=1+len(ALPH)*NSTATES); row/=row.sum()
        beta[i]=row[0]
        for ci,c in enumerate(ALPH): mats[c][i]=row[1+ci*NSTATES:1+(ci+1)*NSTATES]
    return pi,beta,mats


def forward_backward(text,pi,beta,mats):
    f=[pi.copy()]
    for c in text: f.append(f[-1]@mats[c])
    likelihood=float(f[-1]@beta)
    if not math.isfinite(likelihood) or likelihood<=0: raise FloatingPointError("invalid string likelihood")
    b=[None]*(len(text)+1); b[-1]=beta.copy()
    for t in range(len(text)-1,-1,-1): b[t]=mats[text[t]]@b[t+1]
    init=pi*b[0]/likelihood
    terminal=f[-1]*beta/likelihood
    transitions={c:np.zeros((NSTATES,NSTATES)) for c in ALPH}
    for t,c in enumerate(text): transitions[c] += (f[t][:,None]*mats[c]*b[t+1][None,:])/likelihood
    return likelihood,init,terminal,transitions


def loglik(counts,pi,beta,mats):
    total=0.0
    for text,count in counts.items():
        prob=pi.copy()
        for c in text: prob=prob@mats[c]
        prob=float(prob@beta)
        if prob<=0 or not math.isfinite(prob): return -math.inf
        total+=count*math.log(prob)
    return total


def fit(counts,seed,n):
    pi,beta,mats=init_model(seed,n); trace=[]
    total_n=sum(counts.values())
    for _ in range(ITERATIONS):
        init_count=np.zeros(NSTATES); stop_count=np.zeros(NSTATES)
        trans_count={c:np.zeros((NSTATES,NSTATES)) for c in ALPH}
        trace.append(loglik(counts,pi,beta,mats))
        for text,count in counts.items():
            _,ini,term,trs=forward_backward(text,pi,beta,mats)
            init_count+=count*ini; stop_count+=count*term
            for c in ALPH: trans_count[c]+=count*trs[c]
        pi=init_count/total_n
        for i in range(NSTATES):
            denom=stop_count[i]+sum(trans_count[c][i].sum() for c in ALPH)
            if denom<=0 or not math.isfinite(denom): raise FloatingPointError("empty transition row")
            beta[i]=stop_count[i]/denom
            for c in ALPH: mats[c][i]=trans_count[c][i]/denom
    trace.append(loglik(counts,pi,beta,mats))
    return pi,beta,mats,trace


def eval_prob(x,pi,beta,mats):
    v=pi.copy()
    for c in x:v=v@mats[c]
    return float(v@beta)


def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--out",required=True,type=Path); args=ap.parse_args()
    out=args.out; out.mkdir(parents=True,exist_ok=False)
    strings=["".join(x) for n in range(MAXLEN+1) for x in itertools.product(ALPH,repeat=n)]
    truth={x:exact_source(x) for x in strings}; denom=sum(truth.values())
    sequence_rows=[]; pred_rows=[]; fit_rows=[]; traces=[]; errors={s:{} for s in SEEDS}; t0=time.perf_counter()
    for seed in SEEDS:
        rng=random.Random(seed); stream=[sample_one(rng) for _ in range(max(SIZES))]
        sequence_rows.extend({"seed":seed,"index":i,"sequence":x,"length":len(x)} for i,x in enumerate(stream))
        for n in SIZES:
            counts={}
            for x in stream[:n]:counts[x]=counts.get(x,0)+1
            pi,beta,mats,trace=fit(counts,seed,n)
            pred={x:eval_prob(x,pi,beta,mats) for x in strings}
            err=sum(abs(pred[x]-truth[x]) for x in strings)/denom
            errors[seed][n]=err
            total_mat=mats["a"]+mats["b"]
            rho=float(max(abs(np.linalg.eigvals(total_mat))))
            mass=float(pi@np.linalg.solve(np.eye(NSTATES)-total_mat,beta)) if rho<1 else None
            row_sums=beta+total_mat.sum(axis=1)
            fit_rows.append({"seed":seed,"sample_size":n,"unique_training_strings":len(counts),"normalized_l1_error":err,
                             "negative_score_count":sum(v < -1e-12 for v in pred.values()),"support_mass_length_0_to_8":sum(pred.values()),
                             "spectral_radius":rho,"infinite_support_mass":mass,"row_stochasticity_max_abs_error":float(max(abs(row_sums-1))),
                             "all_finite":bool(np.isfinite(np.r_[pi,beta,mats["a"].ravel(),mats["b"].ravel()]).all()),
                             "parameter_bytes":int(pi.nbytes+beta.nbytes+mats["a"].nbytes+mats["b"].nbytes),
                             "model_file_bytes":None})
            model_path=out/f"model_seed{seed}_n{n}.npz"
            np.savez(model_path,pi=pi,beta=beta,a=mats["a"],b=mats["b"],log_likelihood_trace=np.array(trace))
            fit_rows[-1]["model_file_bytes"]=model_path.stat().st_size
            traces.append({"seed":seed,"sample_size":n,"iteration_log_likelihood":trace})
            for x in strings:pred_rows.append({"seed":seed,"sample_size":n,"sequence":x,"true_probability":truth[x],"estimated_probability":pred[x]})
    (out/"training_sequences.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in sequence_rows))
    (out/"predictions.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in pred_rows))
    (out/"fit_metrics.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in fit_rows))
    (out/"likelihood_traces.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in traces))
    means={str(n):sum(errors[s][n] for s in SEEDS)/len(SEEDS) for n in SIZES}
    gains=[errors[s][100]-errors[s][10000] for s in SEEDS]
    rng=random.Random(BOOT_SEED); boots=sorted(sum(rng.choice(gains) for _ in gains)/len(gains) for _ in range(BOOT_N)); ci=[boots[249],boots[9749]]
    relative=(sum(gains)/len(gains))/means["100"]
    noninc=all(means[str(SIZES[i+1])]<=means[str(SIZES[i])] for i in range(len(SIZES)-1))
    valid=all(r["all_finite"] and r["negative_score_count"]==0 and r["spectral_radius"]<1 and abs(r["infinite_support_mass"]-1)<1e-8 and r["row_stochasticity_max_abs_error"]<1e-10 for r in fit_rows)
    if means["10000"]>means["100"] or ci[1]<=0:status="FAIL"
    elif valid and noninc and relative>=.25 and ci[0]>0:status="PASS"
    else:status="UNCERTAIN"
    summary={"status":status,"protocol":"research/R2_PROBABILISTIC_WFA_PLAN.md","seeds":SEEDS,"sample_sizes":SIZES,"state_count":NSTATES,"em_iterations":ITERATIONS,
             "mean_normalized_l1_error":means,"relative_reduction":relative,"paired_bootstrap_95_ci":ci,"mean_curve_nonincreasing":noninc,
             "all_probability_validity_checks_pass":valid,"per_seed_errors":errors,"wall_seconds":time.perf_counter()-t0,
             "peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"cpu_model":next((x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),platform.processor()),
             "python":sys.version,"numpy":np.__version__,"exposed_cpu_count":os.cpu_count(),"thread_env":{k:os.getenv(k) for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS")}}
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    manifest={"protocol_commit":"5b5669a","source":{"pi":PI_SRC.tolist(),"beta":BETA_SRC.tolist(),"transitions":{k:v.tolist() for k,v in A_SRC.items()}},"seeds":SEEDS,"sample_sizes":SIZES,
              "training_sequences_sha256":sha(out/"training_sequences.jsonl"),"predictions_sha256":sha(out/"predictions.jsonl"),"fit_metrics_sha256":sha(out/"fit_metrics.jsonl"),"likelihood_traces_sha256":sha(out/"likelihood_traces.jsonl"),"script_sha256":sha(Path(__file__))}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps({k:summary[k] for k in ("status","mean_normalized_l1_error","relative_reduction","paired_bootstrap_95_ci","mean_curve_nonincreasing","all_probability_validity_checks_pass","wall_seconds","peak_rss_kib")},indent=2))

if __name__=="__main__":main()
