#!/usr/bin/env python3
"""Data-free generator/capacity fixture for R102 attempt 002."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from experiments.faustus_r102.generate_attempt002 import generate_graph
from scripts.verify_faustus_r102 import normalized_input, path_matches_table2

CELLS = ((256, 2), (256, 8), (800, 2), (800, 8), (800, 32), (1600, 8))
FIXTURE_SEEDS = (770001, 770003, 770007, 770009, 770011, 770013)


def verify():
    rows = []
    for seed, (nodes, degree) in zip(FIXTURE_SEEDS, CELLS):
        request, audit = generate_graph(seed, nodes, degree)
        validated = normalized_input(request)
        if set(request) != {"nodes", "edges", "origins"}:
            raise AssertionError("serving request contains audit-only data")
        if validated[0] != nodes or len(validated[2]) != 40:
            raise AssertionError(f"generator shape mismatch: N={nodes}, degree={degree}")
        if len(audit["witness_edges"]) != 40:
            raise AssertionError("generator did not create all witness sidecars")
        counts = {prop: 0 for prop in
                  ("Elaboration", "Ref", "Filler", "View", "Constraint")}
        graph_edges = set(validated[1])
        for marker, prop in audit["property_by_marker"].items():
            counts[prop] += 1
            witness = [tuple(edge) for edge in audit["witness_edges"][marker]]
            if any(edge not in graph_edges for edge in witness):
                raise AssertionError(f"witness edge missing from graph: {marker}")
            if not path_matches_table2(prop, witness):
                raise AssertionError(f"planted witness invalid for property {prop}")
        if set(counts.values()) != {8}:
            raise AssertionError("marker property allocation is not eight per class")
        rows.append({"fixture_seed": seed, "nodes": nodes, "degree": degree,
                     "unique_edges": len(validated[1]), "origins": len(validated[2]),
                     "witness_property_counts": counts,
                     "witness_capacity_pass": True})
    return {"status": "PASS", "scope": "data-free generator mechanics fixture",
            "benchmark_graphs_generated": False,
            "fixture_seeds_forbidden_in_attempt002": True,
            "input_schema": ["nodes", "edges", "origins"],
            "cells": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    report = verify()
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
