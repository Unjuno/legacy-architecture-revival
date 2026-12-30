#!/usr/bin/env python3
"""R34 project-defined asynchronous SHRUTI-CM5-inspired runtime study."""
from __future__ import annotations

import argparse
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
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEEDS = (101, 211, 307, 401, 503, 601, 701, 809, 907, 1009)
SIZES = (1000, 10000)
DEPTHS = (4, 16)
WORKERS = (2, 4)
PREDICATES = 256
ENTITIES = 256
QUERY_COUNT = 512
HUB_IDS = frozenset(range(64, 192))
METHOD_TIMEOUT_SECONDS = 300


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fact_hash(facts) -> str:
    payload = json.dumps([list(x) for x in sorted(facts)], separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def make_kb(seed: int, size: int, depth: int, stratum: str) -> dict:
    rng = random.Random(seed * 1000003 + size * 97 + depth * 17 + (1 if stratum == "hub" else 0))
    width = PREDICATES // depth
    layers = [range(i * width, (i + 1) * width) for i in range(depth)]
    edges = [(p, q) for li, left in enumerate(layers) for right in layers[li + 1:] for p in left for q in right]
    if stratum == "hub":
        edges = [(p, q) for p, q in edges if p in HUB_IDS or q in HUB_IDS]
    if len(edges) < size:
        raise RuntimeError(f"candidate edge capacity failure: {seed=} {size=} {depth=} {stratum=} {len(edges)=}")
    rules = rng.sample(edges, size)
    facts = rng.sample(list(itertools.product(range(PREDICATES), range(ENTITIES))), size)
    queries = rng.sample(list(itertools.product(range(PREDICATES), range(ENTITIES))), QUERY_COUNT)
    return {
        "seed": seed, "size": size, "depth": depth, "stratum": stratum,
        "predicate_count": PREDICATES, "entity_count": ENTITIES,
        "layers": [list(x) for x in layers],
        "hub_predicates": sorted(HUB_IDS) if stratum == "hub" else [],
        "rules": [list(x) for x in sorted(rules)],
        "initial_facts": [list(x) for x in sorted(facts)],
        "queries": [list(x) for x in queries],
    }


def sequential(kb: dict) -> dict:
    started = time.perf_counter()
    outgoing = [[] for _ in range(PREDICATES)]
    for p, q in kb["rules"]:
        outgoing[p].append(q)
    build_s = time.perf_counter() - started
    infer_started = time.perf_counter()
    known = {tuple(row) for row in kb["initial_facts"]}
    agenda = deque(sorted(known))
    rule_checks = derived = 0
    while agenda:
        p, entity = agenda.popleft()
        for q in outgoing[p]:
            rule_checks += 1
            item = (q, entity)
            if item not in known:
                known.add(item)
                agenda.append(item)
                derived += 1
    inference_s = time.perf_counter() - infer_started
    query_started = time.perf_counter()
    answers = [int(tuple(q) in known) for q in kb["queries"]]
    query_s = time.perf_counter() - query_started
    repeats = []
    for _ in range(5):
        repeat_started = time.perf_counter()
        repeat_answers = [int(tuple(q) in known) for q in kb["queries"]]
        repeats.append(time.perf_counter() - repeat_started)
        if repeat_answers != answers:
            raise RuntimeError("query repeat mismatch")
    return {
        "method": "sequential", "answers": answers,
        "closure_count": len(known), "closure_sha256": fact_hash(known),
        "stages_seconds": {"build": build_s, "inference": inference_s, "query": query_s},
        "repeated_query_seconds": repeats,
        "operations": {"input_facts": len(kb["initial_facts"]), "unique_facts": len(known),
                       "rule_checks": rule_checks, "derived_facts": derived,
                       "messages_sent": 0, "accepted_events": len(known)},
    }


def _worker(worker_id, in_queue, queues, counter, by_antecedent, owners, output):
    seen = set()
    owned_facts = set()
    accepted = checks = derived = sent = 0
    while True:
        item = in_queue.get()
        if item[0] == "QUERY":
            query_rows = item[1]
            answers = [[idx, int((p, entity) in owned_facts)] for idx, p, entity in query_rows]
            repeated = []
            for _ in range(5):
                repeat_started = time.perf_counter()
                repeat_answers = [int((p, entity) in owned_facts) for _, p, entity in query_rows]
                repeated.append(time.perf_counter() - repeat_started)
                if repeat_answers != [answer for _, answer in answers]:
                    raise RuntimeError("worker repeated-query mismatch")
            output.put({"worker": worker_id, "answers": answers,
                        "closure_count": len(owned_facts),
                        "closure_sha256": fact_hash(owned_facts),
                        "repeated_query_seconds": repeated,
                        "accepted_events": accepted, "rule_checks": checks,
                        "derived_activations": derived, "messages_sent": sent})
            break
        p, entity = item
        new_events = []
        fact = (p, entity)
        if fact not in seen:
            seen.add(fact)
            accepted += 1
            if owners[p] == worker_id:
                owned_facts.add(fact)
            for q in by_antecedent.get(p, ()):
                checks += 1
                for dest in ROUTES[q]:
                    new_events.append((dest, (q, entity)))
                derived += 1
        if new_events:
            with counter.get_lock():
                counter.value += len(new_events) - 1
            for dest, event in new_events:
                queues[dest].put(event)
                sent += 1
        else:
            with counter.get_lock():
                counter.value -= 1


ROUTES = None


def asynchronous(kb: dict, worker_count: int, affinity: list[int]) -> dict:
    global ROUTES
    if "fork" not in __import__("multiprocessing").get_all_start_methods():
        raise RuntimeError("NOT_RUN: fork multiprocessing backend unavailable")
    import multiprocessing as mp

    build_started = time.perf_counter()
    rng = random.Random(kb["seed"] * 7919 + worker_count * 104729 + kb["size"] + kb["depth"])
    owners = [rng.randrange(worker_count) for _ in range(PREDICATES)]
    local_rules = [[] for _ in range(worker_count)]
    consumers = [set((owners[p],)) for p in range(PREDICATES)]
    for p, q in kb["rules"]:
        local_rules[owners[q]].append((p, q))
        consumers[p].add(owners[q])
    ROUTES = [sorted(x) for x in consumers]
    route_rows = sum(len(x) for x in ROUTES)
    build_s = time.perf_counter() - build_started

    ctx = mp.get_context("fork")
    queues = [ctx.Queue() for _ in range(worker_count)]
    output = ctx.Queue()
    initial_events = [(dest, (p, entity)) for p, entity in kb["initial_facts"] for dest in ROUTES[p]]
    counter = ctx.Value("q", len(initial_events))
    processes = []
    startup_started = time.perf_counter()
    for worker_id in range(worker_count):
        by_antecedent = {}
        for p, q in local_rules[worker_id]:
            by_antecedent.setdefault(p, []).append(q)
        proc = ctx.Process(target=_worker, args=(worker_id, queues[worker_id], queues, counter,
                                                  by_antecedent, owners, output))
        proc.start()
        processes.append(proc)
    for dest, event in initial_events:
        queues[dest].put(event)
    while True:
        with counter.get_lock():
            pending = counter.value
        if pending == 0:
            break
        time.sleep(0.001)
    query_started = time.perf_counter()
    queries_by_worker = [[] for _ in range(worker_count)]
    for idx, (p, entity) in enumerate(kb["queries"]):
        queries_by_worker[owners[p]].append((idx, p, entity))
    for wid, queue in enumerate(queues):
        queue.put(("QUERY", queries_by_worker[wid]))
    records = [output.get() for _ in range(worker_count)]
    for process in processes:
        process.join()
        if process.exitcode != 0:
            raise RuntimeError(f"worker exit code {process.exitcode}")
    for queue in queues:
        queue.close()
        queue.join_thread()
    output.close()
    output.join_thread()
    query_s = time.perf_counter() - query_started
    startup_propagation_s = query_started - startup_started
    answers = [None] * len(kb["queries"])
    for record in records:
        for idx, answer in record["answers"]:
            answers[idx] = answer
    if any(x is None for x in answers):
        raise RuntimeError("partitioned query coverage failure")
    owned_counts = sum(x["closure_count"] for x in records)
    closure_digest = hashlib.sha256("".join(x["closure_sha256"] for x in sorted(records, key=lambda r: r["worker"])).encode()).hexdigest()
    repeats = [max(record["repeated_query_seconds"][i] for record in records) for i in range(5)]
    return {
        "method": "asynchronous", "answers": answers,
        "closure_count": owned_counts, "owner_closure_sha256": [x["closure_sha256"] for x in sorted(records, key=lambda r: r["worker"])],
        "partition_closure_sha256": closure_digest,
        "stages_seconds": {"build": build_s, "startup_propagation_collect": startup_propagation_s,
                           "query": query_s},
        "repeated_query_seconds": repeats,
        "operations": {
            "input_facts": len(kb["initial_facts"]), "unique_facts": owned_counts,
            "rule_checks": sum(x["rule_checks"] for x in records),
            "derived_activations": sum(x["derived_activations"] for x in records),
            "messages_sent": sum(x["messages_sent"] for x in records) + len(initial_events),
            "initial_messages": len(initial_events), "route_rows": route_rows,
            "accepted_events": sum(x["accepted_events"] for x in records),
        },
    }


def run_worker(method: str, input_path: Path, worker_count: int, cpus: list[int]) -> dict:
    if hasattr(os, "sched_setaffinity") and cpus:
        os.sched_setaffinity(0, set(cpus))
    load_started = time.perf_counter()
    kb = json.loads(input_path.read_text())
    load_s = time.perf_counter() - load_started
    if method == "sequential":
        result = sequential(kb)
    elif method == "asynchronous":
        result = asynchronous(kb, worker_count, cpus)
    else:
        raise ValueError(method)
    result["stages_seconds"]["load_parse"] = load_s
    result["input_bytes"] = input_path.stat().st_size
    result["worker_count"] = worker_count if method == "asynchronous" else 1
    result["affinity_cpus"] = cpus
    print(json.dumps(result, separators=(",", ":")))


def descendants_rss_kib(root_pid: int) -> int:
    total = 0
    stack = [root_pid]
    while stack:
        pid = stack.pop()
        try:
            status = Path(f"/proc/{pid}/status").read_text()
            for line in status.splitlines():
                if line.startswith("VmRSS:"):
                    total += int(line.split()[1])
                    break
        except (FileNotFoundError, ProcessLookupError, PermissionError, ValueError):
            continue
        try:
            children = Path(f"/proc/{pid}/task/{pid}/children").read_text().split()
            stack.extend(int(x) for x in children)
        except (FileNotFoundError, ProcessLookupError, PermissionError, ValueError):
            pass
    return total


def launch(command: list[str]) -> tuple[dict, float, int]:
    started = time.perf_counter()
    proc = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, start_new_session=True)
    peak = descendants_rss_kib(proc.pid)
    sample_count = 1
    while True:
        try:
            stdout, stderr = proc.communicate(timeout=0.005)
            break
        except subprocess.TimeoutExpired:
            peak = max(peak, descendants_rss_kib(proc.pid))
            sample_count += 1
            if time.perf_counter() - started > METHOD_TIMEOUT_SECONDS:
                os.killpg(proc.pid, signal.SIGTERM)
                try:
                    stdout, stderr = proc.communicate(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    stdout, stderr = proc.communicate()
                raise TimeoutError(f"method exceeded {METHOD_TIMEOUT_SECONDS}s; stderr={stderr[-2000:]}")
    wall = time.perf_counter() - started
    peak = max(peak, descendants_rss_kib(proc.pid))
    if proc.returncode:
        raise RuntimeError(f"worker failed rc={proc.returncode}: {stderr[-4000:]}")
    result = json.loads(stdout)
    result["complete_path_seconds"] = wall
    result["sampled_peak_process_tree_rss_kib"] = peak
    result["rss_sampling_target_ms"] = 5
    result["rss_sampling_samples"] = sample_count
    return result, wall, peak


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path)
    ap.add_argument("commit", nargs="?")
    ap.add_argument("--worker", nargs=4, metavar=("METHOD", "INPUT", "WORKERS", "CPUS"))
    args = ap.parse_args()
    if args.worker:
        method, input_name, worker_count, cpu_text = args.worker
        cpus = [int(x) for x in cpu_text.split(",") if x]
        run_worker(method, Path(input_name), int(worker_count), cpus)
        return
    if args.run is None or not args.commit:
        ap.error("main mode requires --run and frozen commit")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != args.commit or dirty:
        raise RuntimeError(f"clean frozen commit required; head={head}; dirty={bool(dirty)}")
    if args.run.exists() and any(args.run.iterdir()):
        raise FileExistsError(args.run)
    cpus = sorted(os.sched_getaffinity(0))[:5] if hasattr(os, "sched_getaffinity") else []
    args.run.mkdir(parents=True, exist_ok=True)
    inp = args.run / "inputs"
    inp.mkdir()
    inputs = {}
    for seed, size in itertools.product(SEEDS, SIZES):
        for depth, stratum in ((4, "balanced"), (16, "balanced"), (16, "hub")):
            kb = make_kb(seed, size, depth, stratum)
            key = (seed, size, depth, stratum)
            path = inp / f"s{seed}_n{size}_d{depth}_{stratum}.json"
            path.write_text(json.dumps(kb, separators=(",", ":")) + "\n")
            inputs[key] = path
    cells = []
    errors = []
    cells_path = args.run / "cells.jsonl"
    cells_path.write_text("")
    cell_rows = [(seed, size, depth, stratum, workers)
                 for seed, size in itertools.product(SEEDS, SIZES)
                 for depth, stratum in ((4, "balanced"), (16, "balanced"), (16, "hub"))
                 for workers in WORKERS]
    run_start = time.perf_counter()
    for i, (seed, size, depth, stratum, workers) in enumerate(cell_rows):
        path = inputs[(seed, size, depth, stratum)]
        order = ("sequential", "asynchronous") if i % 2 == 0 else ("asynchronous", "sequential")
        methods = {}
        for method in order:
            command = [sys.executable, str(Path(__file__).resolve()), "--worker", method,
                       str(path), str(workers), ",".join(map(str, cpus))]
            try:
                methods[method], _, _ = launch(command)
            except Exception as exc:
                methods[method] = {"error": f"{type(exc).__name__}: {exc}"}
                errors.append({"cell_id": f"s{seed}_n{size}_d{depth}_{stratum}_w{workers}",
                               "method": method, "error": methods[method]["error"]})
        cell = {"cell_id": f"s{seed}_n{size}_d{depth}_{stratum}_w{workers}",
                      "seed": seed, "size": size, "depth": depth, "stratum": stratum,
                      "worker_count": workers, "methods": methods}
        cells.append(cell)
        with cells_path.open("a") as f:
            f.write(json.dumps(cell, separators=(",", ":")) + "\n")
            f.flush()
            os.fsync(f.fileno())
        if (i + 1) % 10 == 0:
            print(f"completed {i+1}/{len(cell_rows)} cells", file=sys.stderr, flush=True)
    elapsed = time.perf_counter() - run_start
    (args.run / "cells.jsonl").write_text("".join(json.dumps(x, separators=(",", ":")) + "\n" for x in cells))
    environment = {"commit": head, "runner": "experiments/shruti_cm5/async_runtime.py",
                   "python": platform.python_version(), "platform": platform.platform(),
                   "cpu_model": next((x.split(":", 1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")), platform.processor()),
                   "logical_cpus_reported": os.cpu_count(), "affinity_cpus_used": cpus,
                   "worker_backend": "multiprocessing fork; standard library only",
                   "rss_method": "/proc process-tree VmRSS sampled every 5 ms",
                   "per_method_timeout_seconds": METHOD_TIMEOUT_SECONDS,
                   "cgroup_cpu_max": (Path("/sys/fs/cgroup/cpu.max").read_text().strip()
                                      if Path("/sys/fs/cgroup/cpu.max").exists() else None),
                   "cgroup_memory_max": (Path("/sys/fs/cgroup/memory.max").read_text().strip()
                                         if Path("/sys/fs/cgroup/memory.max").exists() else None),
                   "seeds": list(SEEDS), "sizes": list(SIZES), "depths": list(DEPTHS),
                   "worker_counts": list(WORKERS), "cell_count": len(cells),
                   "whole_run_seconds_descriptive": elapsed}
    (args.run / "environment.json").write_text(json.dumps(environment, indent=2) + "\n")
    summary = {"status": "EXECUTED_PENDING_INDEPENDENT_AUDIT" if not errors else "INCOMPLETE_PRESERVED_METHOD_FAILURES", "cells": len(cells),
               "primary_cells": sum(x["stratum"] == "balanced" for x in cells),
               "queries_per_cell": QUERY_COUNT, "claim_scope": "R34 project operationalization; H3 only; no CM-5 replication",
               "primary_metric": "sequential / asynchronous complete_path_seconds",
               "offline_oracle": "least fixed point of unary implication rules",
               "method_errors": errors}
    (args.run / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    files = sorted(x for x in args.run.rglob("*") if x.is_file() and x.name != "SHA256SUMS")
    (args.run / "SHA256SUMS").write_text("".join(f"{digest(x)}  {x.relative_to(args.run)}\n" for x in files))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
