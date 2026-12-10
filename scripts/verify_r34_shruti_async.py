#!/usr/bin/env python3
"""Independent R34 input, least-fixed-point, message-ledger and output audit."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
import statistics
from collections import deque
from pathlib import Path

SEEDS = (101, 211, 307, 401, 503, 601, 701, 809, 907, 1009)
SIZES = (1000, 10000)
WORKERS = (2, 4)
PREDICATES = 256
ENTITIES = 256
QUERY_COUNT = 512
HUB_IDS = frozenset(range(64, 192))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def regenerate(seed: int, size: int, depth: int, stratum: str) -> dict:
    rng = random.Random(seed * 1000003 + size * 97 + depth * 17 + (1 if stratum == "hub" else 0))
    width = PREDICATES // depth
    layers = [range(i * width, (i + 1) * width) for i in range(depth)]
    edges = [(p, q) for li, left in enumerate(layers) for right in layers[li + 1:]
             for p in left for q in right]
    if stratum == "hub":
        edges = [(p, q) for p, q in edges if p in HUB_IDS or q in HUB_IDS]
    if len(edges) < size:
        raise AssertionError("registered edge capacity does not hold")
    rules = rng.sample(edges, size)
    facts = rng.sample(list(itertools.product(range(PREDICATES), range(ENTITIES))), size)
    queries = rng.sample(list(itertools.product(range(PREDICATES), range(ENTITIES))), QUERY_COUNT)
    return {"seed": seed, "size": size, "depth": depth, "stratum": stratum,
            "predicate_count": PREDICATES, "entity_count": ENTITIES,
            "layers": [list(x) for x in layers],
            "hub_predicates": sorted(HUB_IDS) if stratum == "hub" else [],
            "rules": [list(x) for x in sorted(rules)],
            "initial_facts": [list(x) for x in sorted(facts)],
            "queries": [list(x) for x in queries]}


def oracle(kb: dict) -> set[tuple[int, int]]:
    out = [[] for _ in range(PREDICATES)]
    for p, q in kb["rules"]:
        out[p].append(q)
    facts = {tuple(x) for x in kb["initial_facts"]}
    agenda = deque(facts)
    while agenda:
        p, entity = agenda.popleft()
        for q in out[p]:
            item = (q, entity)
            if item not in facts:
                facts.add(item)
                agenda.append(item)
    return facts


def sequential_counts(kb: dict) -> dict:
    out = [[] for _ in range(PREDICATES)]
    for p, q in kb["rules"]:
        out[p].append(q)
    known = {tuple(x) for x in kb["initial_facts"]}
    agenda = deque(sorted(known))
    checks = derived = 0
    while agenda:
        p, entity = agenda.popleft()
        for q in out[p]:
            checks += 1
            item = (q, entity)
            if item not in known:
                known.add(item)
                agenda.append(item)
                derived += 1
    return {"input_facts": len(kb["initial_facts"]), "unique_facts": len(known),
            "rule_checks": checks, "derived_facts": derived,
            "messages_sent": 0, "accepted_events": len(known)}


def canonical_hash(facts) -> str:
    payload = json.dumps([list(x) for x in sorted(facts)], separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def event_reference(kb: dict, workers: int) -> tuple[set[tuple[int, int]], dict, list[str]]:
    """Independent deterministic worklist replay of the asynchronous routing contract."""
    rng = random.Random(kb["seed"] * 7919 + workers * 104729 + kb["size"] + kb["depth"])
    owners = [rng.randrange(workers) for _ in range(PREDICATES)]
    by_worker = [dict() for _ in range(workers)]
    consumers = [set((owners[p],)) for p in range(PREDICATES)]
    for p, q in kb["rules"]:
        by_worker[owners[q]].setdefault(p, []).append(q)
        consumers[p].add(owners[q])
    routes = [sorted(x) for x in consumers]
    queues = [deque() for _ in range(workers)]
    initial_messages = 0
    for p, entity in kb["initial_facts"]:
        for dest in routes[p]:
            queues[dest].append((p, entity))
            initial_messages += 1
    seen = [set() for _ in range(workers)]
    local_owned = [set() for _ in range(workers)]
    accepted = checks = fired = derived_messages = 0
    cursor = 0
    while any(queues):
        wid = cursor % workers
        cursor += 1
        if not queues[wid]:
            continue
        p, entity = queues[wid].popleft()
        item = (p, entity)
        if item in seen[wid]:
            continue
        seen[wid].add(item)
        accepted += 1
        if owners[p] == wid:
            local_owned[wid].add(item)
        for q in by_worker[wid].get(p, ()):
            checks += 1
            fired += 1
            for dest in routes[q]:
                queues[dest].append((q, entity))
                derived_messages += 1
    closure = set().union(*local_owned)
    owner_hashes = [canonical_hash(local_owned[w]) for w in range(workers)]
    return closure, {"input_facts": len(kb["initial_facts"]), "unique_facts": len(closure),
                     "rule_checks": checks, "derived_activations": fired,
                     "messages_sent": initial_messages + derived_messages,
                     "initial_messages": initial_messages,
                     "route_rows": sum(len(x) for x in routes),
                     "accepted_events": accepted}, owner_hashes


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("archive", type=Path)
    ap.add_argument("--output", default="verification.json")
    args = ap.parse_args()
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
            expected_inputs.add(f"inputs/s{seed}_n{size}_d{depth}_{stratum}.json")
            for worker in WORKERS:
                expected_cells.add(f"s{seed}_n{size}_d{depth}_{stratum}_w{worker}")
    expected_files = expected_inputs | {"cells.jsonl", "environment.json", "summary.json"}
    if set(manifest) != expected_files:
        failures.append("archive_manifest_membership")
    raw_cells = [json.loads(x) for x in (root / "cells.jsonl").read_text().splitlines()]
    if len(raw_cells) != 120:
        failures.append("cell_count")
    if {x.get("cell_id") for x in raw_cells} != expected_cells:
        failures.append("cell_identity_coverage")
    inputs = {}
    for rel in sorted(expected_inputs):
        path = root / rel
        if not path.exists():
            failures.append(f"missing_input:{rel}")
            continue
        kb = json.loads(path.read_text())
        key = (kb["seed"], kb["size"], kb["depth"], kb["stratum"])
        if kb != regenerate(*key):
            failures.append(f"input_regeneration:{rel}")
        if len(kb["rules"]) != kb["size"] or len({tuple(x) for x in kb["rules"]}) != kb["size"]:
            failures.append(f"rule_count_unique:{rel}")
        if len(kb["initial_facts"]) != kb["size"] or len({tuple(x) for x in kb["initial_facts"]}) != kb["size"]:
            failures.append(f"fact_count_unique:{rel}")
        if len(kb["queries"]) != QUERY_COUNT or len({tuple(x) for x in kb["queries"]}) != QUERY_COUNT:
            failures.append(f"query_count_unique:{rel}")
        if any(not (p < q) for p, q in kb["rules"]):
            failures.append(f"acyclicity:{rel}")
        inputs[key] = (kb, oracle(kb))

    verified_rows = 0
    primary_cells = []
    for cell in raw_cells:
        seed, size, depth, stratum = (cell["seed"], cell["size"], cell["depth"], cell["stratum"])
        workers = cell["worker_count"]
        key = (seed, size, depth, stratum)
        if key not in inputs:
            failures.append(f"input_not_found:{cell.get('cell_id')}")
            continue
        kb, exact = inputs[key]
        if cell["cell_id"] != f"s{seed}_n{size}_d{depth}_{stratum}_w{workers}" or workers not in WORKERS:
            failures.append(f"cell_key:{cell.get('cell_id')}")
        methods = cell["methods"]
        if set(methods) != {"sequential", "asynchronous"}:
            failures.append(f"method_set:{cell['cell_id']}")
            continue
        expected_answers = [int(tuple(q) in exact) for q in kb["queries"]]
        for method, row in methods.items():
            verified_rows += len(row.get("answers", []))
            if row.get("answers") != expected_answers:
                failures.append(f"answer_vector:{cell['cell_id']}:{method}")
            if row.get("closure_count") != len(exact):
                failures.append(f"closure_count:{cell['cell_id']}:{method}")
            if method == "sequential" and row.get("closure_sha256") != canonical_hash(exact):
                failures.append(f"closure_hash:{cell['cell_id']}:sequential")
            if len(row.get("repeated_query_seconds", [])) != 5 or any(x <= 0 for x in row["repeated_query_seconds"]):
                failures.append(f"repeat_query_timing:{cell['cell_id']}:{method}")
            if row.get("complete_path_seconds", 0) <= 0 or row.get("sampled_peak_process_tree_rss_kib", 0) <= 0:
                failures.append(f"path_resources:{cell['cell_id']}:{method}")
            if row.get("rss_sampling_target_ms") != 5 or row.get("rss_sampling_samples", 0) < 1 or row.get("input_bytes") != (root / f"inputs/s{seed}_n{size}_d{depth}_{stratum}.json").stat().st_size:
                failures.append(f"measurement_binding:{cell['cell_id']}:{method}")
        closure, counts, owner_hashes = event_reference(kb, workers)
        async_row = methods["asynchronous"]
        if closure != exact or async_row.get("operations") != counts:
            failures.append(f"async_event_replay:{cell['cell_id']}")
        if async_row.get("owner_closure_sha256") != owner_hashes:
            failures.append(f"async_owner_closure_hash:{cell['cell_id']}")
        sequential_row = methods["sequential"]
        if sequential_row.get("operations") != sequential_counts(kb):
            failures.append(f"sequential_counter:{cell['cell_id']}")
        if stratum == "balanced":
            primary_cells.append(cell)

    status = "R34_INDEPENDENT_AUDIT_PASS" if not failures else "R34_INDEPENDENT_AUDIT_FAIL"
    report = {"status": status, "cell_count": len(raw_cells), "balanced_cell_count": len(primary_cells),
              "saved_answer_rows": verified_rows, "input_files": len(expected_inputs), "failures": failures,
              "independent_oracle": "agenda least-fixed-point; async event routing replay coded separately from runner"}
    (root / args.output).write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
