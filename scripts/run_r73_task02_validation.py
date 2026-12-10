#!/usr/bin/env python3
"""Run frozen A/D/C routes on bAbI Task 2 validation only."""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WORKER = ROOT / "scripts/run_r73_task02_worker.py"
ROUTES = [("D", None), ("C", 4101), ("A", None), ("C", 4102), ("C", 4103)]
D_MODEL_BYTES = 15_241_693
BOOTSTRAP_DRAWS = 10_000
BOOTSTRAP_SEED = 7302


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_identity():
    import tarfile
    archive = ROOT / "data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz"
    raw = archive.read_bytes()
    with tarfile.open(archive, "r:gz") as tf:
        m = tf.getmember("tasks_1-20_v1-2/en-valid/qa2_valid.txt")
        stream = tf.extractfile(m)
        payload = stream.read()
    return {"archive_sha256": sha(raw), "member": m.name, "member_size": m.size, "member_sha256": sha(payload)}


def read_jsonl(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x]


def grouped_values(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[row["story_id"]].append(float(row[key]))
    return {int(k): float(np.mean(v)) for k, v in groups.items()}


def bootstrap_indices(n):
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    return rng.integers(0, n, size=(BOOTSTRAP_DRAWS, n))


def percentile_ci(values):
    return [float(x) for x in np.quantile(values, [.025, .975], method="linear")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    out = args.output if args.output.is_absolute() else ROOT / args.output
    if out.exists():
        raise SystemExit(f"preserve existing validation run: {out}")
    out.mkdir(parents=True)
    ident = source_identity()
    (out / "validation_source.json").write_text(json.dumps(ident, indent=2, sort_keys=True) + "\n")
    code_paths = [WORKER, ROOT / "scripts/run_r73_task02_validation.py", ROOT / "scripts/verify_r73_task02_validation.py", ROOT / "experiments/babi_task02/runtime.py", ROOT / "experiments/babi_task03_h1_h2_h3/core.py", ROOT / "experiments/babi_task03_h1_h2_h3/representations.py", ROOT / "experiments/babi_task03_h1_h2_h3/models.py"]
    code_hashes = {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in code_paths}
    route_results = {}
    launch_records = []
    for method, seed in ROUTES:
        label = method if seed is None else f"{method}_seed{seed}"
        worker_out = out / label
        cmd = [sys.executable, str(WORKER), "--method", method, "--output", str(worker_out)]
        if seed is not None:
            cmd += ["--seed", str(seed)]
        t0 = time.perf_counter()
        worker_env = os.environ.copy()
        worker_env.update({"OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","MKL_NUM_THREADS":"1","NUMEXPR_NUM_THREADS":"1"})
        proc = subprocess.run(cmd, cwd=ROOT, env=worker_env, text=True, capture_output=True)
        wall = time.perf_counter() - t0
        launch = {"label": label, "command": cmd, "returncode": proc.returncode, "wall_seconds": wall, "stdout": proc.stdout, "stderr": proc.stderr}
        launch_records.append(launch)
        if proc.returncode:
            (out / "launches.json").write_text(json.dumps(launch_records, indent=2, sort_keys=True) + "\n")
            raise SystemExit(f"worker failed: {label}; archive preserved at {out}")
        route_results[label] = {"wall_seconds": wall, "worker": json.loads((worker_out / "worker.json").read_text()), "predictions": read_jsonl(worker_out / "predictions.jsonl"), "latency": read_jsonl(worker_out / "latency.jsonl")}
    (out / "launches.json").write_text(json.dumps(launch_records, indent=2, sort_keys=True) + "\n")
    (out / "run_manifest.json").write_text(json.dumps({"study_id":"R73","split":"validation","routes":[x[0] if x[1] is None else f"{x[0]}_seed{x[1]}" for x in ROUTES],"source":ident,"code_sha256":code_hashes,"model_sha256":{str(s):sha((ROOT/f"results/r40_babi_task03_h1_h2_h3_20261205_r1/C_seed{s}.pkl").read_bytes()) for s in (4101,4102,4103)},"bootstrap_draws":BOOTSTRAP_DRAWS,"bootstrap_seed":BOOTSTRAP_SEED,"hardware":{"platform":platform.platform(),"python":sys.version,"logical_cpus":os.cpu_count()},"test_payload_accessed":False,"task2_train_payload_accessed":False}, indent=2, sort_keys=True)+"\n")
    shared = sorted({r["story_id"] for r in route_results["D"]["predictions"]})
    n = len(shared)
    if n == 0:
        raise SystemExit("zero validation stories; archive preserved")
    ix = bootstrap_indices(n)
    metrics = {}
    route_ids = {name: {(r["story_id"], r["query_index"]): r for r in x["predictions"]} for name, x in route_results.items()}
    for name, result in route_results.items():
        pred = result["predictions"]
        metrics[name] = {"queries": len(pred), "stories": len({r["story_id"] for r in pred}), "accuracy": sum(r["correct"] for r in pred)/len(pred), "unparsed_facts": sum(r["facts_unparsed"] for r in pred), "query_parse_failures": sum(r["query_parse_failed"] for r in pred), "latency_ms":{"p50":float(np.percentile([x["latency_ms"] for x in result["latency"]],50)),"p95":float(np.percentile([x["latency_ms"] for x in result["latency"]],95))}, "startup_worker_seconds":result["wall_seconds"],"model_bytes":result["worker"]["model_artifact_bytes"],"peak_rss_bytes":result["worker"]["peak_rss_bytes"],"imports":result["worker"]["imports"]}
    h2 = {}
    teacher = route_results["D"]
    teacher_map = route_ids["D"]
    for seed in (4101,4102,4103):
        label=f"C_seed{seed}"; c=route_results[label]; cmap=route_ids[label]
        if set(teacher_map) != set(cmap):
            raise SystemExit(f"route coverage mismatch D/{label}; archive preserved")
        qloss=[]; dtime=[]; ctime=[]
        by_story=defaultdict(lambda: {"qloss":[],"dt":[],"ct":[]})
        for key, drow in teacher_map.items():
            crow=cmap[key]
            by_story[key[0]]["qloss"].append(float(drow["correct"])-float(crow["correct"]))
        dlat={(r["story_id"],r["query_index"]):r["latency_ms"] for r in teacher["latency"]}
        clat={(r["story_id"],r["query_index"]):r["latency_ms"] for r in c["latency"]}
        for key in teacher_map:
            by_story[key[0]]["dt"].append(float(dlat[key]));by_story[key[0]]["ct"].append(float(clat[key]))
        qloss=np.array([np.mean(by_story[s]["qloss"]) for s in shared])
        dmeans=np.array([np.mean(by_story[s]["dt"]) for s in shared]); cmeans=np.array([np.mean(by_story[s]["ct"]) for s in shared])
        loss_draw=np.mean(qloss[ix],axis=1)
        speed_draw=np.mean(dmeans[ix],axis=1)/np.mean(cmeans[ix],axis=1)
        quality_ci=percentile_ci(loss_draw); speed_ci=percentile_ci(speed_draw)
        h2[label]={"D_minus_C_loss_pp":100*(metrics["D"]["accuracy"]-metrics[label]["accuracy"]),"quality_loss_ci95_pp":[100*x for x in quality_ci],"D_over_C_mean_query_latency_ratio":float(np.mean(dmeans)/np.mean(cmeans)),"speed_ratio_ci95":speed_ci,"startup_worker_ratio":metrics["D"]["startup_worker_seconds"]/metrics[label]["startup_worker_seconds"],"C_model_bytes":metrics[label]["model_bytes"],"D_model_bytes":D_MODEL_BYTES,"C_peak_rss_bytes":metrics[label]["peak_rss_bytes"],"D_peak_rss_bytes":metrics["D"]["peak_rss_bytes"],"C_attention_free":not any(metrics[label]["imports"][k] for k in ("spacy","torch","transformers")),"speed_draws":speed_draw.tolist(),"quality_loss_draws_pp":(100*loss_draw).tolist()}
    c_labels=[f"C_seed{s}" for s in (4101,4102,4103)]
    avg_delta_by_story=[]
    for sid in shared:
        vals=[]
        for lab in c_labels:
            vals.append(np.mean([float(route_ids[lab][k]["correct"])-float(route_ids["A"][k]["correct"]) for k in route_ids["A"] if k[0]==sid]))
        avg_delta_by_story.append(np.mean(vals))
    h1_draw=np.mean(np.array(avg_delta_by_story)[ix],axis=1)
    h1={"mean_C_minus_A_pp":100*(np.mean([metrics[x]["accuracy"] for x in c_labels])-metrics["A"]["accuracy"]),"paired_story_bootstrap_ci95_pp":[100*x for x in percentile_ci(h1_draw)],"A_accuracy":metrics["A"]["accuracy"],"C_mean_accuracy":float(np.mean([metrics[x]["accuracy"] for x in c_labels]))}
    teacher_gate=metrics["D"]["accuracy"]>=.95
    h1_ready=teacher_gate and metrics["A"]["accuracy"]<.995 and h1["mean_C_minus_A_pp"]>=5 and h1["paired_story_bootstrap_ci95_pp"][0]>0
    h2_ready=teacher_gate and all(v["quality_loss_ci95_pp"][1]<=1 and v["speed_ratio_ci95"][0]>=2 and v["startup_worker_ratio"]>=2 and v["C_model_bytes"]<=v["D_model_bytes"] and v["C_peak_rss_bytes"]<=v["D_peak_rss_bytes"] and v["C_attention_free"] for v in h2.values())
    report={"study_id":"R73","split":"validation","status":"VALIDATION_GATE_PASS" if h2_ready else "NOT_RUN_VALIDATION_GATE","teacher_accuracy_gate":teacher_gate,"H1":{"metrics":h1,"candidate_gate_pass":h1_ready,"status":"READY_FOR_TEST" if h1_ready else ("NOT_INFORMATIVE_CEILING" if metrics["A"]["accuracy"]>=.995 else "NOT_RUN_VALIDATION_GATE")},"H2":{"per_seed":h2,"candidate_gate_pass":h2_ready,"status":"READY_FOR_TEST" if h2_ready else "NOT_RUN_VALIDATION_GATE"},"H3":"NOT_RUN","routes":metrics,"bootstrap":{"draws":BOOTSTRAP_DRAWS,"seed":BOOTSTRAP_SEED,"cluster":"story_id","method":"paired percentile bootstrap of query-mean-per-story quality and mean latency ratios"},"limits":["validation-only; test member remains unopened","within-bAbI cross-task transfer, not template-OOD or natural-document semantics","one CPU host; energy not measured"]}
    # Exclude bootstrap draw arrays from summary; retain them separately for independent audit.
    for val in report["H2"]["per_seed"].values():
        val["speed_draws_file"] = "bootstrap_draws.jsonl"
        val["quality_loss_draws_file"] = "bootstrap_draws.jsonl"
        del val["speed_draws"]
        del val["quality_loss_draws_pp"]
    (out / "analysis.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    with (out / "bootstrap_draws.jsonl").open("w") as f:
        for seed, result in h2.items():
            for i,(speed,loss) in enumerate(zip(result["speed_draws"],result["quality_loss_draws_pp"],strict=True)):
                f.write(json.dumps({"seed":seed,"draw":i,"speed_ratio":speed,"quality_loss_pp":loss},sort_keys=True)+"\n")
        for i,delta in enumerate(h1_draw): f.write(json.dumps({"seed":"H1_mean","draw":i,"C_minus_A":float(delta)},sort_keys=True)+"\n")
    checksum_lines=[]
    for path in sorted(p for p in out.rglob("*") if p.is_file() and p.name!="SHA256SUMS"):
        checksum_lines.append(f"{sha(path.read_bytes())}  {path.relative_to(ROOT).as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(checksum_lines)+"\n")
    print(json.dumps({"study_id":"R73","status":report["status"],"H1":report["H1"]["status"],"H2":report["H2"]["status"],"accuracy":{k:v["accuracy"] for k,v in metrics.items()},"validation_stories":n},sort_keys=True))


if __name__ == "__main__":
    main()
