#!/usr/bin/env python3
"""R84 confirmation full-path route timing; inputs-only, never opens gold."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from marker_runtime import answer_query, closure_masks
from serve_mlp import answer, load_model
from features import feature


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def process_vmhwm_kib(pid: int) -> int | None:
    """Linux process-local VmHWM from /proc/<pid>/status."""
    path = Path(f"/proc/{pid}/status")
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("VmHWM:"):
            return int(line.split()[1])
    return None


def input_only(path: Path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if any(set(q) != {"query_id", "query_sha256", "facts", "target"} for q in row["queries"]):
                raise ValueError("confirmation input contains answer metadata")
            yield row


def route_warmup(route: str, rows, model_path: Path | None):
    warm_model = load_model(model_path) if route == "mlp" else None
    for row in rows:
        closure = closure_masks(16, row["edges"]) if route == "marker" else None
        for group in row.get("queries_by_stratum", {}).values():
            for query in group:
                if route == "marker": answer_query(closure, query["facts"], query["target"])
                else: answer(warm_model, feature(row["edges"], query["facts"], query["target"]))
    return warm_model


def run_route(route: str, input_path: Path, output_path: Path, model_path: Path | None, query_ids: dict[str, set[str]] | None = None, preloaded_model=None):
    threadpool_limits(limits=1)
    if route == "mlp" and preloaded_model is None:
        model_load_started = time.perf_counter_ns(); model = load_model(model_path); model_load_ns = time.perf_counter_ns() - model_load_started
    else:
        model = preloaded_model; model_load_ns = 0
    if route == "mlp":
        with np.load(model_path, allow_pickle=False) as archive:
            learned_parameters = sum(int(archive[key].size) for key in archive.files)
            model_state_bytes = sum(int(archive[key].nbytes) for key in archive.files)
    else:
        learned_parameters = 0; model_state_bytes = 0
    parse_ns = closure_ns = feature_ns = query_ns = serialize_ns = 0
    feature_build_ns = 0
    outputs = []
    theory_timings = []
    mechanism_state_bytes = []
    latencies = []
    selected_q = 0
    # Begin before file read so complete-path time includes disk/JSON input.
    total_started = time.perf_counter_ns()
    lines = input_path.read_text(encoding="utf-8").splitlines()
    for line in lines:
        theory_started = time.perf_counter_ns()
        t0 = time.perf_counter_ns(); theory = json.loads(line); parse_ns += time.perf_counter_ns() - t0
        queries = theory["queries"]
        if query_ids is not None:
            allowed = query_ids[theory["theory_id"]]
            queries = [q for q in queries if q["query_id"] in allowed]
            if len(queries) != len(allowed):
                raise ValueError(f"query subset mismatch for {theory['theory_id']}")
        t0 = time.perf_counter_ns(); closure = closure_masks(16, theory["edges"]) if route == "marker" else None; closure_ns += time.perf_counter_ns() - t0
        if route == "marker":
            mechanism_state_bytes.append(sum((mask.bit_length() + 7) // 8 for mask in closure))
        else:
            mechanism_state_bytes.append(model_state_bytes)
        answers = []
        for q in queries:
            t0 = time.perf_counter_ns()
            if route == "marker":
                value = answer_query(closure, q["facts"], q["target"])
            else:
                vector = feature(theory["edges"], q["facts"], q["target"])
                feature_build_ns += time.perf_counter_ns() - t0
                t0 = time.perf_counter_ns()
                value = answer(model, vector)
            query_ns += time.perf_counter_ns() - t0
            answers.append({"query_id": q["query_id"], "prediction": int(value)})
        record = {"theory_id": theory["theory_id"], "answers": answers}
        t0 = time.perf_counter_ns(); outputs.append(json.dumps(record, sort_keys=True, separators=(",", ":"))); serialize_ns += time.perf_counter_ns() - t0
        elapsed = time.perf_counter_ns() - theory_started
        latencies.append(elapsed / 1e6)
        theory_timings.append({"theory_id": theory["theory_id"], "elapsed_ns": elapsed, "query_count": len(answers)})
        selected_q += len(answers)
    output_path.write_text("\n".join(outputs) + "\n", encoding="utf-8")
    timing_path = output_path.with_suffix(output_path.suffix + ".timings.jsonl")
    timing_path.write_text("".join(json.dumps(x, sort_keys=True, separators=(",", ":")) + "\n" for x in theory_timings), encoding="utf-8")
    total_ns = time.perf_counter_ns() - total_started
    peak_rss_internal = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {"route": route, "queries": selected_q, "total_ns": total_ns, "throughput_queries_per_s": selected_q / (total_ns / 1e9), "per_theory_latency_ms": latencies, "median_theory_latency_ms": statistics.median(latencies), "p95_theory_latency_ms": float(np.quantile(latencies,.95)), "model_load_ns_outside_request": model_load_ns, "learned_parameters": learned_parameters, "model_state_bytes": model_state_bytes, "mechanism_state_bytes_mean": float(np.mean(mechanism_state_bytes)), "mechanism_state_bytes_max": max(mechanism_state_bytes), "parse_ns": parse_ns, "closure_ns": closure_ns, "feature_build_ns": feature_build_ns, "query_execution_ns": query_ns, "serialize_ns": serialize_ns, "peak_rss_ru_maxrss_kib": peak_rss_internal, "output_sha256": sha(output_path), "timings_path": str(timing_path), "timings_sha256": sha(timing_path), "model_load_outside_path": route == "mlp"}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", type=Path, required=True)
    p.add_argument("--marker-output", type=Path, required=True)
    p.add_argument("--mlp-output", type=Path, required=True)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--timing-subsets", type=Path, required=True)
    p.add_argument("--q", type=int, choices=[1, 16, 64, 256], required=True)
    p.add_argument("--worker", choices=["marker", "mlp"])
    p.add_argument("--output", type=Path)
    p.add_argument("--model-seed", type=int, choices=[17,29,43])
    p.add_argument("--models", type=Path, nargs=3)
    p.add_argument("--repeats", type=int, default=7)
    p.add_argument("--dev-warmup", type=Path)
    a = p.parse_args()
    sidecars = [json.loads(x) for x in a.timing_subsets.read_text(encoding="utf-8").splitlines()]
    query_ids = {row["theory_id"]: set(row["query_ids_by_q"][str(a.q)]) for row in sidecars}
    if a.worker:
        if a.output is None:
            raise SystemExit("--output required in worker mode")
        result = run_route(a.worker, a.inputs, a.output, a.model if a.worker == "mlp" else None, query_ids)
        if a.worker == "mlp": result["route"] = f"mlp_seed{a.model_seed}"
        result["pid"] = os.getpid()
        result["process_start"] = "exec"
        print(json.dumps(result, sort_keys=True), flush=True)
        sys.stdin.readline()  # parent samples VmHWM after request completion, then releases the process
        return
    if a.dev_warmup is None:
        raise SystemExit("--dev-warmup is required")
    warm_rows = [json.loads(x) for x in a.dev_warmup.read_text(encoding="utf-8").splitlines()[:20]]
    if len(warm_rows) != 20:
        raise SystemExit("development warmup must contain at least 20 theories")
    results = []
    if a.models is None or len(a.models) != 3:
        raise SystemExit("--models must specify seed 17, 29, and 43 checkpoints")
    jobs = [("marker", None, a.marker_output)] + [("mlp", seed, a.mlp_output.with_name(f"{a.mlp_output.stem}_seed{seed}{a.mlp_output.suffix}")) for seed in (17,29,43)]
    base_order = jobs if a.q in (1,64) else list(reversed(jobs))
    for repeat in range(a.repeats):
        order = base_order if repeat % 2 == 0 else list(reversed(base_order))
        for route, seed, _target in order:
            # Validate and warm each method on the fixed development-only prefix.
            model_path = a.models[{17:0,29:1,43:2}[seed]] if route == "mlp" else None
            route_warmup(route, warm_rows, model_path)
        for route, seed, target in order:
            rep_target = target.with_name(f"{target.stem}_rep{repeat:02d}{target.suffix}") if a.repeats > 1 else target
            model_path = a.models[{17:0,29:1,43:2}[seed]] if route == "mlp" else None
            command = [sys.executable, str(Path(__file__).resolve()), "--inputs", str(a.inputs), "--timing-subsets", str(a.timing_subsets), "--q", str(a.q), "--worker", route, "--output", str(rep_target), "--marker-output", str(a.marker_output), "--mlp-output", str(a.mlp_output), "--model", str(model_path or a.models[0]), "--report", str(a.report)]
            if route == "mlp": command += ["--model-seed", str(seed)]
            child = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            line = child.stdout.readline()
            if not line:
                stderr = child.stderr.read(); child.wait(); raise RuntimeError(f"route worker failed: {stderr}")
            row = json.loads(line)
            row["peak_rss_vmhwm_kib"] = process_vmhwm_kib(row["pid"])
            row["rss_crosscheck_abs_diff_kib"] = abs(row["peak_rss_vmhwm_kib"] - row["peak_rss_ru_maxrss_kib"]) if row["peak_rss_vmhwm_kib"] is not None else None
            child.stdin.write("continue\n"); child.stdin.flush(); child.stdin.close(); child.wait()
            if child.returncode != 0: raise RuntimeError("route worker exit failure")
            row["repeat"] = repeat; row["output_path"] = str(rep_target); results.append(row)
    report = {"status": "ROUTE_TIMING_ONLY_UNSCORED", "input_sha256": sha(a.inputs), "timing_subset_sha256": sha(a.timing_subsets), "Q": a.q, "repeats": a.repeats, "gold_opened": False, "model_seeds": [17,29,43], "process_start_policy": "development-warmed OS page cache; fresh exec worker per route", "rss_semantics": "per-exec worker VmHWM sampled post-request by parent and cross-checked with ru_maxrss", "results": results}
    report["timing_sha256_by_route_repeat"] = {f"{row['route']}_{row['repeat']}": row["timings_sha256"] for row in results}
    report["memory_measurement"] = "per-worker high-water RSS"
    a.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
