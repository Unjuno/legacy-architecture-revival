#!/usr/bin/env python3
"""HRR one-hop associative-memory H3 screen (project-generated episodes)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import subprocess
import sys
import time
from pathlib import Path

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_var] = "1"

import numpy as np
import scipy
from scipy.sparse import csr_matrix
import sklearn
from threadpoolctl import threadpool_limits
from sklearn.neural_network import MLPClassifier

threadpool_limits(limits=1)

E, R = 16, 4
D = 1024
FACT_COUNTS = (1, 2, 4, 8, 16, 32)
HRR_SEEDS = (17, 23, 29)
MLP_SEEDS = (11, 22, 33)
HIDDEN_CANDIDATES = (64, 128, 256)
FEATURES = E * R * E + E * R


def conv(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.fft.irfft(np.fft.rfft(a) * np.fft.rfft(b), n=len(a)).astype(np.float32)


def corr(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.fft.irfft(np.conj(np.fft.rfft(a)) * np.fft.rfft(b), n=len(a)).astype(np.float32)


def random_codebook(seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    ent = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), size=(E, D)) / np.sqrt(D)
    rel = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), size=(R, D)) / np.sqrt(D)
    return ent.astype(np.float32), rel.astype(np.float32)


def generate_episode(rng: np.random.Generator, n_facts: int, q_count: int) -> dict:
    keys = [(s, r) for s in range(E) for r in range(R)]
    chosen = rng.choice(len(keys), size=n_facts, replace=False)
    objects = rng.integers(0, E, size=n_facts)
    facts = [[*keys[i], int(o)] for i, o in zip(chosen, objects)]
    qids = rng.choice(n_facts, size=min(q_count, n_facts), replace=False)
    queries = [[facts[i][0], facts[i][1], facts[i][2]] for i in qids]
    return {"facts": facts, "queries": queries, "n_facts": n_facts}


def episode_stream(seed: int, counts: tuple[int, ...], per_count: int, q_count: int = 4):
    rng = np.random.default_rng(seed)
    for n in counts:
        for _ in range(per_count):
            yield generate_episode(rng, n, q_count)


def sparse_rows(episodes: list[dict]) -> tuple[csr_matrix, np.ndarray, list[tuple[int, int]]]:
    indptr = [0]
    indices: list[int] = []
    y: list[int] = []
    episode_rows: list[tuple[int, int]] = []
    for ei, ep in enumerate(episodes):
        base = sorted((int(s) * R + int(r)) * E + int(o) for s, r, o in ep["facts"])
        for qi, (s, r, answer) in enumerate(ep["queries"]):
            indices.extend(base)
            indices.append(E * R * E + int(s) * R + int(r))
            indptr.append(len(indices))
            y.append(int(answer))
            episode_rows.append((ei, qi))
    data = np.ones(len(indices), dtype=np.float32)
    x = csr_matrix((data, np.array(indices, dtype=np.int32), np.array(indptr, dtype=np.int32)), shape=(len(y), FEATURES))
    return x, np.asarray(y, dtype=np.int64), episode_rows


def hrr_episode(ent: np.ndarray, rel: np.ndarray, ep: dict) -> list[int]:
    memory = np.zeros(D, dtype=np.float32)
    for s, r, o in ep["facts"]:
        key = conv(ent[s], rel[r])
        memory += conv(key, ent[o])
    predictions = []
    for s, r, _ in ep["queries"]:
        cue = conv(ent[s], rel[r])
        estimate = corr(cue, memory)
        sims = ent @ estimate
        predictions.append(int(np.argmax(sims)))
    return predictions


def dict_episode(ep: dict) -> list[int]:
    memory = {(s, r): o for s, r, o in ep["facts"]}
    return [int(memory[(s, r)]) for s, r, _ in ep["queries"]]


def episode_accuracy(pred: list[int], ep: dict) -> float:
    gold = [int(q[2]) for q in ep["queries"]]
    return float(np.mean(np.asarray(pred) == np.asarray(gold)))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def bootstrap_mean_ci(values: np.ndarray, seed: int, reps: int = 5000) -> list[float]:
    rng = np.random.default_rng(seed)
    n = len(values)
    means = np.empty(reps)
    for i in range(reps):
        means[i] = values[rng.integers(0, n, size=n)].mean()
    return [float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))]


def bootstrap_diff_ci(a: np.ndarray, b: np.ndarray, seed: int, reps: int = 5000) -> list[float]:
    rng = np.random.default_rng(seed)
    n = a.shape[1]
    diffs = np.empty(reps)
    for i in range(reps):
        ix = rng.integers(0, n, size=n)
        diffs[i] = a[:, ix].mean() - b[:, ix].mean()
    return [float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975))]


def bootstrap_ratio_ci(numerator: np.ndarray, denominator: np.ndarray, seed: int, reps: int = 5000) -> list[float]:
    rng = np.random.default_rng(seed)
    values = np.empty(reps)
    for i in range(reps):
        a = numerator[rng.integers(0, len(numerator), size=len(numerator))].mean()
        b = denominator[rng.integers(0, len(denominator), size=len(denominator))].mean()
        values[i] = a / b
    return [float(np.quantile(values, 0.025)), float(np.quantile(values, 0.975))]


def smoke() -> dict:
    ent, rel = random_codebook(91)
    triple = {"facts": [[2, 1, 7]], "queries": [[2, 1, 7]], "n_facts": 1}
    prediction = hrr_episode(ent, rel, triple)
    assert prediction == [7], prediction
    assert dict_episode(triple) == [7]
    episodes = [generate_episode(np.random.default_rng(i), n, 4) for i, n in enumerate(FACT_COUNTS)]
    x, y, rows = sparse_rows(episodes)
    assert x.shape == (sum(min(4, n) for n in FACT_COUNTS), FEATURES)
    assert len(y) == len(rows) and np.all(x.data == 1)
    return {"status": "PASS_MECHANICS_ONLY", "single_triple_hrr": prediction[0], "sparse_shape": list(x.shape), "fact_counts": list(FACT_COUNTS)}


def metrics_worker(method: str, model_path: str, episodes_path: str, out_path: str) -> None:
    episodes = [json.loads(line) for line in Path(episodes_path).read_text().splitlines()]
    model_data = json.loads(Path(model_path).read_text())
    if method == "hrr":
        ent = np.load(model_data["entity_codebook"])
        rel = np.load(model_data["relation_codebook"])
        pred_fn = lambda ep: hrr_episode(ent, rel, ep)
    elif method == "dict":
        pred_fn = dict_episode
    elif method.startswith("mlp"):
        from joblib import load
        clf = load(model_data[method])
        def pred_fn(ep):
            x, _, _ = sparse_rows([ep])
            return clf.predict(x).astype(int).tolist()
    else:
        raise ValueError(method)
    rows = []
    for ei, ep in enumerate(episodes):
        pred = pred_fn(ep)
        truth = [int(q[2]) for q in ep["queries"]]
        rows.append({"episode": ei, "n_facts": ep["n_facts"], "correct": sum(a == b for a, b in zip(pred, truth)), "n_queries": len(truth), "predictions": pred})
    Path(out_path).write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n")
    peak_kib = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps({"method": method, "episodes": len(episodes), "peak_rss_kib": peak_kib}))


def run(outdir: Path, registered_commit: str) -> dict:
    if outdir.exists() and any(outdir.iterdir()):
        raise FileExistsError(f"refusing to overwrite non-empty output directory: {outdir}")
    status = subprocess.check_output(["git", "status", "--porcelain"], text=True).strip()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if status:
        raise RuntimeError("refusing confirmatory run with dirty worktree")
    if head != registered_commit:
        raise RuntimeError(f"registered commit mismatch: expected {registered_commit}, got {head}")
    outdir.mkdir(parents=True, exist_ok=True)
    cache = outdir / "working"
    cache.mkdir()
    train_eps = list(episode_stream(101, FACT_COUNTS, 2000))
    val_eps = list(episode_stream(103, FACT_COUNTS, 1000))
    val_dict_accuracy = float(np.mean([
        episode_accuracy(dict_episode(ep), ep) for ep in val_eps if ep["n_facts"] == 16
    ]))
    for name, rows in (("train", train_eps), ("validation", val_eps)):
        (cache / f"{name}.jsonl").write_text("\n".join(json.dumps(x, separators=(",", ":")) for x in rows) + "\n")
    tx, ty, _ = sparse_rows(train_eps)
    vx, vy, vrows = sparse_rows(val_eps)
    models = {}
    for i, seed in enumerate(HRR_SEEDS):
        ent, rel = random_codebook(seed)
        ent_path, rel_path = cache / f"entities_{seed}.npy", cache / f"relations_{seed}.npy"
        np.save(ent_path, ent); np.save(rel_path, rel)
        if i == 0:
            models["entity_codebook"] = str(ent_path)
            models["relation_codebook"] = str(rel_path)
    # Validate HRR at the predeclared dimensions and fit candidate MLPs.
    val_accuracy = {}
    val_accuracy_16 = {}
    val_fact_counts = np.asarray([val_eps[e]["n_facts"] for e, _ in vrows])
    val16_mask = val_fact_counts == 16
    mlp_objects = {}
    mlp_fit_start = time.perf_counter()
    for hidden in HIDDEN_CANDIDATES:
        seed_acc = []
        seed_acc_16 = []
        for seed in MLP_SEEDS:
            clf = MLPClassifier(hidden_layer_sizes=(hidden,), activation="relu", solver="adam", alpha=1e-4,
                                batch_size=256, learning_rate_init=1e-3, max_iter=80,
                                early_stopping=True, validation_fraction=0.1, n_iter_no_change=6,
                                random_state=seed)
            clf.fit(tx, ty)
            val_pred = clf.predict(vx)
            seed_acc.append(float(np.mean(val_pred == vy)))
            seed_acc_16.append(float(np.mean(val_pred[val16_mask] == vy[val16_mask])))
            mlp_objects[(hidden, seed)] = clf
        val_accuracy[str(hidden)] = float(np.mean(seed_acc))
        val_accuracy_16[str(hidden)] = float(np.mean(seed_acc_16))
    chosen_hidden = min(HIDDEN_CANDIDATES, key=lambda h: (-val_accuracy_16[str(h)], h))
    if val_accuracy_16[str(chosen_hidden)] < 0.95 or val_dict_accuracy < 1.0:
        summary = {
            "status": "NOT_RUN",
            "reason": "validation-selected MLP baseline below 95% or exact dictionary below 100% on the primary 16-fact condition; confirmatory test split was not generated or scored",
            "mlp_selected_hidden": chosen_hidden,
            "mlp_validation_accuracy_by_hidden": val_accuracy,
            "mlp_validation_accuracy_16facts_by_hidden": val_accuracy_16,
            "exact_dict_validation_accuracy_16facts": val_dict_accuracy,
            "train_episodes": len(train_eps),
            "validation_episodes": len(val_eps),
            "test_generated": False,
            "protocol_commit": registered_commit,
            "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "sklearn": sklearn.__version__, "platform": platform.platform(), "cpu_model": cpu_model(), "threads": 1},
        }
        (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        checks = [f"{sha256(p)}  {p.relative_to(outdir).as_posix()}" for p in sorted(outdir.rglob("*")) if p.is_file() and p.name != "SHA256SUMS"]
        (outdir / "SHA256SUMS").write_text("\n".join(checks) + "\n")
        print(json.dumps(summary, indent=2))
        return summary
    # Refit the selected architecture on train + validation, preserving three seeds.
    fx = csr_matrix(np.vstack([tx.toarray(), vx.toarray()]), dtype=np.float32)
    fy = np.concatenate([ty, vy])
    for seed in MLP_SEEDS:
        clf = MLPClassifier(hidden_layer_sizes=(chosen_hidden,), activation="relu", solver="adam", alpha=1e-4,
                            batch_size=256, learning_rate_init=1e-3, max_iter=80,
                            early_stopping=True, validation_fraction=0.1, n_iter_no_change=6,
                            random_state=seed)
        clf.fit(fx, fy)
        model_path = cache / f"mlp_{seed}.joblib"
        from joblib import dump
        dump(clf, model_path)
        models[f"mlp{seed}"] = str(model_path)
    mlp_training_elapsed_s = time.perf_counter() - mlp_fit_start
    test_eps = list(episode_stream(20261204, FACT_COUNTS, 2000))
    (cache / "test.jsonl").write_text("\n".join(json.dumps(x, separators=(",", ":")) for x in test_eps) + "\n")
    model_path = cache / "model_paths.json"
    model_path.write_text(json.dumps(models, indent=2) + "\n")
    test_path = cache / "test.jsonl"
    worker_results = {}
    for method in ["hrr", "dict", *[f"mlp{seed}" for seed in MLP_SEEDS]]:
        pred_file = outdir / f"predictions_{method}.jsonl"
        cmd = [sys.executable, __file__, "--worker", method, str(model_path), str(test_path), str(pred_file)]
        proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
        worker_results[method] = json.loads(proc.stdout.strip().splitlines()[-1])
    hrr_seed_acc, mlp_seed_acc, dict_correct = [], [], None
    per_size = {}
    for method in ["hrr", "dict", *[f"mlp{seed}" for seed in MLP_SEEDS]]:
        rows = [json.loads(line) for line in (outdir / f"predictions_{method}.jsonl").read_text().splitlines()]
        counts = {n: [0, 0] for n in FACT_COUNTS}
        for row in rows:
            counts[row["n_facts"]][0] += row["correct"]
            counts[row["n_facts"]][1] += row["n_queries"]
        per_size[method] = {str(n): c[0] / c[1] for n, c in counts.items()}
        if method == "hrr": hrr_seed_acc.append(np.array([r["correct"] / r["n_queries"] for r in rows]))
        elif method.startswith("mlp"): mlp_seed_acc.append(np.array([r["correct"] / r["n_queries"] for r in rows]))
        else: dict_correct = np.array([r["correct"] / r["n_queries"] for r in rows])
    # All HRR codebook seeds use the same frozen test set.
    for seed in HRR_SEEDS[1:]:
        temp_model = cache / f"model_paths_{seed}.json"
        temp_model.write_text(json.dumps({"entity_codebook": str(cache / f"entities_{seed}.npy"), "relation_codebook": str(cache / f"relations_{seed}.npy")}, indent=2))
        pred_file = outdir / f"predictions_hrr{seed}.jsonl"
        proc = subprocess.run([sys.executable, __file__, "--worker", "hrr", str(temp_model), str(test_path), str(pred_file)], check=True, capture_output=True, text=True)
        worker_results[f"hrr{seed}"] = json.loads(proc.stdout.strip().splitlines()[-1])
        rows = [json.loads(line) for line in pred_file.read_text().splitlines()]
        hrr_seed_acc.append(np.array([r["correct"] / r["n_queries"] for r in rows]))
    # Focus on 16-fact episodes; bootstrap entire episodes to respect within-memory query dependence.
    indices = [i for i, ep in enumerate(test_eps) if ep["n_facts"] == 16]
    hrr = np.stack(hrr_seed_acc)[:, indices]
    mlp = np.stack(mlp_seed_acc)[:, indices]
    exact = dict_correct[indices]
    hrr_mean = float(hrr.mean()); mlp_mean = float(mlp.mean()); diff_ci = bootstrap_diff_ci(hrr, mlp, 20261205)
    hrr_ci = bootstrap_mean_ci(hrr.mean(axis=0), 20261206)
    mlp_ci = bootstrap_mean_ci(mlp.mean(axis=0), 20261207)
    exact_ci = bootstrap_mean_ci(exact, 20261208)
    # End-to-end timing, 5 repeats over the same 100 held-out episodes per method.
    bench_eps = [test_eps[i] for i in indices[:100]]
    timing = {}
    ent_bench, rel_bench = random_codebook(HRR_SEEDS[0])
    from joblib import load
    mlp_bench = load(models[f"mlp{MLP_SEEDS[0]}"])
    for method in ("hrr", "mlp", "dict"):
        samples = []
        for ep in bench_eps[:10]:
            if method == "hrr": _ = hrr_episode(ent_bench, rel_bench, ep)
            elif method == "dict": _ = dict_episode(ep)
            else:
                x, _, _ = sparse_rows([ep]); _ = mlp_bench.predict(x)
        for _ in range(7):
            start = time.perf_counter_ns(); qn = 0
            for ep in bench_eps:
                if method == "hrr":
                    p = hrr_episode(ent_bench, rel_bench, ep)
                elif method == "dict": p = dict_episode(ep)
                else:
                    x, _, _ = sparse_rows([ep]); p = mlp_bench.predict(x).astype(int).tolist()
                qn += len(ep["queries"])
            samples.append((time.perf_counter_ns() - start) / qn / 1000)
        timing[method] = {"per_query_us_median": float(np.median(samples)), "repeats_us_per_query": samples}
    speed_ratio = timing["mlp"]["per_query_us_median"] / timing["hrr"]["per_query_us_median"]
    speed_ci = bootstrap_ratio_ci(np.asarray(timing["mlp"]["repeats_us_per_query"]), np.asarray(timing["hrr"]["repeats_us_per_query"]), 20261209)
    hrr_bytes = E * D * 4 + R * D * 4
    mlp_bytes = sum(a.nbytes for a in (*mlp_bench.coefs_, *mlp_bench.intercepts_))
    hrr_serialized_bytes = Path(models["entity_codebook"]).stat().st_size + Path(models["relation_codebook"]).stat().st_size
    mlp_serialized_bytes = Path(models[f"mlp{MLP_SEEDS[0]}"]).stat().st_size
    if val_accuracy_16[str(chosen_hidden)] < 0.95 or exact.mean() < 1.0:
        decision = "NOT_RUN"
    elif hrr_ci[0] >= 0.95 and diff_ci[0] > -0.01 and speed_ci[0] >= 2 and hrr_bytes <= mlp_bytes:
        decision = "PASS"
    elif hrr_ci[1] < 0.95 or diff_ci[1] < -0.01 or speed_ci[1] < 2:
        decision = "FAIL"
    else:
        decision = "UNCERTAIN"
    summary = {
        "status": decision,
        "primary_condition_facts": 16,
        "n_test_episodes_primary": len(indices),
        "queries_per_primary_episode": 4,
        "hrr_accuracy_mean": hrr_mean,
        "hrr_accuracy_bootstrap_95_ci": hrr_ci,
        "mlp_accuracy_mean": mlp_mean,
        "mlp_accuracy_bootstrap_95_ci": mlp_ci,
        "paired_hrr_minus_mlp_95_ci": diff_ci,
        "primary_accuracy_by_seed": {
            **{f"hrr_{seed}": float(arr[indices].mean()) for seed, arr in zip(HRR_SEEDS, hrr_seed_acc)},
            **{f"mlp_{seed}": float(arr[indices].mean()) for seed, arr in zip(MLP_SEEDS, mlp_seed_acc)},
            "exact_dict": float(exact.mean()),
        },
        "exact_dict_accuracy": float(exact.mean()),
        "exact_dict_bootstrap_95_ci": exact_ci,
        "mlp_selected_hidden": chosen_hidden,
        "mlp_validation_accuracy_by_hidden": val_accuracy,
        "mlp_validation_accuracy_16facts_by_hidden": val_accuracy_16,
        "exact_dict_validation_accuracy_16facts": val_dict_accuracy,
        "accuracy_by_fact_count": per_size,
        "timing": timing,
        "mlp_over_hrr_speed_ratio": speed_ratio,
        "mlp_over_hrr_speed_ratio_bootstrap_95_ci": speed_ci,
        "hrr_persistent_codebook_bytes": hrr_bytes,
        "hrr_serialized_codebook_bytes": hrr_serialized_bytes,
        "mlp_persistent_parameter_bytes": mlp_bytes,
        "mlp_serialized_model_bytes": mlp_serialized_bytes,
        "mlp_training_elapsed_s": mlp_training_elapsed_s,
        "worker_peak_rss_kib": worker_results,
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "sklearn": sklearn.__version__, "platform": platform.platform(), "cpu_model": cpu_model(), "threads": 1, "D": D, "entities": E, "relations": R},
        "protocol_commit": registered_commit,
        "train_episodes": len(train_eps), "validation_episodes": len(val_eps), "test_episodes": len(test_eps),
        "per_episode_memory_bytes": {"hrr_vector": D * 4, "exact_dict_approx_ids_at_16_facts": 16 * 3 * 8, "mlp_sparse_query_row_estimate_at_16_facts": 17 * 8 + 8},
        "notes": "Peak RSS per worker includes loaded test corpus and process imports; persistent bytes are parameter/codebook counts. HRR timing loads its codebook once, and memory construction is included for each episode.",
    }
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    for p in cache.glob("*.jsonl"):
        summary.setdefault("input_sha256", {})[p.name] = sha256(p)
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    checks = []
    for p in sorted(outdir.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS":
            checks.append(f"{sha256(p)}  {p.relative_to(outdir).as_posix()}")
    (outdir / "SHA256SUMS").write_text("\n".join(checks) + "\n")
    print(json.dumps(summary, indent=2))
    return summary


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--run", nargs=2, metavar=("OUTDIR", "REGISTERED_COMMIT"))
    p.add_argument("--worker", nargs=4, metavar=("METHOD", "MODEL_JSON", "EPISODES_JSONL", "OUTPUT_JSONL"))
    args = p.parse_args()
    if args.smoke: print(json.dumps(smoke(), indent=2))
    elif args.worker: metrics_worker(*args.worker)
    elif args.run: run(Path(args.run[0]), args.run[1])
    else: p.error("choose --smoke, --worker, or --run")


if __name__ == "__main__":
    main()
