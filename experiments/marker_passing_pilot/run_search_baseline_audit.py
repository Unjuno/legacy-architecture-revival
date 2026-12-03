#!/usr/bin/env python3
"""Compare exact fixed-label reachability search implementations."""
import argparse
import hashlib
import json
import platform
import random
import statistics
import sys
import time
from collections import deque
from pathlib import Path


def exhaustive_dfs(edges, source, target, pattern):
    scans = calls = 0
    def visit(node, pos):
        nonlocal scans, calls
        calls += 1
        if pos == len(pattern):
            return node == target
        found = False
        for nxt, label in edges[node]:
            scans += 1
            if label == pattern[pos] and visit(nxt, pos + 1):
                found = True
        return found
    return visit(source, 0), scans, calls, None


def state_search(edges, source, target, pattern, lifo=False):
    work = [(source, 0)] if lifo else deque([(source, 0)])
    seen = {(source, 0)}
    scans = pops = 0
    peak = len(work)
    while work:
        node, pos = work.pop() if lifo else work.popleft()
        pops += 1
        if pos == len(pattern) and node == target:
            return True, scans, pops, peak
        if pos == len(pattern):
            continue
        for nxt, label in edges[node]:
            scans += 1
            state = (nxt, pos + 1)
            if label == pattern[pos] and state not in seen:
                seen.add(state)
                work.append(state)
                peak = max(peak, len(work))
    return False, scans, pops, peak


def layer_sets(edges, source, target, pattern):
    frontier = {source}
    scans = 0
    peak = len(frontier)
    expansions = 0
    for label in pattern:
        following = set()
        expansions += len(frontier)
        for node in frontier:
            for nxt, edge_label in edges[node]:
                scans += 1
                if edge_label == label:
                    following.add(nxt)
        frontier = following
        peak = max(peak, len(frontier))
        if not frontier:
            break
    return target in frontier, scans, expansions, peak


def make_index(edges):
    start = time.perf_counter_ns()
    index = {node: {} for node in edges}
    for node, outgoing in edges.items():
        for nxt, label in outgoing:
            index[node].setdefault(label, []).append(nxt)
    return index, time.perf_counter_ns() - start


def indexed_layers(index, source, target, pattern):
    frontier = {source}
    scans = 0
    peak = len(frontier)
    expansions = 0
    for label in pattern:
        following = set()
        expansions += len(frontier)
        for node in frontier:
            neighbors = index[node].get(label, ())
            scans += len(neighbors)
            following.update(neighbors)
        frontier = following
        peak = max(peak, len(frontier))
        if not frontier:
            break
    return target in frontier, scans, expansions, peak


def deep_size(obj, seen=None):
    """Approximate reachable Python object bytes, counting identities once."""
    if seen is None:
        seen = set()
    ident = id(obj)
    if ident in seen:
        return 0
    seen.add(ident)
    size = sys.getsizeof(obj)
    if isinstance(obj, dict):
        size += sum(deep_size(k, seen) + deep_size(v, seen) for k, v in obj.items())
    elif isinstance(obj, (list, tuple, set, frozenset, deque)):
        size += sum(deep_size(item, seen) for item in obj)
    return size


def paired_size(first, second):
    seen = set()
    return deep_size(first, seen) + deep_size(second, seen)


