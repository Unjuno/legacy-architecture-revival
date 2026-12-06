#!/usr/bin/env python3
"""R36 fresh-seed coordinator for native SHRUTI-inspired state representations."""
from __future__ import annotations

import hashlib
import itertools
import json
import os
import platform
import random
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEEDS = (2203, 2309, 2411, 2503, 2609, 2707, 2801, 2903, 3001, 3109)
SIZES = (1000, 10000)
WORKERS = (2, 4)
PREDICATES = 256
ENTITIES = 256
QUERY_COUNT = 512
HUB_IDS = frozenset(range(64, 192))
TIMEOUT_SECONDS = 300


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_kb(seed: int, size: int, depth: int, stratum: str) -> dict:
    rng = random.Random(seed * 1000003 + size * 97 + depth * 17 + (1 if stratum == "hub" else 0))
    width = PREDICATES // depth
    layers = [range(i * width, (i + 1) * width) for i in range(depth)]
    edges = [(p, q) for li, left in enumerate(layers)
             for right in layers[li + 1:] for p in left for q in right]
    if stratum == "hub":
        edges = [(p, q) for p, q in edges if p in HUB_IDS or q in HUB_IDS]
    if len(edges) < size:
        raise RuntimeError(f"rule capacity failure {seed=} {size=} {depth=} {stratum=}")
    rules = sorted(rng.sample(edges, size))
    facts = sorted(rng.sample(list(itertools.product(range(PREDICATES), range(ENTITIES))), size))
    queries = rng.sample(list(itertools.product(range(PREDICATES), range(ENTITIES))), QUERY_COUNT)
    return {"seed": seed, "size": size, "depth": depth, "stratum": stratum,
            "rules": rules, "facts": facts, "queries": queries}


def write_input(kb: dict, path: Path) -> None:
    lines = [f"META\t{kb['seed']}\t{kb['size']}\t{kb['depth']}\t{kb['stratum']}\n"]
    lines.extend(f"R\t{p}\t{q}\n" for p, q in kb["rules"])
    lines.extend(f"F\t{p}\t{e}\n" for p, e in kb["facts"])
    lines.extend(f"Q\t{p}\t{e}\n" for p, e in kb["queries"])
    path.write_text("".join(lines), encoding="ascii")


def proc_rss_kib(pid: int) -> int:
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except (FileNotFoundError, PermissionError, ProcessLookupError, ValueError):
        pass
    return 0


