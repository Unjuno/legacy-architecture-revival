"""R110: gated four-state DFA direct generation and model-assisted selection."""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
import math
import os
import platform
import random
import resource
import statistics
import time
import warnings
from pathlib import Path

import joblib
import numpy as np
import sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
from threadpoolctl import threadpool_info, threadpool_limits

N = 4
ALPHABET = ("a", "b")
WORDS = tuple("".join(bits) for length in range(9)
              for bits in itertools.product(ALPHABET, repeat=length))
DATASET_SEED = 774311
FIT_SEEDS = (17, 23, 41)
TRAIN_N, DEV_N, TEST_N = 4096, 512, 512
BOOTSTRAP_DRAWS = 10000
BOOTSTRAP_SEED = 20261226
PROTOCOL = Path(__file__).resolve().parents[3] / "research/R110_DFA_FAMILY_GENERALIZATION_PREREGISTRATION_20261226.md"


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cpu_model_name():
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "UNKNOWN"


def canonicalize(raw):
    order = [0]
    for state in order:
        for symbol in range(2):
            dest = raw[2 * state + symbol]
            if dest not in order:
                order.append(dest)
    if len(order) != N:
        return None
    remap = {old: new for new, old in enumerate(order)}
    return tuple(remap[raw[2 * old + symbol]] for old in order for symbol in range(2))


def minimal(transitions, accept_mask):
    marked = {(i, j) for i in range(N) for j in range(i + 1, N)
              if ((accept_mask >> i) & 1) != ((accept_mask >> j) & 1)}
    while True:
        add = set()
        for i in range(N):
            for j in range(i + 1, N):
                if (i, j) not in marked and any(
                    tuple(sorted((transitions[2 * i + s], transitions[2 * j + s]))) in marked
                    for s in range(2)
                ):
                    add.add((i, j))
        if not add:
            return len(marked) == 6
        marked |= add


def self_loop_count(transitions):
    return sum(transitions[2 * state + symbol] == state
               for state in range(N) for symbol in range(2))


def build_catalog():
    transitions_seen = set()
    for raw in itertools.product(range(N), repeat=N * 2):
        transitions = canonicalize(raw)
        if transitions is not None:
            transitions_seen.add(transitions)
    structures = []
    for transitions in sorted(transitions_seen):
        loops = self_loop_count(transitions)
        for accept_mask in range(1 << N):
            if minimal(transitions, accept_mask):
                structures.append((transitions, accept_mask, loops))
    return structures


def accepts(transitions, accept_mask, word):
    state = 0
    for char in word:
        state = transitions[2 * state + (char == "b")]
    return (accept_mask >> state) & 1


def equivalent(left, right):
    todo = [(0, 0)]
    seen = {(0, 0)}
    while todo:
        a, b = todo.pop()
        if ((left[1] >> a) & 1) != ((right[1] >> b) & 1):
            return False
        for symbol in range(2):
            pair = (left[0][2 * a + symbol], right[0][2 * b + symbol])
            if pair not in seen:
                seen.add(pair)
                todo.append(pair)
    return True


def grammar_valid(transitions, accept_mask):
    if len(transitions) != 8 or any(type(v) is not int or not 0 <= v < N for v in transitions):
        return False
    if type(accept_mask) is not int or not 0 <= accept_mask < (1 << N):
        return False
    # Valid in R110 means canonical, all four states reachable, and minimal.
    return canonicalize(transitions) == transitions and minimal(transitions, accept_mask)


def deterministic_groups(catalog):
    by_loop = {loops: [] for loops in range(6)}
    for index, (_, _, loops) in enumerate(catalog):
        by_loop[loops].append(index)
    rng = random.Random(DATASET_SEED)
    train_pool = [i for loops in range(2, 6) for i in by_loop[loops]]
    dev_pool = by_loop[1]
    test_pool = by_loop[0]
    train = rng.sample(train_pool, TRAIN_N)
    dev = rng.sample(dev_pool, DEV_N)
    test = rng.sample(test_pool, TEST_N)
    return {"train": sorted(train), "dev": sorted(dev), "test": sorted(test)}, by_loop


