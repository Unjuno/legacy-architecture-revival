#!/usr/bin/env python3
"""Independent R85 fit/dev audit; does not import generator, marker, or trainer."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

import networkx as nx

try:
    from .common import sha_file as locked_sha_file, verify_code_lock
except ImportError:
    from common import sha_file as locked_sha_file, verify_code_lock


FIT_SEEDS = (185011, 185013, 185017, 185019, 185029)
DEV_SEEDS = (185111, 185113, 185117, 185119, 185129)


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def bfs(edges: list[list[int]], facts: list[int]) -> list[int | None]:
    adjacency = [[] for _ in range(16)]
    for source, target in edges:
        adjacency[source].append(target)
    distance: list[int | None] = [None] * 16
    queue: deque[int] = deque()
    for fact in facts:
        if distance[fact] is None:
            distance[fact] = 0
            queue.append(fact)
    while queue:
        source = queue.popleft()
        assert distance[source] is not None
        for target in adjacency[source]:
            if distance[target] is None:
                distance[target] = distance[source] + 1
                queue.append(target)
    return distance


def marker_answer(edges: list[list[int]], facts: list[int], target: int) -> int:
    """Separate monotone bitset fixed-point closure, not BFS."""
    reach = [1 << node for node in range(16)]
    for source, destination in edges:
        reach[source] |= 1 << destination
    changed = True
    while changed:
        changed = False
        for source in range(16):
            expanded = reach[source]
            pending = reach[source]
            while pending:
                bit = pending & -pending
                pending ^= bit
                node = bit.bit_length() - 1
                expanded |= reach[node]
            if expanded != reach[source]:
                reach[source] = expanded
                changed = True
    target_bit = 1 << target
    return int(any(reach[fact] & target_bit for fact in facts))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            try:
                rows.append(json.loads(line))
            except Exception as exc:
                raise ValueError(f"invalid JSON at {path}:{line_number}: {exc}") from exc
    return rows


def graph_from_edges(edges: list[list[int]]) -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_nodes_from(range(16))
    graph.add_edges_from((int(source), int(target)) for source, target in edges)
    return graph


def graph_hash(graph: nx.DiGraph) -> str:
    return nx.weisfeiler_lehman_graph_hash(graph, iterations=4, digest_size=16)


def prior_topologies(root: Path) -> list[tuple[str, nx.DiGraph]]:
    """Extract only theory IDs and edge lists from the prior R84 fit/dev archive."""
    sums_path = root / "SHA256SUMS"
    if not sums_path.is_file():
        raise ValueError(f"missing checksum manifest for topology reference: {root}")
    declared = set()
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        expected, filename = line.split("  ", 1)
        if filename in declared or filename == "SHA256SUMS":
            raise ValueError("invalid R84 checksum manifest")
        declared.add(filename)
        path = root / filename
        if not path.is_file() or sha_file(path) != expected:
            raise ValueError(f"R84 topology reference checksum mismatch: {filename}")
    for filename in ("fit.jsonl", "dev.jsonl"):
        if filename not in declared:
            raise ValueError(f"R84 checksum manifest does not cover {filename}")
    result = []
    for filename in ("fit.jsonl", "dev.jsonl"):
        path = root / filename
        if not path.is_file():
            continue
        for row in read_jsonl(path):
            result.append((row["theory_id"], graph_from_edges(row["edges"])))
    if not result:
        raise ValueError(f"no prior topology files in {root}")
    return result


def validate_split(path: Path, split: str, seeds: tuple[int, ...]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rows = read_jsonl(path)
    if len(rows) != 1000:
        raise ValueError(f"{split} must have 1000 theories; found {len(rows)}")
    topology_rows = []
    summary = []
    expected_groups = {f"positive_depth_{depth}": 4 for depth in range(1, 5)} | {"negative": 16}
    seen_ids: set[str] = set()
    for index, row in enumerate(rows):
        cluster_index, graph_index = divmod(index, 200)
        expected_id = f"r85_{split}_c{cluster_index}_g{graph_index:04d}"
        if row.get("theory_id") != expected_id or row.get("split") != split:
            raise ValueError(f"theory identity/order mismatch at {split} row {index}")
        if row.get("n_nodes") != 16 or row.get("cluster_seed") != seeds[cluster_index]:
            raise ValueError(f"node count/cluster seed mismatch: {expected_id}")
        if row.get("seed_cluster_index") != cluster_index or row.get("graph_index") != graph_index:
            raise ValueError(f"cluster/index mismatch: {expected_id}")
        trial = row.get("trial")
        if not isinstance(trial, int) or not 0 <= trial < 1000:
            raise ValueError(f"invalid trial number: {expected_id}")
        expected_rng_seed = seeds[cluster_index] * 2_000_003 + graph_index * 10_000 + trial
        if row.get("rng_seed") != expected_rng_seed:
            raise ValueError(f"PRNG derivation mismatch: {expected_id}")
        if expected_id in seen_ids:
            raise ValueError(f"duplicate theory ID: {expected_id}")
        seen_ids.add(expected_id)
        edges = row.get("edges")
        if not isinstance(edges, list) or edges != sorted(edges) or len(edges) != len({tuple(e) for e in edges}):
            raise ValueError(f"edge ordering/uniqueness failure: {expected_id}")
        if any(len(edge) != 2 or any(not isinstance(node, int) or node not in range(16) for node in edge) or edge[0] == edge[1] for edge in edges):
            raise ValueError(f"invalid edge: {expected_id}")
        topology_rows.append({"theory_id": expected_id, "edges": edges})
        groups = row.get("queries_by_stratum")
        if set(groups or {}) != set(expected_groups):
            raise ValueError(f"strata mismatch: {expected_id}")
        seen_query_pairs: set[tuple[tuple[int, ...], int]] = set()
        strata_counts: dict[str, tuple[int, int]] = {}
        correct = marker_correct = total = 0
        for stratum, expected_count in expected_groups.items():
            group = groups[stratum]
            if len(group) != expected_count:
                raise ValueError(f"query count mismatch: {expected_id}/{stratum}")
            if [item.get("query_sha256") for item in group] != sorted(item.get("query_sha256") for item in group):
                raise ValueError(f"query hash ordering mismatch: {expected_id}/{stratum}")
            stratum_correct = 0
            for query in group:
                facts, target = query.get("facts"), query.get("target")
                if not isinstance(facts, list) or not facts or facts != sorted(set(facts)) or any(node not in range(16) for node in facts) or target not in range(16):
                    raise ValueError(f"invalid query inputs: {expected_id}/{query.get('query_id')}")
                pair = (tuple(facts), target)
                if pair in seen_query_pairs:
                    raise ValueError(f"duplicate query in theory: {expected_id}/{query.get('query_id')}")
                seen_query_pairs.add(pair)
                body = {"facts": facts, "target": target}
                query_hash = hashlib.sha256(canonical(body)).hexdigest()
                query_id = hashlib.sha256(f"{expected_id}:{query_hash}".encode()).hexdigest()
                if query.get("query_sha256") != query_hash or query.get("query_id") != query_id:
                    raise ValueError(f"query identity/hash mismatch: {expected_id}/{query.get('query_id')}")
                distance = bfs(edges, facts)[target]
                expected_label = int(distance is not None)
                marker_label = marker_answer(edges, facts, target)
                if marker_label != expected_label:
                    raise ValueError(f"independent marker/BFS mismatch: {expected_id}/{query.get('query_id')}")
                expected_depth = distance if expected_label else None
                if query.get("label") != expected_label or query.get("shortest_depth") != expected_depth:
                    raise ValueError(f"independent BFS mismatch: {expected_id}/{query_id}")
                if stratum == "negative":
                    if expected_label or query.get("stratum") != "negative":
                        raise ValueError(f"negative stratum error: {expected_id}/{query_id}")
                else:
                    expected_stratum_depth = int(stratum.rsplit("_", 1)[1])
                    if expected_depth != expected_stratum_depth or query.get("stratum") != stratum:
                        raise ValueError(f"positive stratum/depth error: {expected_id}/{query_id}")
                correct += expected_label == query.get("label")
                marker_correct += marker_label == expected_label
                stratum_correct += 1
                total += 1
            strata_counts[stratum] = (stratum_correct, len(group))
        summary.append({"theory_id": expected_id, "queries": total, "bfs_label_agreement": correct == total, "marker_vs_bfs_exact": marker_correct == total, "strata": {name: {"correct": value[0], "total": value[1]} for name, value in strata_counts.items()}})
    return topology_rows, summary


def audit_isomorphisms(groups: list[tuple[str, list[dict[str, Any]]]], prior: list[tuple[str, nx.DiGraph]]) -> dict[str, int]:
    buckets: dict[str, list[tuple[str, nx.DiGraph, str]]] = defaultdict(list)
    exact_signatures = set()
    comparisons = {"within_r85": 0, "against_r84": 0}
    for prior_id, graph in prior:
        buckets[graph_hash(graph)].append((prior_id, graph, "r84"))
        exact_signatures.add(tuple(sorted(graph.edges())))
    for split, rows in groups:
        for row in rows:
            graph = graph_from_edges(row["edges"])
            signature = tuple(sorted(graph.edges()))
            if signature in exact_signatures:
                raise ValueError(f"exact labeled topology duplicate with prior theory: {split}/{row['theory_id']}")
            whash = graph_hash(graph)
            for old_id, old_graph, old_scope in buckets[whash]:
                if old_scope == split:
                    comparisons["within_r85"] += 1
                else:
                    comparisons["against_r84"] += 1
                if nx.is_isomorphic(graph, old_graph):
                    raise ValueError(f"isomorphism leakage: {old_scope}/{old_id} vs {split}/{row['theory_id']}")
            buckets[whash].append((row["theory_id"], graph, split))
            exact_signatures.add(signature)
    return comparisons


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--r84-archive", type=Path, required=True, help="topology-only disjointness reference")
    parser.add_argument("--code-lock", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    lock = verify_code_lock(args.code_lock)
    if "experiments/r85_gnn_adequacy/audit_data.py" not in lock:
        raise SystemExit("code lock missing independent data auditor")
    generation_manifest = json.loads((args.archive / "generation_manifest.json").read_text(encoding="utf-8"))
    if generation_manifest.get("status") != "GENERATED_UNVERIFIED" or generation_manifest.get("confirmation_generation_supported") is not False:
        raise ValueError("unexpected generation stage or confirmation-capable manifest")
    if any("confirm" in path.name.lower() for path in args.archive.rglob("*")):
        raise ValueError("fit/dev archive contains a confirmation-named artifact")
    if generation_manifest.get("code_lock_sha256") != locked_sha_file(args.code_lock):
        raise ValueError("generation and audit code locks differ")
    seen_hashes = set()
    for line in (args.archive / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        if name in seen_hashes or name == "SHA256SUMS":
            raise ValueError("duplicate/recursive result checksum entry")
        seen_hashes.add(name)
        target = args.archive / name
        if not target.is_file() or locked_sha_file(target) != expected:
            raise ValueError(f"archive checksum mismatch: {name}")
    actual_files = {p.relative_to(args.archive).as_posix() for p in args.archive.rglob("*") if p.is_file() and p.name != "SHA256SUMS"}
    if actual_files != seen_hashes:
        raise ValueError("archive checksum coverage mismatch")
    for filename, record in generation_manifest.get("files", {}).items():
        target = args.archive / filename
        if not target.is_file() or target.stat().st_size != record.get("bytes") or locked_sha_file(target) != record.get("sha256"):
            raise ValueError(f"generation manifest mismatch: {filename}")
    prior = prior_topologies(args.r84_archive)
    fit_topologies, fit_summary = validate_split(args.archive / "fit.jsonl", "fit", FIT_SEEDS)
    dev_topologies, dev_summary = validate_split(args.archive / "dev.jsonl", "dev", DEV_SEEDS)
    comparisons = audit_isomorphisms([("fit", fit_topologies), ("dev", dev_topologies)], prior)
    report = {
        "status": "PASS_DATA_AUDIT",
        "r85_fit_dev_rows": {"fit_theories": len(fit_topologies), "dev_theories": len(dev_topologies), "queries_per_split": 32_000},
        "independent_label_oracle": "stdlib BFS plus separate fixed-point bitset closure implemented in audit_data.py; generator and GNN model not imported",
        "r84_use": "topology IDs and edge lists only for exact/isomorphism disjointness; labels and predictions not accessed by audit logic",
        "r84_prior_theories": len(prior),
        "r84_topology_source_hashes": {name: locked_sha_file(args.r84_archive / name) for name in ("fit.jsonl", "dev.jsonl") if (args.r84_archive / name).is_file()},
        "code_lock_sha256": locked_sha_file(args.code_lock),
        "isomorphism_comparisons": comparisons,
        "input_hashes": {name: sha_file(args.archive / name) for name in ("fit.jsonl", "dev.jsonl")},
        "fit_theory_reports": fit_summary,
        "dev_theory_reports": dev_summary,
    }
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in {"fit_theory_reports", "dev_theory_reports"}}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
