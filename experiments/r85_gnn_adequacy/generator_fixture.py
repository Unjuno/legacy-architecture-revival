#!/usr/bin/env python3
"""One-off generator mechanics fixture outside all R85 fit/dev seed ranges."""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from pathlib import Path

try:
    from .audit_data import bfs, marker_answer
    from .generate_fit_dev import make_graph, make_queries
except ImportError:
    from audit_data import bfs, marker_answer
    from generate_fit_dev import make_graph, make_queries


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    graph_seed = 98_500_017  # fixture-only identity; not present in R85 fit/dev seed lists.
    edges, permutation = make_graph(random.Random(graph_seed))
    groups = make_queries("r85_fixture_only_g0", edges, permutation)
    strata = Counter()
    total = bfs_mismatches = marker_mismatches = depth_mismatches = duplicate_queries = 0
    seen = set()
    for stratum, queries in groups.items():
        for query in queries:
            total += 1
            strata[stratum] += 1
            key = (tuple(query["facts"]), query["target"])
            if key in seen:
                duplicate_queries += 1
            seen.add(key)
            distance = bfs(edges, query["facts"])[query["target"]]
            label = int(distance is not None)
            bfs_mismatches += label != query["label"]
            depth_mismatches += distance != query["shortest_depth"]
            marker_mismatches += marker_answer(edges, query["facts"], query["target"]) != label
    expected = {"positive_depth_1": 4, "positive_depth_2": 4, "positive_depth_3": 4, "positive_depth_4": 4, "negative": 16}
    if dict(strata) != expected or total != 32 or bfs_mismatches or marker_mismatches or depth_mismatches or duplicate_queries:
        raise SystemExit("mechanics fixture failed")
    result = {
        "status": "MECHANICS_ONLY_NO_R85_SPLIT",
        "fixture_seed": graph_seed,
        "nodes": 16,
        "edges": len(edges),
        "query_count": total,
        "strata_counts": dict(sorted(strata.items())),
        "bfs_label_mismatches": bfs_mismatches,
        "bfs_depth_mismatches": depth_mismatches,
        "marker_bfs_mismatches": marker_mismatches,
        "duplicate_queries": duplicate_queries,
        "r85_training_or_scoring": False,
    }
    with open(args.output, "x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
