#!/usr/bin/env python3
"""Independent verifier for the finite integrated SHRUTI bank/join archive."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from collections import defaultdict, deque
from pathlib import Path

SEEDS = (11, 23, 37, 41, 59)
NS = (3, 4, 5, 6)
STRATA = ("sparse", "duplicate", "dense")
SMALL_K = (1, 2, 3, 4, 6)


def fail(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def regenerate(seed: int, n: int, stratum: str) -> dict:
    rng = random.Random(seed * 1009 + n * 97 + STRATA.index(stratum))
    domain = [f"e{i}" for i in range(n)]
    order = list(domain)
    rng.shuffle(order)
    u, v, w = order[0], order[1], order[2]
    if stratum == "sparse":
        p = [(u, v), (order[2], u)]
        q = [(v, w), (order[2], order[1])]
    elif stratum == "duplicate":
        p = [(u, v), (u, v), (order[2], u)]
        q = [(v, w), (v, w), (u, order[2])]
    elif stratum == "dense":
        anchor = order[0]
        p = [(x, anchor) for x in order]
        q = [(anchor, x) for x in order]
    else:
        raise ValueError(stratum)
    return {"seed": seed, "domain_size": n, "stratum": stratum, "entities": order,
            "rule": {"id": "r0", "left": ["P", "x", "y"], "right": ["Q", "y", "z"], "out": ["R", "x", "y", "z"]},
            "input_facts": [["P", *a] for a in p] + [["Q", *a] for a in q]}


def declarative_closure(theory: dict) -> set[tuple]:
    facts = {tuple(f) for f in theory["input_facts"]}
    while True:
        additions = set()
        left = [f for f in facts if f[0] == "P"]
        right = [f for f in facts if f[0] == "Q"]
        for p in left:
            for q in right:
                if p[2] == q[1]:
                    additions.add(("R", p[1], p[2], q[2]))
        new = additions - facts
        if not new:
            return facts
        facts.update(new)


def replay_finite(theory: dict, k: int) -> dict:
    """Separate replay: symbolic bank values plus iterator scheduling."""
    phase = {e: idx + 1 for idx, e in enumerate(theory["entities"])}
    unphase = {v: k for k, v in phase.items()}
    bank = {name: [] for name in ("P", "Q", "R")}
    seen = {name: set() for name in bank}
    todo = deque()
    accepted, dupes, dropped, candidates, derived = [], [], [], [], []

    def accept(symbolic_atom: tuple, origin: str) -> None:
        pred, *args = symbolic_atom
        phased = (pred, *(phase[x] for x in args))
        if phased in seen[pred]:
            dupes.append({"atom": list(phased), "source": origin})
            return
        if len(bank[pred]) == k:
            dropped.append({"atom": list(phased), "source": origin})
            return
        seen[pred].add(phased)
        bank[pred].append(phased)
        accepted.append({"atom": list(phased), "source": origin, "bank_index": len(bank[pred]) - 1})
        todo.append(phased)

    for row_index, atom in enumerate(theory["input_facts"]):
        accept(tuple(atom), f"fact:{row_index}")
    while todo:
        current = todo.popleft()
        predicate, args = current[0], current[1:]
        if predicate == "P":
            pairs = ((current, q) for q in list(bank["Q"]))
        elif predicate == "Q":
            pairs = ((p, current) for p in list(bank["P"]))
        else:
            continue
        for p, q in pairs:
            if p[2] != q[1]:
                continue
            record = {"p_bank": bank["P"].index(p), "q_bank": bank["Q"].index(q), "p": list(p), "q": list(q)}
            candidates.append(record)
            conclusion = ("R", unphase[p[1]], unphase[p[2]], unphase[q[2]])
            derived.append({"rule_id": "r0", "match_id": len(candidates) - 1,
                            "out": ["R", phase[conclusion[1]], phase[conclusion[2]], phase[conclusion[3]]]})
            accept(conclusion, f"rule:r0:match:{len(candidates)-1}")
    active = [list(x) for name in ("P", "Q", "R") for x in bank[name]]
    return {"phase_map": phase, "banks": {name: [list(x) for x in bank[name]] for name in bank},
            "accepted_events": accepted, "duplicate_events": dupes, "overflow_events": dropped,
            "match_events": candidates, "firing_events": derived, "active_atoms": sorted(active)}


def verify(run: Path) -> dict:
    errors: list[str] = []
    theories = json.loads((run / "theories.json").read_text())
    events = [json.loads(line) for line in (run / "bank_events.jsonl").read_text().splitlines() if line]
    rows = [json.loads(line) for line in (run / "query_results.jsonl").read_text().splitlines() if line]
    summary = json.loads((run / "summary.json").read_text())
    manifest = [line for line in (run / "SHA256SUMS").read_text().splitlines() if line.strip()]
    expected_theories = [regenerate(s, n, st) for s, n, st in itertools.product(SEEDS, NS, STRATA)]
    fail(theories == expected_theories, "theory regeneration mismatch", errors)
    expected_cells = []
    for theory in expected_theories:
        k_values = (*SMALL_K, theory["domain_size"] ** 2)
        oracle = declarative_closure(theory)
        phase = {e: i + 1 for i, e in enumerate(theory["entities"])}
        for k in k_values:
            cell_id = f"s{theory['seed']}_n{theory['domain_size']}_{theory['stratum']}_k{k}"
            got = replay_finite(theory, k)
            event = next((x for x in events if x.get("cell_id") == cell_id), None)
            fail(event is not None, f"missing event row {cell_id}", errors)
            if event is not None:
                fail((event.get("seed"), event.get("n"), event.get("stratum"), event.get("k")) ==
                     (theory["seed"], theory["domain_size"], theory["stratum"], k),
                     f"event metadata mismatch {cell_id}", errors)
                for key, val in got.items():
                    fail(event.get(key) == val, f"event mismatch {cell_id}.{key}", errors)
            wanted = []
            for x, y, z in itertools.product(theory["entities"], repeat=3):
                gold = ("R", x, y, z) in oracle
                pred_atom = ("R", phase[x], phase[y], phase[z])
                pred = pred_atom in {tuple(a) for a in got["active_atoms"]}
                wanted.append({"cell_id": cell_id, "seed": theory["seed"], "n": theory["domain_size"],
                               "stratum": theory["stratum"], "k": k, "query": [x, y, z],
                               "expected": gold, "prediction": pred})
            expected_cells.append((cell_id, wanted, oracle, got))
    expected_rows = [row for _, values, _, _ in expected_cells for row in values]
    fail(rows == expected_rows, "query row identities/order/predictions mismatch", errors)
    by_cell = {c: (query_rows, oracle, output) for c, query_rows, oracle, output in expected_cells}
    expected_summaries = []
    for cell_id, query_rows, oracle, output in expected_cells:
        parts = cell_id.split("_")
        n = int(parts[1][1:]); seed = int(parts[0][1:]); stratum = parts[2]; k = int(parts[3][1:])
        expected_summaries.append({"cell_id": cell_id, "seed": seed, "n": n, "stratum": stratum, "k": k,
            "oracle_atoms": len(oracle), "active_atoms": len(output["active_atoms"]), "query_count": len(query_rows),
            "correct": sum(r["expected"] == r["prediction"] for r in query_rows),
            "matches": len(output["match_events"]), "firings": len(output["firing_events"]),
            "duplicates": len(output["duplicate_events"]), "overflow": len(output["overflow_events"])})
    fail(summary.get("cell_summaries") == expected_summaries, "summary aggregation mismatch", errors)
    fail(summary.get("cells") == len(expected_cells), "cell count mismatch", errors)
    fail(summary.get("query_rows") == len(expected_rows), "query count mismatch", errors)
    fail(len(events) == len(expected_cells), "event row count mismatch", errors)
    checksum_errors = []
    for line in manifest:
        digest, rel = line.split("  ", 1)
        path = run / rel
        if not path.is_file() or file_sha(path) != digest:
            checksum_errors.append(rel)
    fail(not checksum_errors, f"checksum failures: {checksum_errors}", errors)
    full_parity = True
    for cell_id, _, oracle, output in expected_cells:
        if int(cell_id.rsplit("_k", 1)[1]) != int(cell_id.split("_n", 1)[1].split("_", 1)[0]) ** 2:
            continue
        prefix = cell_id.rsplit("_k", 1)[0]
        matching_theory = next(t for t in expected_theories if "s{}_n{}_{}".format(t["seed"], t["domain_size"], t["stratum"]) == prefix)
        entities_for = matching_theory["entities"]
        phase_map = {e: i + 1 for i, e in enumerate(entities_for)}
        actual = {tuple(x) for x in output["active_atoms"]}
        expected_phase = {(a[0], *(phase_map[x] for x in a[1:])) for a in oracle}
        if actual != expected_phase:
            full_parity = False
    fail(full_parity, "sufficient-capacity oracle parity failure", errors)
    status = "INTEGRATED_MECHANICS_AUDIT_PASS" if not errors and full_parity else "INTEGRATED_MECHANICS_AUDIT_FAIL"
    result = {"status": status, "errors": errors, "cells": len(expected_cells), "query_rows": len(expected_rows),
              "full_capacity_parity": full_parity, "checksum_errors": checksum_errors}
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--output", type=Path, default=None)
    args = ap.parse_args()
    result = verify(args.run)
    path = args.output or (args.run / "verification.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    if result["status"] != "INTEGRATED_MECHANICS_AUDIT_PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