def make_row(index, split, catalog):
    transitions, accept_mask, loops = catalog[index]
    row_rng = random.Random(DATASET_SEED + 1000003 * index + 7919)
    word_ids = sorted(row_rng.sample(range(len(WORDS)), 24))
    return {
        "id": f"{split}-{index:05d}",
        "catalog_index": index,
        "self_loops": loops,
        "target": {"transitions": list(transitions), "accept_mask": accept_mask},
        "observations": [[word_id, accepts(transitions, accept_mask, WORDS[word_id])]
                         for word_id in word_ids],
    }


def build_data(stage, out_path, gate_path=None):
    if Path(out_path).exists():
        raise SystemExit(f"refusing to overwrite existing data file: {out_path}")
    catalog = build_catalog()
    groups, by_loop = deterministic_groups(catalog)
    if stage == "test":
        gate = json.loads(Path(gate_path).read_text())
        own_script = Path(__file__).resolve()
        if gate.get("authorized_test") is not True:
            raise SystemExit("refusing test generation: development gate did not authorize it")
        if gate.get("runner_sha256") != sha256(own_script):
            raise SystemExit("refusing test generation: runner changed since dev gate")
        if gate.get("protocol_sha256") != sha256(PROTOCOL):
            raise SystemExit("refusing test generation: protocol changed since dev gate")
        payload = {
            "status": "R110_TEST_GENERATED_AFTER_DEV_GATE",
            "stage": "test", "alphabet": list(ALPHABET), "words": list(WORDS),
            "catalog_size": len(catalog), "dataset_seed": DATASET_SEED,
            "family_definition": "zero transition self-loops",
            "rows": [make_row(index, "test", catalog) for index in groups["test"]],
            "dev_gate_sha256": sha256(gate_path),
        }
    else:
        payload = {
            "status": "R110_TRAIN_DEV_ONLY",
            "stage": "development", "alphabet": list(ALPHABET), "words": list(WORDS),
            "catalog_size": len(catalog), "dataset_seed": DATASET_SEED,
            "family_partition_counts": {str(k): len(v) for k, v in by_loop.items()},
            "train_family": "at least two transition self-loops",
            "dev_family": "exactly one transition self-loop",
            "test_family": "zero transition self-loops; not included in this file",
            "train": [make_row(index, "train", catalog) for index in groups["train"]],
            "dev": [make_row(index, "dev", catalog) for index in groups["dev"]],
        }
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    return {"catalog_size": len(catalog), "by_self_loop_count": {str(k): len(v) for k, v in by_loop.items()},
            "stage": stage, "rows": len(payload.get("rows", [])) if stage == "test" else
            {"train": len(payload["train"]), "dev": len(payload["dev"])}}


def encode_row(row):
    vector = np.zeros(2 * len(WORDS), dtype=np.float32)
    for word_id, label in row["observations"]:
        vector[word_id] = 1.0
        vector[len(WORDS) + word_id] = float(label)
    return vector


def encode_target(target):
    out = np.zeros(36, dtype=np.float32)
    for slot, dest in enumerate(target["transitions"]):
        out[slot * 4 + dest] = 1.0
    for state in range(N):
        out[32 + state] = (target["accept_mask"] >> state) & 1
    return out


def decode_prediction(values):
    transitions = tuple(int(np.argmax(values[slot * 4:(slot + 1) * 4])) for slot in range(8))
    mask = sum((1 << state) for state in range(N) if values[32 + state] >= 0.5)
    return transitions, mask


def outcome_table(catalog):
    transitions = np.asarray([row[0] for row in catalog], dtype=np.uint8)
    masks = np.asarray([row[1] for row in catalog], dtype=np.uint8)
    n = len(catalog)
    state_ids = np.arange(n, dtype=np.int32)
    table = np.zeros((n, len(WORDS)), dtype=np.uint8)
    for word_id, word in enumerate(WORDS):
        states = np.zeros(n, dtype=np.uint8)
        for char in word:
            states = transitions[state_ids, 2 * states + (char == "b")]
        table[:, word_id] = (masks >> states) & 1
    positives = []
    full = (1 << n) - 1
    for word_id in range(len(WORDS)):
        packed = np.packbits(table[:, word_id], bitorder="little")
        positives.append(int.from_bytes(packed.tobytes(), "little") & full)
    return transitions, masks, table, positives, full


