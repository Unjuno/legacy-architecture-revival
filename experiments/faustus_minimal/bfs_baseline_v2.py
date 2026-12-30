#!/usr/bin/env python3
"""Secondary graph-search audit on archived R1 synthetic raw graphs."""
import argparse
import hashlib
import json
import platform
import statistics
from collections import defaultdict, deque
from pathlib import Path

try:
    from .marker_states import propagate_with_stats
except ImportError:
    from marker_states import propagate_with_stats


ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "results/faustus_representation_pilot/relation_task_v2_20261203/metrics.json"
INPUT_SHA256 = "b912ac81a7cfbf82dd6674cf9b5f76111c51955ae90303104e7069891da86f10"
PROTOCOL_COMMIT = "3118e83c10d597071689fe4112acb0adfe48fde1"
EXHAUSTIVE_CAP = 10_000
REGEX_TRANSITIONS = {
    (0, "I", False): 1,
    (1, "D", False): 1,
    (1, "S", False): 2,
    (2, "C", False): 3,
    (3, "D", False): 3,
}


def load_graph(raw_edges):
    graph = defaultdict(list)
    nodes = set()
    for source, link, inverse, target in raw_edges:
        graph[source].append((link, inverse, target))
        nodes.update((source, target))
    for source in graph:
        graph[source].sort()
    return dict(graph), nodes


def path_matches_elaboration(path):
    i = 0
    if not path or path[0] != ("I", False):
        return False
    i = 1
    while i < len(path) and path[i] == ("D", False):
        i += 1
    if i >= len(path) or path[i] != ("S", False):
        return False
    i += 1
    if i >= len(path) or path[i] != ("C", False):
        return False
    i += 1
    while i < len(path) and path[i] == ("D", False):
        i += 1
    return i == len(path)


def exhaustive_bounded_walks(graph, nodes, origin):
    """Enumerate all label-agnostic walks to the registered 4|V|-1 bound."""
    max_edges = max(0, 4 * len(nodes) - 1)
    pending = [(origin, (), 0)]
    endpoints = set()
    expansions = 0
    edge_extensions = 0
    capped = False
    max_depth = 0
    while pending:
        if expansions >= EXHAUSTIVE_CAP:
            capped = True
            break
        node, path, depth = pending.pop()
        expansions += 1
        max_depth = max(max_depth, depth)
        if path and path_matches_elaboration(path):
            endpoints.add(node)
        if depth < max_edges:
            outgoing = graph.get(node, ())
            edge_extensions += len(outgoing)
            for link, inverse, target in outgoing:
                pending.append((target, path + ((link, inverse),), depth + 1))
    return endpoints, {
        "path_prefixes_expanded": expansions,
        "edge_extensions_attempted": edge_extensions,
        "max_depth_reached": max_depth,
        "max_edges_bound": max_edges,
        "capped": capped,
    }


def regex_bfs(graph, origin):
    queue = deque(((origin, 0),))
    visited = set()
    endpoints = set()
    edge_attempts = 0
    while queue:
        node, state = queue.popleft()
        if (node, state) in visited:
            continue
        visited.add((node, state))
        if state == 3:
            endpoints.add(node)
        outgoing = graph.get(node, ())
        edge_attempts += len(outgoing)
        for link, inverse, target in outgoing:
            next_state = REGEX_TRANSITIONS.get((state, link, inverse))
            if next_state is not None:
                queue.append((target, next_state))
    return endpoints, {"state_expansions": len(visited), "edge_transition_attempts": edge_attempts}


def marker_endpoints(graph, origins):
    accepted, stats = propagate_with_stats(graph, origins)
    endpoints = {marker: set() for marker in origins}
    for concept, entries in accepted.items():
        for marker, shape, _path in entries:
            if shape == "Elaboration":
                endpoints[marker].add(concept)
    return endpoints, stats


