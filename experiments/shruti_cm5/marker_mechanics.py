#!/usr/bin/env python3
"""Restricted synthetic mechanics screen for integer-marker frontiers."""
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
from collections import defaultdict, deque
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[2]
SEEDS = (101, 202, 303)
PARTITIONS = (1, 2, 4)
ENTITIES = tuple(f"e{i}" for i in range(8))
UNARY = tuple(f"u{i}" for i in range(8))
BINARY = tuple(f"b{i}" for i in range(16))
MAX_DEPTH = 6
N_RULES = 120


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fact_id(pred: str, args: tuple[str, ...]) -> str:
    return pred + "(" + ",".join(args) + ")"


def make_theory(seed: int) -> dict:
    """Generate a deterministic positive Horn theory from the frozen protocol."""
    import random

    rng = random.Random(seed)
    facts: set[tuple[str, tuple[str, ...]]] = set()
    rules: list[dict] = []
    # u0..u6 form a controlled chain with minimum proof depth 0..6.
    facts.add(("u0", ("e0",)))
    for i in range(6):
        rules.append({"id": i, "antecedent": [f"u{i}", ["?x"]],
                      "consequent": [f"u{i + 1}", ["?x"]]})

    for pred in UNARY[7:]:
        for ent in ENTITIES:
            if rng.random() < 0.22:
                facts.add((pred, (ent,)))
    for pred in BINARY:
        for a in ENTITIES:
            for b in ENTITIES:
                if rng.random() < 0.04:
                    facts.add((pred, (a, b)))

    for i in range(N_RULES - len(rules)):
        arity = 1 if rng.random() < 0.30 else 2
        pred_pool = UNARY[7:] if arity == 1 else BINARY
        antecedent_pred = rng.choice(pred_pool)
        consequent_pred = rng.choice(pred_pool)
        if arity == 1:
            antecedent_args = ("?x",)
            consequent_args = ("?x",)
        else:
            antecedent_args = rng.choice((("?x", "?y"), ("?y", "?x"), ("?x", "?x")))
            # The generated rule is safe in both inference directions: every
            # consequent variable is bound by the backward match.
            consequent_args = ("?x", "?y") if antecedent_args != ("?x", "?x") else ("?x", "?x")
        rules.append({"id": len(rules), "antecedent": [antecedent_pred, list(antecedent_args)],
                      "consequent": [consequent_pred, list(consequent_args)]})

    queries = ([[p, [e]] for p in UNARY for e in ENTITIES]
               + [[p, [a, b]] for p in BINARY for a in ENTITIES for b in ENTITIES])
    return {"seed": seed,
            "entities": list(ENTITIES),
            "predicates": {"unary": list(UNARY), "binary": list(BINARY)},
            "facts": [[p, list(a)] for p, a in sorted(facts)],
            "rules": rules,
            "queries": queries}


def match(pattern: Iterable[str], values: tuple[str, ...], env: dict[str, str] | None = None):
    pattern = tuple(pattern)
    if len(pattern) != len(values):
        return None
    env = {} if env is None else dict(env)
    for term, value in zip(pattern, values):
        if term.startswith("?"):
            if term in env and env[term] != value:
                return None
            env[term] = value
        elif term != value:
            return None
    return env


def instantiate(pattern: Iterable[str], env: dict[str, str]) -> tuple[str, ...]:
    return tuple(env[t] if t.startswith("?") else t for t in pattern)


def bottom_up_oracle(theory: dict, depth_limit: int) -> dict[tuple[str, tuple[str, ...]], int]:
    """Independent forward breadth-first least-fixed-point proof-depth oracle."""
    facts = {(p, tuple(args)) for p, args in theory["facts"]}
    rules_by_antecedent: dict[str, list[dict]] = defaultdict(list)
    for rule in theory["rules"]:
        rules_by_antecedent[rule["antecedent"][0]].append(rule)
    min_depth = {fact: 0 for fact in facts}
    queue = deque(sorted(facts))
    while queue:
        pred, args = queue.popleft()
        d = min_depth[(pred, args)]
        if d >= depth_limit:
            continue
        for rule in rules_by_antecedent[pred]:
            env = match(rule["antecedent"][1], args)
            if env is None:
                continue
            out = (rule["consequent"][0], instantiate(rule["consequent"][1], env))
            if out not in min_depth:
                min_depth[out] = d + 1
                queue.append(out)
    return min_depth


def marker_frontier(theory: dict, query: tuple[str, tuple[str, ...]], partition_count: int,
                    depth_limit: int, phase_of: dict[str, int]) -> dict:
    """One-host simulation of local integer-marker frontiers and message routing."""
    facts = {(p, tuple(args)) for p, args in theory["facts"]}
    rules_by_consequent: dict[str, list[dict]] = defaultdict(list)
    predicate_names = sorted(set(theory["predicates"]["unary"]) | set(theory["predicates"]["binary"]))
    predicate_owner = {p: i % partition_count for i, p in enumerate(predicate_names)}
    for rule in theory["rules"]:
        rules_by_consequent[rule["consequent"][0]].append(rule)

    qpred, qargs = query
    initial_markers = tuple(phase_of[x] for x in qargs)
    queue = deque([(qpred, qargs, 0, initial_markers)])
    best_remaining: dict[tuple[str, tuple[str, ...]], int] = {}
    expanded = 0
    messages = 0
    duplicates_suppressed = 0
    trace = []
    answer_depth = None

    while queue:
        pred, args, depth, markers = queue.popleft()
        key = (pred, args)
        remaining = depth_limit - depth
        if best_remaining.get(key, -1) >= remaining:
            duplicates_suppressed += 1
            continue
        best_remaining[key] = remaining
        expanded += 1
        if (pred, args) in facts:
            answer_depth = depth
            break
        if depth >= depth_limit:
            continue

        for rule in rules_by_consequent[pred]:
            env = match(rule["consequent"][1], args)
            if env is None:
                continue
            ant_pred = rule["antecedent"][0]
            ant_args = instantiate(rule["antecedent"][1], env)
            ant_markers = tuple(phase_of[x] for x in ant_args)
            src = predicate_owner[pred]
            dst = predicate_owner[ant_pred]
            messages += 1
            trace.append({"rule_id": rule["id"], "from_partition": src,
                          "to_partition": dst, "marker_phases": list(ant_markers),
                          "depth": depth + 1})
            queue.append((ant_pred, ant_args, depth + 1, ant_markers))

    return {"answer": answer_depth is not None, "answer_depth": answer_depth,
            "states_expanded": expanded, "messages": messages,
            "duplicates_suppressed": duplicates_suppressed, "trace": trace}


def cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def run(out: Path, registered_commit: str) -> dict:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != registered_commit or dirty:
        raise RuntimeError(f"frozen clean commit required: expected {registered_commit}, got {head}; dirty={bool(dirty)}")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    out.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    theories = [make_theory(s) for s in SEEDS]
    (out / "theories.json").write_text(json.dumps(theories, separators=(",", ":")) + "\n")

    records = []
    seed_summaries = []
    for theory in theories:
        t0 = time.perf_counter()
        oracle = bottom_up_oracle(theory, MAX_DEPTH)
        oracle_seconds = time.perf_counter() - t0
        all_match = True
        mismatch_count = 0
        total_expanded = total_messages = total_duplicate_suppressed = 0
        partition_summaries = []
        phase_of = {e: i + 1 for i, e in enumerate(theory["entities"])}
        queries = [(p, tuple(args)) for p, args in theory["queries"]]
        for partitions in PARTITIONS:
            method_start = time.perf_counter()
            partition_correct = 0
            for qi, query in enumerate(queries):
                result = marker_frontier(theory, query, partitions, MAX_DEPTH, phase_of)
                oracle_depth = oracle.get(query)
                expected = oracle_depth is not None and oracle_depth <= MAX_DEPTH
                correct = result["answer"] == expected
                all_match = all_match and correct
                mismatch_count += int(not correct)
                partition_correct += int(correct)
                total_expanded += result["states_expanded"]
                total_messages += result["messages"]
                total_duplicate_suppressed += result["duplicates_suppressed"]
                records.append({"seed": theory["seed"], "partitions": partitions,
                                "query_id": qi, "query": [query[0], list(query[1])],
                                "oracle_min_depth": oracle_depth,
                                "expected": expected, "prediction": result["answer"],
                                "answer_depth": result["answer_depth"],
                                "correct": correct,
                                "states_expanded": result["states_expanded"],
                                "messages": result["messages"],
                                "duplicates_suppressed": result["duplicates_suppressed"],
                                "message_trace": result["trace"]})
            partition_summaries.append({"partitions": partitions, "queries": len(queries),
                                        "correct": partition_correct,
                                        "accuracy": partition_correct / len(queries),
                                        "wall_seconds_descriptive": time.perf_counter() - method_start})
        seed_summaries.append({"seed": theory["seed"], "facts": len(theory["facts"]),
                               "rules": len(theory["rules"]), "queries_per_partition": len(queries),
                               "oracle_derived_facts_within_depth": len(oracle),
                               "oracle_wall_seconds_descriptive": oracle_seconds,
                               "all_partition_answers_match": all_match,
                               "mismatch_count": mismatch_count,
                               "partitions": partition_summaries,
                               "total_states_expanded": total_expanded,
                               "total_messages": total_messages,
                               "total_duplicate_suppressed": total_duplicate_suppressed})

    (out / "query_results.jsonl").write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in records) + "\n")
    total_queries = len(records)
    total_correct = sum(r["correct"] for r in records)
    summary = {"status": "MECHANICS_PASS" if all(s["all_partition_answers_match"] for s in seed_summaries) else "MECHANICS_FAIL",
               "performance_claim": False, "confirmatory_h1_h2_h3": False,
               "test_data": "none; project-generated synthetic theories",
               "protocol": "research/R3_SHRUTI_CM5_MARKER_MECHANICS_PLAN.md",
               "candidate": "restricted integer-marker backward frontier abstraction",
               "scope_warning": "single-process logical reconstruction; no oscillatory units, CM-5, active-message backend, multiple instantiation switch, type hierarchy, multi-antecedent rules or full SHRUTI semantics",
               "max_depth": MAX_DEPTH, "seeds": list(SEEDS), "partition_counts": list(PARTITIONS),
               "total_queries": total_queries, "total_correct": total_correct,
               "overall_accuracy": total_correct / total_queries,
               "seed_summaries": seed_summaries,
               "whole_process_wall_seconds_descriptive": time.perf_counter() - start,
               "whole_process_peak_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
               "environment": {"python": platform.python_version(), "platform": platform.platform(),
                               "cpu_model": cpu_model(), "logical_cpus": os.cpu_count()},
               "attribution": "Mechanics screen based on Mani & Shastri (1994), MS-CIS-94-10 / ICSI TR-94-031; no source code or original KB data incorporated."}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    env = {"registered_commit": head, "runner": "experiments/shruti_cm5/marker_mechanics.py",
           "python": platform.python_version(), "test_data": "project-generated synthetic; no external data"}
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n")
    files = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            files.append(f"{digest(path)}  {path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(files) + "\n")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("registered_commit")
    args = parser.parse_args()
    print(json.dumps(run(args.run, args.registered_commit), indent=2))


if __name__ == "__main__":
    main()