def launch(binary: Path, method: str, workers: int, input_path: Path, cpus: list[int]) -> dict:
    command = [str(binary), method, str(workers), str(input_path), ",".join(map(str, cpus))]
    started = time.perf_counter()
    proc = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, start_new_session=True)
    peak = proc_rss_kib(proc.pid)
    sample_count = 1
    while True:
        try:
            stdout, stderr = proc.communicate(timeout=0.005)
            break
        except subprocess.TimeoutExpired:
            peak = max(peak, proc_rss_kib(proc.pid))
            sample_count += 1
            if time.perf_counter() - started > TIMEOUT_SECONDS:
                os.killpg(proc.pid, signal.SIGTERM)
                try:
                    stdout, stderr = proc.communicate(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    stdout, stderr = proc.communicate()
                raise TimeoutError(f"{method} exceeded {TIMEOUT_SECONDS}s: {stderr[-2000:]}")
    wall = time.perf_counter() - started
    peak = max(peak, proc_rss_kib(proc.pid))
    if proc.returncode:
        raise RuntimeError(f"{method} rc={proc.returncode}: {stderr[-3000:]}")
    result = json.loads(stdout)
    result["complete_path_seconds"] = wall
    result["sampled_peak_rss_kib"] = peak
    result["process_max_rss_kib"] = int(result["process_max_rss_kib"])
    result["peak_rss_kib"] = max(peak, result["process_max_rss_kib"])
    result["rss_endpoint_rule"] = "max(sampled_peak_rss_kib, process_max_rss_kib)"
    result["rss_sampling_target_ms"] = 5
    result["rss_sampling_samples"] = sample_count
    result["input_bytes"] = input_path.stat().st_size
    result["affinity_cpus"] = cpus
    return result


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("commit")
    args = parser.parse_args()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != args.commit or dirty:
        raise RuntimeError(f"clean frozen commit required: {head=} {dirty=}")
    if args.run.exists() and any(args.run.iterdir()):
        raise FileExistsError(args.run)
    cpus = sorted(os.sched_getaffinity(0))[:5] if hasattr(os, "sched_getaffinity") else []
    args.run.mkdir(parents=True, exist_ok=True)
    input_dir = args.run / "inputs"
    input_dir.mkdir()
    source = ROOT / "experiments/shruti_cm5/native_runtime_r36.cpp"
    source_copy = args.run / "native_runtime_r36.cpp"
    source_copy.write_bytes(source.read_bytes())
    binary = args.run / "native_runtime_r36"
    build_command = ["g++", "-O3", "-std=c++20", "-pthread", str(source), "-lcrypto", "-o", str(binary)]
    build_started = time.perf_counter()
    build = subprocess.run(build_command, cwd=ROOT, text=True, capture_output=True)
    build_seconds = time.perf_counter() - build_started
    build_log = args.run / "build.log"
    build_log.write_text("COMMAND: " + " ".join(build_command) + "\nSTDOUT:\n" + build.stdout + "\nSTDERR:\n" + build.stderr)
    build_record = {"status": "PASS" if build.returncode == 0 else "FAIL", "returncode": build.returncode,
                    "seconds_offline": build_seconds, "command": build_command,
                    "binary_sha256": sha(binary) if binary.exists() else None,
                    "source_sha256": sha(source), "gxx_version": subprocess.check_output(["g++", "--version"], text=True).splitlines()[0],
                    "openssl_version": subprocess.check_output(["pkg-config", "--modversion", "openssl"], text=True).strip()}
    (args.run / "build.json").write_text(json.dumps(build_record, indent=2) + "\n")
    if build.returncode:
        raise RuntimeError("native build failed; build.log and build.json preserved")

    theories = {}
    for seed, size in itertools.product(SEEDS, SIZES):
        for depth, stratum in ((4, "balanced"), (16, "balanced"), (16, "hub")):
            kb = make_kb(seed, size, depth, stratum)
            key = (seed, size, depth, stratum)
            path = input_dir / f"s{seed}_n{size}_d{depth}_{stratum}.tsv"
            write_input(kb, path)
            theories[key] = path

    cells_path = args.run / "cells.jsonl"
    cells_path.write_text("")
    errors = []
    cells = []
    design = [(seed, size, depth, stratum, workers)
              for seed, size in itertools.product(SEEDS, SIZES)
              for depth, stratum in ((4, "balanced"), (16, "balanced"), (16, "hub"))
              for workers in WORKERS]
    run_started = time.perf_counter()
    for index, (seed, size, depth, stratum, workers) in enumerate(design):
        input_path = theories[(seed, size, depth, stratum)]
        order = ("sequential", "asynchronous_hash", "asynchronous_bitmap") if index % 2 == 0 else ("asynchronous_bitmap", "sequential", "asynchronous_hash")
        methods = {}
        for method in order:
            try:
                methods[method] = launch(binary, method, workers, input_path, cpus)
            except Exception as exc:
                methods[method] = {"error": f"{type(exc).__name__}: {exc}"}
                errors.append({"cell_id": f"s{seed}_n{size}_d{depth}_{stratum}_w{workers}",
                               "method": method, "error": methods[method]["error"]})
        row = {"cell_id": f"s{seed}_n{size}_d{depth}_{stratum}_w{workers}",
               "seed": seed, "size": size, "depth": depth, "stratum": stratum,
               "worker_count": workers, "methods": methods}
        cells.append(row)
        with cells_path.open("a") as f:
            f.write(json.dumps(row, separators=(",", ":")) + "\n")
            f.flush()
            os.fsync(f.fileno())
        if (index + 1) % 10 == 0:
            print(f"completed {index+1}/{len(design)} cells", file=sys.stderr, flush=True)

    whole_run = time.perf_counter() - run_started
    cpu_max = Path("/sys/fs/cgroup/cpu.max")
    mem_max = Path("/sys/fs/cgroup/memory.max")
    environment = {"source_commit": head, "runner": "experiments/shruti_cm5/native_runtime_r36.py",
                   "native_source": "experiments/shruti_cm5/native_runtime_r36.cpp",
                   "binary_sha256": build_record["binary_sha256"], "source_sha256": build_record["source_sha256"],
                   "build_record": build_record, "python": platform.python_version(),
                   "platform": platform.platform(), "logical_cpus_reported": os.cpu_count(),
                   "affinity_cpus_used": cpus, "cgroup_cpu_max": cpu_max.read_text().strip() if cpu_max.exists() else None,
                   "cgroup_memory_max": mem_max.read_text().strip() if mem_max.exists() else None,
                   "rss_method": "peak=max(root-process VmRSS samples at 5 ms target, native getrusage RUSAGE_SELF ru_maxrss); native workers are threads",
                   "per_method_timeout_seconds": TIMEOUT_SECONDS, "cell_count": len(cells),
                   "seeds": list(SEEDS), "sizes": list(SIZES), "worker_counts": list(WORKERS),
                   "whole_run_seconds_excluding_offline_build": whole_run}
    (args.run / "environment.json").write_text(json.dumps(environment, indent=2) + "\n")
    summary = {"status": "EXECUTED_PENDING_INDEPENDENT_AUDIT" if not errors else "INCOMPLETE_PRESERVED_METHOD_FAILURES",
               "cells": len(cells), "primary_cells": sum(x["stratum"] == "balanced" for x in cells),
               "queries_per_cell": QUERY_COUNT, "method_errors": errors,
               "claim_scope": "R36 owner-state bitmap vs hash and sequential H3; project unary-Horn operationalization"}
    (args.run / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    files = sorted(x for x in args.run.rglob("*") if x.is_file() and x.name != "SHA256SUMS")
    (args.run / "SHA256SUMS").write_text("".join(f"{sha(x)}  {x.relative_to(args.run)}\n" for x in files))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