def run(input_path, outdir):
    raw = input_path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    if actual_sha != INPUT_SHA256:
        raise ValueError(f"input hash mismatch: {actual_sha}")
    source_rows = json.loads(raw)
    rows = []
    for row in source_rows:
        graph, nodes = load_graph(row["graph_edges"])
        origins = row["origins"]
        per_marker = {}
        for marker, origin in origins.items():
            all_endpoints, all_stats = exhaustive_bounded_walks(graph, nodes, origin)
            bfs_endpoints, bfs_stats = regex_bfs(graph, origin)
            per_marker[marker] = {
                "exhaustive_endpoints": sorted(all_endpoints),
                "exhaustive_work": all_stats,
                "bfs_endpoints": sorted(bfs_endpoints),
                "bfs_work": bfs_stats,
            }
        marker_eps, marker_stats = marker_endpoints(graph, origins)
        per_marker["marker"] = {
            marker: sorted(marker_eps[marker]) for marker in origins
        }
        exhaustive_complete = all(not per_marker[m]["exhaustive_work"]["capped"] for m in origins)
        intersections = {}
        for method in ("exhaustive", "bfs", "marker"):
            endpoints = {}
            for marker in origins:
                if method == "marker":
                    endpoints[marker] = set(per_marker["marker"][marker])
                else:
                    endpoints[marker] = set(per_marker[marker][f"{method}_endpoints"])
            shared = endpoints[next(iter(origins))] & endpoints[list(origins)[1]]
            intersections[method] = sorted(shared)
        target = row["target"]
        rows.append({
            "seed": row["seed"],
            "example_index": row["example_index"],
            "source_system": row["system"],
            "class": row["class"],
            "prefix_d": row["prefix_d"],
            "suffix_d": row["suffix_d"],
            "gold": row["gold"],
            "target": target,
            "saved_prediction": row["predicted"],
            "origins": origins,
            "nodes": len(nodes),
            "method_records": per_marker,
            "shared_candidate_concepts": intersections,
            "target_candidate": {method: target in concepts for method, concepts in intersections.items()},
            "exhaustive_complete": exhaustive_complete,
            "marker_stats": marker_stats,
        })

    outdir.mkdir(parents=True, exist_ok=False)
    (outdir / "metrics.json").write_text(json.dumps(rows, indent=2) + "\n")
    summary = summarize(rows)
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    manifest = {
        "status": "EXPLORATORY_SECONDARY_SEARCH_AUDIT",
        "protocol": "research/R1_BFS_BASELINE_PLAN.md",
        "protocol_commit": PROTOCOL_COMMIT,
        "dataset_commit": "6d87300228568a9f7590a57fb8cecf4bd102e984",
        "input_path": str(input_path.relative_to(ROOT)) if input_path.is_relative_to(ROOT) else str(input_path),
        "input_sha256": actual_sha,
        "input_rows": len(source_rows),
        "exhaustive_path_prefix_cap_per_origin_graph": EXHAUSTIVE_CAP,
        "experiment_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "timings_measured": False,
        "limits": ["secondary analysis of already inspected synthetic data", "Double-Elaboration/Elaboration-path task only", "marker engine covers five path properties while BFS baselines cover Elaboration only", "work counts are not latency or energy", "exhaustive results are censored if cap reached"],
    }
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


def summarize(rows):
    systems = ("exhaustive", "bfs", "marker")
    results = {}
    for system in systems:
        relevant = [row for row in rows if system != "exhaustive" or row["exhaustive_complete"]]
        correct = [row for row in relevant if row["target_candidate"][system] == row["gold"]]
        results[system] = {
            "n": len(relevant),
            "capped_graph_records": sum(not row["exhaustive_complete"] for row in rows) if system == "exhaustive" else 0,
            "accuracy": len(correct) / len(relevant) if relevant else None,
            "candidate_set_matches_marker": sum(row["shared_candidate_concepts"][system] == row["shared_candidate_concepts"]["marker"] for row in relevant),
        }
    results["search_work"] = {}
    for system in systems:
        values = []
        edge_values = []
        for row in rows:
            if system == "exhaustive":
                if not row["exhaustive_complete"]:
                    continue
                values.append(sum(row["method_records"][m]["exhaustive_work"]["path_prefixes_expanded"] for m in row["origins"]))
                edge_values.append(sum(row["method_records"][m]["exhaustive_work"]["edge_extensions_attempted"] for m in row["origins"]))
            elif system == "bfs":
                values.append(sum(row["method_records"][m]["bfs_work"]["state_expansions"] for m in row["origins"]))
                edge_values.append(sum(row["method_records"][m]["bfs_work"]["edge_transition_attempts"] for m in row["origins"]))
            else:
                values.append(row["marker_stats"]["state_expansions"])
                edge_values.append(row["marker_stats"]["edge_transition_attempts"])
        results["search_work"][system] = {
            "n_graph_records": len(values),
            "state_or_prefix_expansions": {
                "sum": sum(values),
                "mean": statistics.mean(values) if values else None,
                "median": statistics.median(values) if values else None,
                "max": max(values) if values else None,
            },
            "edge_attempts_or_extensions": {
                "sum": sum(edge_values),
                "mean": statistics.mean(edge_values) if edge_values else None,
                "median": statistics.median(edge_values) if edge_values else None,
                "max": max(edge_values) if edge_values else None,
            },
        }
    cap_rows = [row for row in rows if not row["exhaustive_complete"]]
    return {
        "graph_records": len(rows),
        "unique_base_graphs": len({(r["seed"], r["example_index"]) for r in rows}),
        "target_candidate_accuracy": results,
        "search_work": results["search_work"],
        "exhaustive_cap_records": len(cap_rows),
        "bfs_marker_exact_candidate_set_agreement": results["bfs"]["candidate_set_matches_marker"],
        "exhaustive_marker_exact_candidate_set_agreement_completed": results["exhaustive"]["candidate_set_matches_marker"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=INPUT)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    run(args.input.resolve(), Path(args.out).resolve())


if __name__ == "__main__":
    main()