def consistent_bits(row, positives, full):
    valid = full
    for word_id, label in row["observations"]:
        positives_for_word = positives[word_id]
        valid &= positives_for_word if label else (full ^ positives_for_word)
        if not valid:
            break
    return valid


def candidate_indices(bits):
    while bits:
        least = bits & -bits
        yield least.bit_length() - 1
        bits ^= least


def evaluate_rows(rows, predictions, catalog, packed, measure_timing=False):
    transitions, masks, table, positives, full = packed
    result_rows = []
    target_ids = {item[:2]: index for index, item in enumerate(catalog)}
    latency = {name: [] for name in ("A_candidate", "B_direct", "C_assisted")}
    for row, proposed in zip(rows, predictions):
        gold = (tuple(row["target"]["transitions"]), int(row["target"]["accept_mask"]))
        qids = np.asarray([q for q, _ in row["observations"]], dtype=np.int32)
        labels = np.asarray([y for _, y in row["observations"]], dtype=np.uint8)

        start = time.perf_counter_ns()
        bits = consistent_bits(row, positives, full)
        count = bits.bit_count()
        ids = list(candidate_indices(bits))
        a_id = ids[0]
        a_pred = (tuple(int(x) for x in transitions[a_id]), int(masks[a_id]))
        if measure_timing:
            latency["A_candidate"].append(time.perf_counter_ns() - start)

        start = time.perf_counter_ns()
        b_pred = decode_prediction(proposed)
        b_valid = grammar_valid(*b_pred)
        b_fit = all(accepts(*b_pred, WORDS[q]) == int(y) for q, y in row["observations"])
        if measure_timing:
            latency["B_direct"].append(time.perf_counter_ns() - start)

        start = time.perf_counter_ns()
        # Rank only grammar-valid candidates consistent with the same observations.
        distances = [sum(int(transitions[i, slot] != b_pred[0][slot]) for slot in range(8)) +
                     sum(int(((masks[i] >> state) & 1) != ((b_pred[1] >> state) & 1)) for state in range(N))
                     for i in ids]
        c_id = ids[int(np.argmin(distances))]
        c_pred = (tuple(int(x) for x in transitions[c_id]), int(masks[c_id]))
        if measure_timing:
            latency["C_assisted"].append(time.perf_counter_ns() - start)

        result_rows.append({
            "id": row["id"], "catalog_index": row["catalog_index"],
            "candidate_count": count, "target_in_candidates": bool(bits & (1 << target_ids[gold])),
            "A_valid": grammar_valid(*a_pred), "A_observed_fit": True,
            "A_equivalent": equivalent(a_pred, gold),
            "B_valid": b_valid, "B_observed_fit": b_fit, "B_equivalent": equivalent(b_pred, gold),
            "C_valid": grammar_valid(*c_pred), "C_observed_fit": all(
                accepts(*c_pred, WORDS[q]) == int(y) for q, y in row["observations"]),
            "C_equivalent": equivalent(c_pred, gold),
            "gold": {"transitions": list(gold[0]), "accept_mask": gold[1]},
            "A": {"transitions": list(a_pred[0]), "accept_mask": a_pred[1]},
            "B": {"transitions": list(b_pred[0]), "accept_mask": b_pred[1]},
            "C": {"transitions": list(c_pred[0]), "accept_mask": c_pred[1]},
        })
    return result_rows, latency


def time_routes(rows, model, packed, rounds=5):
    transitions, masks, _, positives, full = packed
    raw_ns = {name: [] for name in ("A_candidate", "B_direct", "C_assisted")}

    def route_a(row):
        bits = consistent_bits(row, positives, full)
        return (bits & -bits).bit_length() - 1

    def route_b(row):
        proposed = model.predict(encode_row(row)[None, :])[0]
        decoded = decode_prediction(proposed)
        return decoded, grammar_valid(*decoded)

    def route_c(row):
        decoded, _ = route_b(row)
        bits = consistent_bits(row, positives, full)
        ids = list(candidate_indices(bits))
        distances = [sum(int(transitions[i, slot] != decoded[0][slot]) for slot in range(8)) +
                     sum(int(((masks[i] >> state) & 1) != ((decoded[1] >> state) & 1)) for state in range(N))
                     for i in ids]
        return ids[int(np.argmin(distances))]

    for row in rows[:20]:
        route_a(row); route_b(row); route_c(row)
    for _ in range(rounds):
        for row in rows:
            start = time.perf_counter_ns(); route_a(row)
            raw_ns["A_candidate"].append(time.perf_counter_ns() - start)
            start = time.perf_counter_ns(); route_b(row)
            raw_ns["B_direct"].append(time.perf_counter_ns() - start)
            start = time.perf_counter_ns(); route_c(row)
            raw_ns["C_assisted"].append(time.perf_counter_ns() - start)
    summary = {}
    for route, values in raw_ns.items():
        samples = np.asarray(values, dtype=np.float64)
        summary[route] = {"samples": len(values), "median_us": float(np.median(samples) / 1000),
                          "p95_us": float(np.quantile(samples, 0.95) / 1000),
                          "mean_us": float(samples.mean() / 1000), "raw_nanoseconds": values}
    return summary