def run_timed(fn):
    start = time.perf_counter_ns()
    result = fn()
    return result, time.perf_counter_ns() - start


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--seeds", nargs="+", type=int, default=[131, 149, 167])
    args = parser.parse_args()
    rows = []
    index_builds = []
    configs = []
    for seed in args.seeds:
        for nodes in (40, 80):
            for degree in (3, 6):
                for length in (3, 5, 7):
                    rng = random.Random(seed * 100000 + nodes * 100 + degree * 10 + length)
                    pattern = tuple((i * 3 + 1) % 4 for i in range(length))
                    edges = {node: [(rng.randrange(nodes), rng.randrange(4)) for _ in range(degree)] for node in range(nodes)}
                    queries = []
                    for positive in (True, False):
                        for _ in range(10):
                            if positive:
                                path = [rng.randrange(nodes) for _ in range(length + 1)]
                                for i, label in enumerate(pattern):
                                    edges[path[i]].append((path[i + 1], label))
                                source, target = path[0], path[-1]
                            else:
                                for _attempt in range(100000):
                                    source, target = rng.randrange(nodes), rng.randrange(nodes)
                                    if not exhaustive_dfs(edges, source, target, pattern)[0]:
                                        break
                                else:
                                    raise RuntimeError("negative query sampling exhausted")
                            queries.append((source, target, positive))
                    rng.shuffle(queries)
                    build_samples = []
                    index = None
                    for _ in range(10):
                        candidate, build_ns = make_index(edges)
                        build_samples.append(build_ns)
                        index = candidate
                    graph_bytes = deep_size(edges)
                    index_bytes = deep_size(index)
                    combined_bytes = paired_size(edges, index)
                    index_builds.append(dict(seed=seed, nodes=nodes, out_degree=degree, path_length=length,
                                             graph_edges=sum(map(len, edges.values())), index_entries=sum(len(v) for labels in index.values() for v in labels.values()),
                                             build_time_samples_ns=build_samples,
                                             median_build_time_ns=statistics.median(build_samples),
                                             graph_python_object_bytes=graph_bytes,
                                             index_python_object_bytes=index_bytes,
                                             combined_python_object_bytes=combined_bytes,
                                             incremental_index_python_object_bytes=combined_bytes-graph_bytes))
                    configs.append(dict(seed=seed, nodes=nodes, out_degree=degree, path_length=length,
                                        query_count=len(queries), graph_edges=sum(map(len, edges.values()))))
                    methods = [
                        ("exhaustive_dfs", lambda s, t: exhaustive_dfs(edges, s, t, pattern)),
                        ("deque_fifo_states", lambda s, t: state_search(edges, s, t, pattern)),
                        ("lifo_merged_states", lambda s, t: state_search(edges, s, t, pattern, lifo=True)),
                        ("layer_set_scan", lambda s, t: layer_sets(edges, s, t, pattern)),
                        ("layer_set_label_index", lambda s, t: indexed_layers(index, s, t, pattern)),
                    ]
                    for query_id, (source, target, gold) in enumerate(queries):
                        for method, fn in methods:
                            (predicted, edge_visits, work_items, peak_frontier), elapsed = run_timed(lambda: fn(source, target))
                            rows.append(dict(seed=seed, nodes=nodes, out_degree=degree, path_length=length,
                                             query_id=query_id, source=source, target=target, pattern=pattern,
                                             gold=gold, method=method, predicted=predicted, correct=predicted == gold,
                                             edge_visits=edge_visits, state_expansions=work_items, peak_frontier=peak_frontier,
                                             query_time_ns=elapsed))
    summaries = []
    for nodes in (40, 80):
        for degree in (3, 6):
            for length in (3, 5, 7):
                for method in ("exhaustive_dfs", "deque_fifo_states", "lifo_merged_states", "layer_set_scan", "layer_set_label_index"):
                    group = [r for r in rows if (r["nodes"], r["out_degree"], r["path_length"], r["method"]) == (nodes, degree, length, method)]
                    summaries.append(dict(nodes=nodes, out_degree=degree, path_length=length, method=method,
                                          n=len(group), positive_n=sum(r["gold"] for r in group),
                                          accuracy=sum(r["correct"] for r in group) / len(group),
                                          median_edge_visits=statistics.median(r["edge_visits"] for r in group),
                                          median_state_expansions=statistics.median(r["state_expansions"] for r in group),
                                          median_peak_frontier=statistics.median(r["peak_frontier"] for r in group if r["peak_frontier"] is not None) if any(r["peak_frontier"] is not None for r in group) else None,
                                          median_query_time_ns=statistics.median(r["query_time_ns"] for r in group)))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    (out / "metrics.json").write_text(json.dumps(rows, indent=2) + "\n")
    (out / "summary.json").write_text(json.dumps(summaries, indent=2) + "\n")
    manifest = dict(status="SYNTHETIC_SEARCH_BASELINE_AUDIT_COST_RERUN_NOT_CONFIRMATORY",
                    environment=dict(python=platform.python_version(), system=platform.system(), release=platform.release(),
                                     machine=platform.machine(), processor=platform.processor(), platform=sys.platform),
                    seeds=args.seeds, configurations=configs, index_builds=index_builds,
                    methods=["recursive exhaustive DFS", "deque FIFO state search", "LIFO merged-state search",
                             "layer-set DP with adjacency scans", "layer-set DP with per-node/per-label index"],
                    limitations=["synthetic fixed-label reachability only", "not FAUSTUS or language inference",
                                 "query latency excludes graph/index construction; index construction recorded separately",
                                 "Python wall-clock uncontrolled; edge visits count different work units for indexed vs scan methods",
                                 "Python object sizes use recursive sys.getsizeof and are implementation-specific estimates",
                                 "three graph seeds; no H3 inference"])
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for name in ("manifest.json", "metrics.json", "summary.json"):
        digest = hashlib.sha256((out / name).read_bytes()).hexdigest()
        with (out / "SHA256SUMS").open("a") as sums:
            sums.write(f"{digest}  {name}\n")
    print(json.dumps([r for r in summaries if r["nodes"] == 80 and r["out_degree"] == 6], indent=2))


if __name__ == "__main__":
    main()
