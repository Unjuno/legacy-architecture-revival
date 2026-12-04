#!/usr/bin/env python3
"""Finite phase/bank/multi-antecedent mechanics; not a SHRUTI circuit simulator."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import platform
import random
import resource
import subprocess
import time
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEEDS = (11, 23, 37, 41, 59)
DOMAIN_SIZES = (3, 4, 5, 6)
CAPACITIES = (1, 2, 3, 4, 6)
STRATA = ("sparse", "duplicate", "dense")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_theory(seed: int, n: int, stratum: str) -> dict:
    rng = random.Random(seed * 1009 + n * 97 + STRATA.index(stratum))
    raw = [f"e{i}" for i in range(n)]
    perm = raw[:]
    rng.shuffle(perm)
    entities = perm
    a, b, c = entities[:3]
    if stratum == "sparse":
        p_facts = [(a, b), (entities[2], a)]
        q_facts = [(b, c), (entities[2], entities[1])]
    elif stratum == "duplicate":
        p_facts = [(a, b), (a, b), (entities[2], a)]
        q_facts = [(b, c), (b, c), (a, entities[2])]
    elif stratum == "dense":
        anchor = entities[0]
        p_facts = [(x, anchor) for x in entities]
        q_facts = [(anchor, z) for z in entities]
    else:
        raise ValueError(stratum)
    return {
        "seed": seed,
        "domain_size": n,
        "stratum": stratum,
        "entities": entities,
        "rule": {"id": "r0", "left": ["P", "x", "y"], "right": ["Q", "y", "z"], "out": ["R", "x", "y", "z"]},
        "input_facts": [["P", *x] for x in p_facts] + [["Q", *x] for x in q_facts],
    }


def full_closure(theory: dict) -> set[tuple]:
    """Reference-side style least fixed point, independent of bank scheduling."""
    active = {tuple(row) for row in theory["input_facts"]}
    changed = True
    while changed:
        changed = False
        ps = [a for a in active if a[0] == "P"]
        qs = [a for a in active if a[0] == "Q"]
        for p in ps:
            for q in qs:
                if p[2] == q[1]:
                    out = ("R", p[1], p[2], q[2])
                    if out not in active:
                        active.add(out)
                        changed = True
    return active


def execute_bounded(theory: dict, capacity: int) -> dict:
    """Deterministic project FIFO bank abstraction with explicit phase IDs."""
    entities = theory["entities"]
    phase = {entity: i + 1 for i, entity in enumerate(entities)}
    entity = {value: key for key, value in phase.items()}
    banks: dict[str, list[tuple]] = defaultdict(list)
    active: set[tuple] = set()
    q: deque[tuple] = deque()
    accepted, duplicates, overflow, matches, firings = [], [], [], [], []

    def insert(atom: tuple, source: str) -> bool:
        pred, *args = atom
        key = tuple((pred, *(phase[x] for x in args)))
        if key in active:
            duplicates.append({"atom": list(key), "source": source})
            return False
        if len(banks[pred]) >= capacity:
            overflow.append({"atom": list(key), "source": source})
            return False
        active.add(key)
        banks[pred].append(key)
        accepted.append({"atom": list(key), "source": source, "bank_index": len(banks[pred]) - 1})
        q.append(key)
        return True

    for i, fact in enumerate(theory["input_facts"]):
        insert(tuple(fact), f"fact:{i}")

    while q:
        atom = q.popleft()
        pred, *arg_phase = atom
        if pred == "P":
            for other in list(banks["Q"]):
                if arg_phase[1] == other[1]:
                    match = {"p_bank": banks["P"].index(atom), "q_bank": banks["Q"].index(other), "p": list(atom), "q": list(other)}
                    matches.append(match)
                    out = ("R", arg_phase[0], arg_phase[1], other[2])
                    firings.append({"rule_id": "r0", "match_id": len(matches) - 1, "out": list(out)})
                    insert(tuple((out[0], *(entity[x] for x in out[1:]))), f"rule:r0:match:{len(matches)-1}")
        elif pred == "Q":
            for other in list(banks["P"]):
                if other[2] == arg_phase[0]:
                    match = {"p_bank": banks["P"].index(other), "q_bank": banks["Q"].index(atom), "p": list(other), "q": list(atom)}
                    matches.append(match)
                    out = ("R", other[1], other[2], arg_phase[1])
                    firings.append({"rule_id": "r0", "match_id": len(matches) - 1, "out": list(out)})
                    insert(tuple((out[0], *(entity[x] for x in out[1:]))), f"rule:r0:match:{len(matches)-1}")

    return {
        "phase_map": phase,
        "banks": {p: [list(atom) for atom in banks[p]] for p in ("P", "Q", "R")},
        "accepted_events": accepted,
        "duplicate_events": duplicates,
        "overflow_events": overflow,
        "match_events": matches,
        "firing_events": firings,
        "active_atoms": [list(x) for x in sorted(active)],
    }


def run(out: Path, commit: str) -> None:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != commit or dirty:
        raise RuntimeError(f"clean frozen commit required: head={head} dirty={bool(dirty)}")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    out.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    inputs, events, results, summaries = [], [], [], []
    for seed, n, stratum in itertools.product(SEEDS, DOMAIN_SIZES, STRATA):
        theory = make_theory(seed, n, stratum)
        full = full_closure(theory)
        k_full = n * n
        capacities = (*CAPACITIES, k_full)
        inputs.append(theory)
        for k in capacities:
            execution = execute_bounded(theory, k)
            bounded_atoms = {tuple(x) for x in execution["active_atoms"]}
            answers = []
            for x, y, z in itertools.product(theory["entities"], repeat=3):
                atom = ("R", execution["phase_map"][x], execution["phase_map"][y], execution["phase_map"][z])
                gold = ("R", x, y, z) in full
                prediction = atom in bounded_atoms
                answers.append({"query": [x, y, z], "expected": gold, "prediction": prediction})
            cell_id = f"s{seed}_n{n}_{stratum}_k{k}"
            events.append({"cell_id": cell_id, "seed": seed, "n": n, "stratum": stratum, "k": k, **execution})
            results.extend({"cell_id": cell_id, "seed": seed, "n": n, "stratum": stratum, "k": k, **row} for row in answers)
            summaries.append({
                "cell_id": cell_id, "seed": seed, "n": n, "stratum": stratum, "k": k,
                "oracle_atoms": len(full), "active_atoms": len(bounded_atoms),
                "query_count": len(answers), "correct": sum(r["expected"] == r["prediction"] for r in answers),
                "matches": len(execution["match_events"]), "firings": len(execution["firing_events"]),
                "duplicates": len(execution["duplicate_events"]), "overflow": len(execution["overflow_events"]),
            })
    (out / "theories.json").write_text(json.dumps(inputs, separators=(",", ":")) + "\n")
    (out / "bank_events.jsonl").write_text("".join(json.dumps(x, separators=(",", ":")) + "\n" for x in events))
    (out / "query_results.jsonl").write_text("".join(json.dumps(x, separators=(",", ":")) + "\n" for x in results))
    status = "EXECUTED_PENDING_INDEPENDENT_VERIFICATION"
    summary = {
        "status": status,
        "claim_scope": "finite phase identity, deterministic bounded predicate banks, and source-pattern join only",
        "plan": "research/R3_SHRUTI_INTEGRATED_BANK_JOIN_PLAN.md",
        "seeds": list(SEEDS), "domain_sizes": list(DOMAIN_SIZES), "strata": list(STRATA),
        "capacities": "1,2,3,4,6,n^2 per domain size", "cells": len(summaries),
        "query_rows": len(results), "cell_summaries": summaries,
        "wall_seconds_descriptive": time.perf_counter() - start,
        "peak_rss_kib_whole_run": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "environment": {"python": platform.python_version(), "platform": platform.platform(), "cpu": platform.processor(), "logical_cpus": os.cpu_count(), "backend": "single-process Python standard library"},
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (out / "environment.json").write_text(json.dumps({"commit": head, "runner": "experiments/shruti_cm5/integrated_bank_join.py", "source_pdf_sha256": "ad582b97c6b80b1e81daf969ad920c9b670aae577a37bdd50e976dfeda1d3b5f"}, indent=2) + "\n")
    names = sorted(p for p in out.iterdir() if p.is_file() and p.name != "SHA256SUMS")
    (out / "SHA256SUMS").write_text("".join(f"{sha(p)}  {p.name}\n" for p in names))
    print(json.dumps({"status": status, "cells": len(summaries), "query_rows": len(results), "wall_seconds_descriptive": summary["wall_seconds_descriptive"]}, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("commit")
    args = ap.parse_args()
    run(args.run, args.commit)


if __name__ == "__main__":
    main()