def bootstrap_ci(deltas, seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    values = np.asarray(deltas, dtype=np.float64)
    indices = rng.integers(0, len(values), size=(BOOTSTRAP_DRAWS, len(values)))
    means = values[indices].mean(axis=1)
    return [float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))]


def summarize_arm(rows, arm, baseline=None):
    valid = sum(r[f"{arm}_valid"] for r in rows)
    eq = sum(r[f"{arm}_equivalent"] for r in rows)
    observed = sum(r.get(f"{arm}_observed_fit", r[f"{arm}_equivalent"]) for r in rows)
    out = {"n": len(rows), "valid": valid, "valid_rate": valid / len(rows),
           "equivalent": eq, "equivalence_rate": eq / len(rows),
           "observed_fit": observed, "observed_fit_rate": observed / len(rows)}
    if baseline:
        delta = [float(r[f"{arm}_equivalent"]) - float(r[f"{baseline}_equivalent"]) for r in rows]
        out["paired_delta_vs_" + baseline] = sum(delta) / len(delta)
        out["paired_delta_ci95_vs_" + baseline] = bootstrap_ci(delta, BOOTSTRAP_SEED)
    return out


def execute_dev(data_path, out_dir):
    phase_start = time.perf_counter()
    process_start_cpu = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
    out_dir = Path(out_dir)
    if (out_dir / "dev_results.json").exists() or (out_dir / "dev_gate.json").exists():
        raise SystemExit("refusing to overwrite existing development results; choose a fresh attempt directory")
    data = json.loads(Path(data_path).read_text())
    if data["status"] != "R110_TRAIN_DEV_ONLY":
        raise SystemExit("dev runner requires train/dev-only data")
    catalog_start = time.perf_counter()
    catalog = build_catalog()
    catalog_seconds = time.perf_counter() - catalog_start
    table_start = time.perf_counter()
    packed = outcome_table(catalog)
    outcome_table_seconds = time.perf_counter() - table_start
    train, dev = data["train"], data["dev"]
    X_train = np.stack([encode_row(row) for row in train])
    Y_train = np.stack([encode_target(row["target"]) for row in train])
    X_dev = np.stack([encode_row(row) for row in dev])
    out_dir.mkdir(parents=True, exist_ok=True)
    models_dir = out_dir / "models"
    models_dir.mkdir(exist_ok=True)
    per_seed = {}
    model_objects = {}
    fit_wall = {}
    with threadpool_limits(limits=1):
        active_threadpools = threadpool_info()
        for seed in FIT_SEEDS:
            model = MLPRegressor(hidden_layer_sizes=(128, 64), activation="relu", solver="adam",
                                 alpha=1e-4, batch_size=128, learning_rate_init=1e-3,
                                 max_iter=80, early_stopping=False, tol=1e-5,
                                 n_iter_no_change=15, random_state=seed)
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", ConvergenceWarning)
                start = time.perf_counter()
                model.fit(X_train, Y_train)
                elapsed = time.perf_counter() - start
            fit_wall[str(seed)] = elapsed
            model_path = models_dir / f"seed_{seed}.joblib"
            if model_path.exists():
                raise SystemExit(f"refusing to overwrite existing model: {model_path}")
            joblib.dump(model, model_path, compress=0)
            model_objects[str(seed)] = model
            predictions = model.predict(X_dev)
            arm_rows, _ = evaluate_rows(dev, predictions, catalog, packed)
            per_seed[str(seed)] = {
                "fit_seconds": elapsed, "n_iter": int(model.n_iter_),
                "coefficient_dtype": str(model.coefs_[0].dtype),
                "loss": float(model.loss_),
                "convergence_warnings": [str(w.message) for w in caught],
                "model_path": str(model_path), "model_sha256": sha256(model_path),
                "A": summarize_arm(arm_rows, "A"),
                "B": summarize_arm(arm_rows, "B", "A"),
                "C": summarize_arm(arm_rows, "C", "A"),
                "rows": arm_rows,
            }
            partial_path = out_dir / f"dev_seed_{seed}.json"
            if partial_path.exists():
                raise SystemExit(f"refusing to overwrite existing partial result: {partial_path}")
            partial_path.write_text(json.dumps(per_seed[str(seed)], indent=2) + "\n")
            process_cpu = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime - process_start_cpu
            peak_kib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            if process_cpu > 1800 or peak_kib > 1024 * 1024:
                raise SystemExit("R110 train/development resource cap exceeded; partial seed archive preserved")
    # The gate is calculated from the fixed development results only.
    all_fit = len(per_seed) == len(FIT_SEEDS)
    mean_b_valid = statistics.mean(v["B"]["valid_rate"] for v in per_seed.values())
    mean_c_gain = statistics.mean(v["C"]["paired_delta_vs_A"] for v in per_seed.values())
    authorized = all_fit and (mean_b_valid >= 0.90 or mean_c_gain >= 0.0)
    run = {
        "status": "R110_DEV_SCREEN_COMPLETE", "registered_commit": os.environ.get("R110_REGISTERED_COMMIT", "UNSET"),
        "data_sha256": sha256(data_path), "runner_sha256": sha256(Path(__file__).resolve()),
        "protocol_sha256": sha256(PROTOCOL), "catalog_size": len(catalog),
        "catalog_cache_bytes": int(packed[2].nbytes), "train_n": len(train), "dev_n": len(dev),
        "catalog_build_seconds": catalog_seconds, "outcome_table_build_seconds": outcome_table_seconds,
        "phase_wall_seconds": time.perf_counter() - phase_start,
        "fit_seeds": list(FIT_SEEDS), "fit_wall_seconds": fit_wall,
        "peak_rss_kib_process": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
        "process_cpu_seconds": float(resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime - process_start_cpu),
        "python": platform.python_version(), "platform": platform.platform(),
        "cpu_model": cpu_model_name(), "visible_cpu_count": os.cpu_count(),
        "numpy": np.__version__, "scikit_learn": sklearn.__version__,
        "threadpool_info_during_limit": active_threadpools,
        "per_seed": per_seed,
    }
    (out_dir / "dev_results.json").write_text(json.dumps(run, indent=2) + "\n")
    gate = {
        "status": "R110_DEV_GATE", "authorized_test": authorized,
        "reason": "all fixed seed fits completed and (mean direct validity >= 0.90 or mean assisted gain >= 0)"
                  if authorized else "development authorization condition not met",
        "runner_sha256": run["runner_sha256"], "protocol_sha256": run["protocol_sha256"],
        "dev_results_sha256": sha256(out_dir / "dev_results.json"),
        "all_seed_fits_complete": all_fit, "mean_B_validity": mean_b_valid,
        "mean_C_delta_vs_A": mean_c_gain,
    }
    (out_dir / "dev_gate.json").write_text(json.dumps(gate, indent=2) + "\n")
    return {"run": run, "gate": gate}


