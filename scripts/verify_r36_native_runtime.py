#!/usr/bin/env python3
"""Independent R36 generator, least-fixed-point, event and output verifier."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from collections import deque
from pathlib import Path

SEEDS = (2203, 2309, 2411, 2503, 2609, 2707, 2801, 2903, 3001, 3109)
SIZES = (1000, 10000)
WORKERS = (2, 4)
PREDICATES = 256
ENTITIES = 256
HUB_IDS = frozenset(range(64, 192))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(seed: int, size: int, depth: int, stratum: str) -> dict:
    rng = random.Random(seed * 1000003 + size * 97 + depth * 17 + (1 if stratum == "hub" else 0))
    width = PREDICATES // depth
    layers = [range(i * width, (i + 1) * width) for i in range(depth)]
    edges = [(p, q) for li, left in enumerate(layers)
             for right in layers[li + 1:] for p in left for q in right]
    if stratum == "hub":
        edges = [(p, q) for p, q in edges if p in HUB_IDS or q in HUB_IDS]
    if len(edges) < size:
        raise AssertionError("registered rule capacity assertion failed")
    rules = sorted(rng.sample(edges, size))
    facts = sorted(rng.sample(list(itertools.product(range(PREDICATES), range(ENTITIES))), size))
    queries = rng.sample(list(itertools.product(range(PREDICATES), range(ENTITIES))), 512)
    return {"seed": seed, "size": size, "depth": depth, "stratum": stratum,
            "rules": rules, "facts": facts, "queries": queries}


def oracle(kb: dict) -> set[tuple[int, int]]:
    outgoing = [[] for _ in range(PREDICATES)]
    for p, q in kb["rules"]:
        outgoing[p].append(q)
    known = set(kb["facts"])
    agenda = deque(sorted(known))
    while agenda:
        p, e = agenda.popleft()
        for q in outgoing[p]:
            item = (q, e)
            if item not in known:
                known.add(item)
                agenda.append(item)
    return known


def closure_hash(facts) -> str:
    canonical = "".join(f"{p},{e}\n" for p, e in sorted(facts)).encode()
    return hashlib.sha256(canonical).hexdigest()


def splitmix_owners(seed: int, size: int, depth: int, workers: int) -> list[int]:
    mask = (1 << 64) - 1
    state = (seed ^ (workers << 32) ^ (size << 8) ^ depth) & mask
    owners = []
    for _ in range(PREDICATES):
        state = (state + 0x9E3779B97F4A7C15) & mask
        z = state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & mask
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & mask
        z ^= z >> 31
        owners.append(z % workers)
    return owners


def replay_events(kb: dict, workers: int) -> tuple[set[tuple[int, int]], dict, list[str]]:
    owners = splitmix_owners(kb["seed"], kb["size"], kb["depth"], workers)
    by_worker = [dict() for _ in range(workers)]
    consumers = [set((owners[p],)) for p in range(PREDICATES)]
    for p, q in kb["rules"]:
        by_worker[owners[q]].setdefault(p, []).append(q)
        consumers[p].add(owners[q])
    routes = [sorted(x) for x in consumers]
    queues = [deque() for _ in range(workers)]
    initial_messages = 0
    for p, e in kb["facts"]:
        for dest in routes[p]:
            queues[dest].append((p, e))
            initial_messages += 1
    seen = [set() for _ in range(workers)]
    owned = [set() for _ in range(workers)]
    accepted = checks = fired = derived_messages = 0
    cursor = 0
    while any(queues):
        wid = cursor % workers
        cursor += 1
        if not queues[wid]:
            continue
        p, e = queues[wid].popleft()
        item = (p, e)
        if item in seen[wid]:
            continue
        seen[wid].add(item)
        accepted += 1
        if owners[p] == wid:
            owned[wid].add(item)
        for q in by_worker[wid].get(p, ()):
            checks += 1
            fired += 1
            for dest in routes[q]:
                queues[dest].append((q, e))
                derived_messages += 1
    closure = set().union(*owned)
    counts = {"input_facts": len(kb["facts"]), "unique_facts": len(closure),
              "rule_checks": checks, "derived_activations": fired,
              "messages_sent": initial_messages + derived_messages,
              "initial_messages": initial_messages,
              "route_rows": sum(len(x) for x in routes),
              "accepted_events": accepted}
    hashes = [closure_hash(owned[w]) for w in range(workers)]
    return closure, counts, hashes


def sequential_counts(kb: dict, closure: set[tuple[int, int]]) -> dict:
    outgoing = [[] for _ in range(PREDICATES)]
    for p, q in kb["rules"]:
        outgoing[p].append(q)
    known = set(kb["facts"])
    agenda = deque(sorted(known))
    checks = derived = 0
    while agenda:
        p, e = agenda.popleft()
        for q in outgoing[p]:
            checks += 1
            item = (q, e)
            if item not in known:
                known.add(item)
                agenda.append(item)
                derived += 1
    if known != closure:
        raise AssertionError("oracle/count replay disagreement")
    return {"input_facts": len(kb["facts"]), "unique_facts": len(known),
            "rule_checks": checks, "derived_activations": derived,
            "messages_sent": 0, "initial_messages": 0, "route_rows": 0,
            "accepted_events": len(known)}


def expected_tsv(kb: dict) -> str:
    lines = [f"META\t{kb['seed']}\t{kb['size']}\t{kb['depth']}\t{kb['stratum']}\n"]
    lines.extend(f"R\t{p}\t{q}\n" for p, q in kb["rules"])
    lines.extend(f"F\t{p}\t{e}\n" for p, e in kb["facts"])
    lines.extend(f"Q\t{p}\t{e}\n" for p, e in kb["queries"])
    return "".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", default="verification.json")
    args = parser.parse_args()
    root = args.archive
    failures = []
    manifest = {}
    for line in (root / "SHA256SUMS").read_text().splitlines():
        digest, rel = line.split("  ", 1)
        manifest[rel] = digest
        path = root / rel
        if not path.is_file() or sha(path) != digest:
            failures.append(f"checksum:{rel}")
    expected_inputs = set()
    expected_cells = set()
    for seed, size in itertools.product(SEEDS, SIZES):
        for depth, stratum in ((4, "balanced"), (16, "balanced"), (16, "hub")):
            expected_inputs.add(f"inputs/s{seed}_n{size}_d{depth}_{stratum}.tsv")
            for workers in WORKERS:
                expected_cells.add(f"s{seed}_n{size}_d{depth}_{stratum}_w{workers}")
    expected_files = expected_inputs | {"cells.jsonl", "environment.json", "summary.json",
                                        "build.json", "build.log", "native_runtime_r36", "native_runtime_r36.cpp",
                                        "README.md", "analysis.json"}
    if set(manifest) != expected_files:
        failures.append("manifest_membership")
    build = json.loads((root / "build.json").read_text())
    if build.get("status") != "PASS" or sha(root / "native_runtime_r36") != build.get("binary_sha256"):
        failures.append("native_build_binding")
    cells = [json.loads(line) for line in (root / "cells.jsonl").read_text().splitlines()]
    if len(cells) != 120 or {x.get("cell_id") for x in cells} != expected_cells:
        failures.append("cell_coverage")
    theories = {}
    for rel in sorted(expected_inputs):
        path = root / rel
        if not path.exists():
            failures.append(f"missing_input:{rel}")
            continue
        parts = Path(rel).stem.split("_")
        seed = int(parts[0][1:]); size = int(parts[1][1:]); depth = int(parts[2][1:]); stratum = parts[3]
        kb = generate(seed, size, depth, stratum)
        if path.read_text(encoding="ascii") != expected_tsv(kb):
            failures.append(f"input_generation:{rel}")
        theories[(seed, size, depth, stratum)] = kb

    answer_rows = 0
    for cell in cells:
        seed, size, depth, stratum = cell["seed"], cell["size"], cell["depth"], cell["stratum"]
        workers = cell["worker_count"]
        key = (seed, size, depth, stratum)
        if key not in theories:
            failures.append(f"missing_theory:{cell.get('cell_id')}")
            continue
        kb = theories[key]
        if cell["cell_id"] != f"s{seed}_n{size}_d{depth}_{stratum}_w{workers}" or workers not in WORKERS:
            failures.append(f"cell_identity:{cell.get('cell_id')}")
        methods = cell["methods"]
        if set(methods) != {"sequential", "asynchronous_hash", "asynchronous_bitmap"}:
            failures.append(f"method_set:{cell['cell_id']}")
            continue
        exact = oracle(kb)
        answers = [int(q in exact) for q in kb["queries"]]
        for method, result in methods.items():
            answer_rows += len(result.get("answers", []))
            if result.get("answers") != answers:
                failures.append(f"answers:{cell['cell_id']}:{method}")
            if result.get("closure_count") != len(exact):
                failures.append(f"closure_count:{cell['cell_id']}:{method}")
            if method == "sequential" and result.get("closure_sha256") != closure_hash(exact):
                failures.append(f"closure_hash:{cell['cell_id']}")
            if len(result.get("repeated_query_seconds", [])) != 5 or any(v <= 0 for v in result.get("repeated_query_seconds", [])):
                failures.append(f"repeated_query:{cell['cell_id']}:{method}")
            sampled = result.get("sampled_peak_rss_kib", 0)
            process_peak = result.get("process_max_rss_kib", 0)
            if result.get("complete_path_seconds", 0) <= 0 or result.get("peak_rss_kib", 0) <= 0:
                failures.append(f"resources:{cell['cell_id']}:{method}")
            if process_peak <= 0 or result.get("peak_rss_kib") != max(sampled, process_peak):
                failures.append(f"rss_endpoint:{cell['cell_id']}:{method}")
            if result.get("rss_endpoint_rule") != "max(sampled_peak_rss_kib, process_max_rss_kib)":
                failures.append(f"rss_rule:{cell['cell_id']}:{method}")
            if result.get("rss_sampling_target_ms") != 5 or result.get("rss_sampling_samples", 0) < 1:
                failures.append(f"rss_sampling:{cell['cell_id']}:{method}")
            input_path = root / f"inputs/s{seed}_n{size}_d{depth}_{stratum}.tsv"
            if result.get("input_bytes") != input_path.stat().st_size:
                failures.append(f"input_bytes:{cell['cell_id']}:{method}")
        if methods["sequential"].get("operations") != sequential_counts(kb, exact):
            failures.append(f"sequential_operations:{cell['cell_id']}")
        closure, counts, owner_hashes = replay_events(kb, workers)
        if closure != exact:
            failures.append(f"async_oracle_closure:{cell['cell_id']}")
        for method in ("asynchronous_hash", "asynchronous_bitmap"):
            if methods[method].get("operations") != counts:
                failures.append(f"async_event_counts:{cell['cell_id']}:{method}")
            if methods[method].get("owner_closure_sha256") != owner_hashes:
                failures.append(f"async_owner_hashes:{cell['cell_id']}:{method}")
    status = "R36_INDEPENDENT_AUDIT_PASS" if not failures else "R36_INDEPENDENT_AUDIT_FAIL"
    if answer_rows != 120 * 3 * 512:
        failures.append(f"answer_row_count:{answer_rows}")
        status = "R36_INDEPENDENT_AUDIT_FAIL"
    result = {"status": status, "cell_count": len(cells), "saved_answer_rows": answer_rows,
              "input_files": len(expected_inputs), "failures": failures,
              "independent_checks": ["seed-regenerated TSV", "agenda least-fixed-point oracle",
                                     "independent SplitMix owner assignment", "event routing and operation replay",
                                     "per-owner SHA-256 closure digests", "archive hashes"]}
    (root / args.output).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
