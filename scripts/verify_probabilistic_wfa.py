#!/usr/bin/env python3
"""Independently validate the stochastic-WFA EM archive."""
import hashlib,itertools,json,math,random
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; RUN=ROOT/"results/wfa_probabilistic_em_20261204"
ALPH=("a","b"); SEEDS=(61,67,71,73,79); SIZES=(100,500,2000,10000)
PI=np.array([.6,.4]); BETA=np.array([.54,.50]); A={"a":np.array([[.28,.04],[.02,.25]]),"b":np.array([[.12,.02],[.08,.15]])}
def sample(rng):
    state=0 if rng.random()<PI[0] else 1; out=[]
    while True:
        x=rng.random()
        if x<BETA[state]:return "".join(out)
        x-=BETA[state]
        for c in ALPH:
            for j,w in enumerate(A[c][state]):
                if x<w:out.append(c);state=j;break
                x-=w
            else:continue
            break
        else:raise AssertionError()
def exact(text):
    v=PI.copy()
    for c in text:v=v@A[c]
    return float(v@BETA)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    expected=[]; streams={}
    for seed in SEEDS:
        rng=random.Random(seed);streams[seed]=[sample(rng) for _ in range(max(SIZES))]
        expected.extend({"seed":seed,"index":i,"sequence":x,"length":len(x)} for i,x in enumerate(streams[seed]))
    actual=[json.loads(x) for x in (RUN/"training_sequences.jsonl").read_text().splitlines()]
    assert actual==expected,"training streams mismatch"
    strings=["".join(x) for n in range(9) for x in itertools.product(ALPH,repeat=n)]
    truth={x:exact(x) for x in strings};denom=sum(truth.values())
    metrics={(r["seed"],r["sample_size"]):r for r in map(json.loads,(RUN/"fit_metrics.jsonl").read_text().splitlines())}
    preds={(r["seed"],r["sample_size"],r["sequence"]):r for r in map(json.loads,(RUN/"predictions.jsonl").read_text().splitlines())}
    traces={(r["seed"],r["sample_size"]):r["iteration_log_likelihood"] for r in map(json.loads,(RUN/"likelihood_traces.jsonl").read_text().splitlines())}
    assert len(metrics)==20 and len(preds)==10220 and len(traces)==20
    errors={s:{} for s in SEEDS}
    for seed in SEEDS:
        for n in SIZES:
            model=np.load(RUN/f"model_seed{seed}_n{n}.npz"); pi=model["pi"];beta=model["beta"];mats={c:model[c] for c in ALPH}
            total=mats["a"]+mats["b"];rho=float(max(abs(np.linalg.eigvals(total))))
            assert rho<1 and abs(float(pi.sum())-1)<1e-10
            assert np.all(beta>=0) and all(np.all(mats[c]>=0) for c in ALPH)
            assert np.max(np.abs(beta+total.sum(axis=1)-1))<1e-10
            mass=float(pi@np.linalg.solve(np.eye(2)-total,beta));assert abs(mass-1)<1e-8
            error=0.; predicted=[]
            for x in strings:
                v=pi.copy()
                for c in x:v=v@mats[c]
                score=float(v@beta);predicted.append(score); error+=abs(score-truth[x])
                row=preds[(seed,n,x)]
                assert math.isclose(score,row["estimated_probability"],rel_tol=1e-11,abs_tol=1e-12)
                assert math.isclose(truth[x],row["true_probability"],rel_tol=0,abs_tol=1e-15)
            error/=denom;errors[seed][n]=error
            rec=metrics[(seed,n)]
            assert math.isclose(error,rec["normalized_l1_error"],rel_tol=1e-10,abs_tol=1e-12)
            assert math.isclose(rho,rec["spectral_radius"],rel_tol=1e-10,abs_tol=1e-12)
            tr=traces[(seed,n)];assert len(tr)==101 and all(math.isfinite(v) for v in tr)
            assert all(tr[i+1]>=tr[i]-1e-9 for i in range(100)),"EM likelihood decreased"
    means={str(n):sum(errors[s][n] for s in SEEDS)/len(SEEDS) for n in SIZES}
    summary=json.loads((RUN/"summary.json").read_text());assert summary["status"]=="PASS"
    assert all(math.isclose(means[str(n)],summary["mean_normalized_l1_error"][str(n)],rel_tol=1e-10) for n in SIZES)
    out={"status":"PASS","meaning":"streams, model distributions, 10,220 scores, EM traces and summary independently verified",
         "training_sequences":len(actual),"models":len(metrics),"predictions":len(preds),"likelihood_traces":len(traces),
         "mean_normalized_l1_error":means,"all_models_normalized":True,
         "checksums":{n:sha(RUN/n) for n in ("training_sequences.jsonl","predictions.jsonl","fit_metrics.jsonl","likelihood_traces.jsonl","summary.json")}}
    (RUN/"verification.json").write_text(json.dumps(out,indent=2)+"\n");print(json.dumps(out,indent=2))
if __name__=="__main__":main()