def execute_test(data_path, gate_path, dev_results_path, out_dir):
    phase_start = time.perf_counter()
    process_start_cpu = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
    out_dir = Path(out_dir)
    if (out_dir / "test_metrics.json").exists():
        raise SystemExit("refusing to overwrite existing test results; choose a fresh attempt directory")
    test_data = json.loads(Path(data_path).read_text())
    gate = json.loads(Path(gate_path).read_text())
    dev_results = json.loads(Path(dev_results_path).read_text())
    if test_data["status"] != "R110_TEST_GENERATED_AFTER_DEV_GATE":
        raise SystemExit("test scorer requires gated test data")
    if not gate.get("authorized_test") or test_data["dev_gate_sha256"] != sha256(gate_path):
        raise SystemExit("test gate missing, false, or stale")
    if gate.get("dev_results_sha256") != sha256(dev_results_path):
        raise SystemExit("development result file does not match gate")
    if dev_results["runner_sha256"] != sha256(Path(__file__).resolve()) or \
       dev_results["protocol_sha256"] != sha256(PROTOCOL):
        raise SystemExit("runner or protocol changed since development")
    catalog_start = time.perf_counter()
    catalog = build_catalog()
    catalog_seconds = time.perf_counter() - catalog_start
    table_start = time.perf_counter()
    packed = outcome_table(catalog)
    outcome_table_seconds = time.perf_counter() - table_start
    rows = test_data["rows"]
    X = np.stack([encode_row(row) for row in rows])
    out_dir.mkdir(parents=True, exist_ok=True)
    metrics = {"status": "R110_TEST_SCORED", "test_data_sha256": sha256(data_path),
               "gate_sha256": sha256(gate_path), "n": len(rows), "catalog_size": len(catalog),
               "per_seed": {}, "timing": {}}
    # The scorer loads only models fit and frozen in the development run.
    with threadpool_limits(limits=1):
        for seed in FIT_SEEDS:
            model_path = Path(dev_results_path).parent / "models" / f"seed_{seed}.joblib"
            model = joblib.load(model_path)
            proposed = model.predict(X)
            arm_rows, _ = evaluate_rows(rows, proposed, catalog, packed)
            metrics["per_seed"][str(seed)] = {
                "A": summarize_arm(arm_rows, "A"),
                "B": summarize_arm(arm_rows, "B", "A"),
                "C": summarize_arm(arm_rows, "C", "A"),
                "rows": arm_rows,
                "model_sha256": sha256(model_path),
                "model_bytes": model_path.stat().st_size,
            }
            metrics["timing"][str(seed)] = time_routes(rows, model, packed)
            partial_path = out_dir / f"test_seed_{seed}.json"
            if partial_path.exists():
                raise SystemExit(f"refusing to overwrite existing partial result: {partial_path}")
            partial_path.write_text(json.dumps({"per_seed": metrics["per_seed"][str(seed)],
                                                "timing": metrics["timing"][str(seed)]}, indent=2) + "\n")
            process_cpu = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
            if process_cpu > 1800 or resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > 1024 * 1024:
                raise SystemExit("R110 test resource cap exceeded; partial seed archive preserved")
    metrics["catalog_outcome_table_bytes"] = int(packed[2].nbytes)
    metrics["catalog_build_seconds"] = catalog_seconds
    metrics["outcome_table_build_seconds"] = outcome_table_seconds
    metrics["phase_wall_seconds"] = time.perf_counter() - phase_start
    metrics["peak_rss_kib_process"] = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    metrics["process_cpu_seconds"] = float(resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime - process_start_cpu)
    metrics["python"] = platform.python_version()
    metrics["platform"] = platform.platform()
    metrics["cpu_model"] = cpu_model_name()
    metrics["visible_cpu_count"] = os.cpu_count()
    metrics["numpy"] = np.__version__
    metrics["scikit_learn"] = sklearn.__version__
    (out_dir / "test_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("build-dev")
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("build-test")
    p.add_argument("--gate", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("run-dev")
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p = sub.add_parser("run-test")
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--gate", type=Path, required=True)
    p.add_argument("--dev-results", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "build-dev":
        print(json.dumps(build_data("dev", args.out), indent=2))
    elif args.mode == "build-test":
        print(json.dumps(build_data("test", args.out, args.gate), indent=2))
    elif args.mode == "run-dev":
        result = execute_dev(args.data, args.out_dir)
        print(json.dumps({"gate": result["gate"], "per_seed": {
            seed: {arm: value for arm, value in block.items() if arm in ("A", "B", "C")}
            for seed, block in result["run"]["per_seed"].items()}}, indent=2))
    else:
        result = execute_test(args.data, args.gate, args.dev_results, args.out_dir)
        print(json.dumps({"status": result["status"], "n": result["n"],
                          "per_seed": {seed: {arm: block[arm] for arm in ("A", "B", "C")}
                                      for seed, block in result["per_seed"].items()}}, indent=2))


if __name__ == "__main__":
    main()
