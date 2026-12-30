#!/usr/bin/env python3
"""Generate the frozen R85 fit/dev split only; this CLI has no confirm mode."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import random
import subprocess
import traceback
from pathlib import Path
from typing import Any

import networkx as nx

try:
    from .common import ROOT, sha_file, verify_code_lock
except ImportError:
    from common import ROOT, sha_file, verify_code_lock


PLAN_PATH = ROOT / "research/R85_GRAPH_EQUIVARIANT_ADEQUACY_PLAN.md"
FIT_SEEDS = (185011, 185013, 185017, 185019, 185029)
DEV_SEEDS = (185111, 185113, 185117, 185119, 185129)
THEORIES_PER_CLUSTER = 200
MAX_TRIALS = 1000


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def shortest_depth(edges: list[list[int]], facts: list[int], target: int) -> int | None:
    adjacency = [[] for _ in range(16)]
    for source, destination in edges:
        adjacency[source].append(destination)
    distances: list[int | None] = [None] * 16
    queue = []
    for fact in facts:
        if distances[fact] is None:
            distances[fact] = 0
            queue.append(fact)
    cursor = 0
    while cursor < len(queue):
        node = queue[cursor]
        cursor += 1
        for nxt in adjacency[node]:
            if distances[nxt] is None:
                distances[nxt] = distances[node] + 1  # type: ignore[operator]
                queue.append(nxt)
    return distances[target]


def make_graph(rng: random.Random) -> tuple[list[list[int]], list[int]]:
    edges: set[tuple[int, int]] = {(node, node + 1) for node in range(8)}
    for node in range(8):
        if rng.random() < 0.20:
            edges.add((node + 1, node))
    for backbone in range(9):
        for side in range(9, 16):
            if rng.random() < 0.25:
                edges.add((backbone, side))
    cycle = {(side, 9 + ((side - 9 + 1) % 7)) for side in range(9, 16)}
    edges.update(cycle)
    for source in range(9, 16):
        for target in range(9, 16):
            if source == target or (source, target) in cycle:
                continue
            if rng.random() < 0.15:
                edges.add((source, target))
    permutation = list(range(16))
    rng.shuffle(permutation)
    return [list(edge) for edge in sorted((permutation[a], permutation[b]) for a, b in edges)], permutation


def graph_from_edges(edges: list[list[int]]) -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_nodes_from(range(16))
    graph.add_edges_from((source, target) for source, target in edges)
    return graph


def graph_hash(graph: nx.DiGraph) -> str:
    return nx.weisfeiler_lehman_graph_hash(graph, iterations=4, digest_size=16)


def graph_is_duplicate(graph: nx.DiGraph, prior: dict[str, list[nx.DiGraph]]) -> bool:
    for old in prior.get(graph_hash(graph), []):
        if set(graph.edges()) == set(old.edges()) or nx.is_isomorphic(graph, old):
            return True
    return False


def make_query(theory_id: str, facts: list[int], target: int, label: int, depth: int | None, stratum: str) -> dict[str, Any]:
    facts = sorted(facts)
    body = {"facts": facts, "target": target}
    query_hash = sha_bytes(canonical(body))
    return {
        **body,
        "label": label,
        "shortest_depth": depth,
        "stratum": stratum,
        "query_sha256": query_hash,
        "query_id": sha_bytes(f"{theory_id}:{query_hash}".encode()),
    }


def make_queries(theory_id: str, edges: list[list[int]], permutation: list[int]) -> dict[str, list[dict[str, Any]]]:
    groups: dict[str, list[dict[str, Any]]] = {}
    for depth in range(1, 5):
        candidates = []
        for source in range(9 - depth):
            target = source + depth
            for mask in range(128):
                facts = [permutation[source]]
                facts.extend(permutation[9 + bit] for bit in range(7) if mask & (1 << bit))
                if shortest_depth(edges, facts, permutation[target]) == depth:
                    candidates.append(make_query(theory_id, facts, permutation[target], 1, depth, f"positive_depth_{depth}"))
        candidates.sort(key=lambda row: row["query_sha256"])
        if len(candidates) < 4:
            raise RuntimeError(f"insufficient true positive candidates at depth={depth}: {theory_id}")
        groups[f"positive_depth_{depth}"] = candidates[:4]

    negatives = []
    for mask in range(1, 128):
        facts = [permutation[9 + bit] for bit in range(7) if mask & (1 << bit)]
        for target_index in range(9):
            target = permutation[target_index]
            if shortest_depth(edges, facts, target) is None:
                negatives.append(make_query(theory_id, facts, target, 0, None, "negative"))
    negatives.sort(key=lambda row: row["query_sha256"])
    if len(negatives) < 16:
        raise RuntimeError(f"insufficient negative candidates: {theory_id}")
    groups["negative"] = negatives[:16]
    return groups


def build_theory(split: str, cluster_index: int, graph_index: int, cluster_seed: int,
                 prior: dict[str, list[nx.DiGraph]]) -> dict[str, Any]:
    theory_id = f"r85_{split}_c{cluster_index}_g{graph_index:04d}"
    for trial in range(MAX_TRIALS):
        rng_seed = cluster_seed * 2_000_003 + graph_index * 10_000 + trial
        edges, permutation = make_graph(random.Random(rng_seed))
        graph = graph_from_edges(edges)
        if graph_is_duplicate(graph, prior):
            continue
        row = {
            "theory_id": theory_id,
            "split": split,
            "seed_cluster_index": cluster_index,
            "cluster_seed": cluster_seed,
            "graph_index": graph_index,
            "trial": trial,
            "rng_seed": rng_seed,
            "n_nodes": 16,
            "edges": edges,
            "queries_by_stratum": make_queries(theory_id, edges, permutation),
        }
        prior.setdefault(graph_hash(graph), []).append(graph)
        return row
    raise RuntimeError(f"could not find a unique graph after {MAX_TRIALS} trials: {theory_id}")


def generate_split(path: Path, split: str, seeds: tuple[int, ...], prior: dict[str, list[nx.DiGraph]]) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for cluster_index, cluster_seed in enumerate(seeds):
            for graph_index in range(THEORIES_PER_CLUSTER):
                row = build_theory(split, cluster_index, graph_index, cluster_seed, prior)
                stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--code-lock", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit(f"refusing existing output path: {args.out}")
    if not args.code_lock.is_file():
        raise SystemExit("committed code lock required")
    lock = verify_code_lock(args.code_lock)
    if not lock or "experiments/r85_gnn_adequacy/generate_fit_dev.py" not in lock:
        raise SystemExit("code lock missing fit/dev generator")
    status = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if status:
        raise SystemExit("fit/dev data generation requires a clean locked checkout")
    source_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    args.out.mkdir(parents=True)
    partial_manifest = args.out / "generation_partial.json"
    partial_manifest.write_text(json.dumps({
        "status": "GENERATION_IN_PROGRESS",
        "source_commit": source_commit,
        "code_lock_sha256": sha_file(args.code_lock),
        "protocol_sha256": sha_file(PLAN_PATH),
        "warning": "Partial outputs are preserved and must not be resumed or trained on.",
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    try:
        prior: dict[str, list[nx.DiGraph]] = {}
        generate_split(args.out / "fit.jsonl", "fit", FIT_SEEDS, prior)
        generate_split(args.out / "dev.jsonl", "dev", DEV_SEEDS, prior)
    except Exception as exc:
        partial = {
            "status": "GENERATION_FAILED_PARTIAL_DO_NOT_USE",
            "source_commit": source_commit,
            "code_lock_sha256": sha_file(args.code_lock),
            "protocol_sha256": sha_file(PLAN_PATH),
            "error_type": type(exc).__name__,
            "error": str(exc),
            "traceback": traceback.format_exc(),
            "files": {},
        }
        for target in sorted(path for path in args.out.rglob("*") if path.is_file()):
            partial["files"][target.relative_to(args.out).as_posix()] = {
                "bytes": target.stat().st_size,
                "sha256": sha_file(target),
            }
        partial_manifest.write_text(json.dumps(partial, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise
    partial_manifest.unlink()
    manifest = {
        "status": "GENERATED_UNVERIFIED",
        "study": "R85 graph-equivariant comparator adequacy fit/dev only",
        "source_commit": source_commit,
        "license": "CC0-1.0",
        "python": platform.python_version(),
        "networkx": nx.__version__,
        "protocol_path": "research/R85_GRAPH_EQUIVARIANT_ADEQUACY_PLAN.md",
        "protocol_sha256": sha_file(PLAN_PATH),
        "generator_path": "experiments/r85_gnn_adequacy/generate_fit_dev.py",
        "generator_sha256": sha_file(Path(__file__)),
        "code_lock_path": str(args.code_lock),
        "code_lock_sha256": sha_file(args.code_lock),
        "code_lock": lock,
        "fit_cluster_seeds": list(FIT_SEEDS),
        "dev_cluster_seeds": list(DEV_SEEDS),
        "theories_per_split": 1000,
        "theories_per_cluster": THEORIES_PER_CLUSTER,
        "queries_per_theory": 32,
        "confirmation_generation_supported": False,
        "r84_training_data_or_predictions_read": False,
        "files": {},
    }
    for filename in ("fit.jsonl", "dev.jsonl"):
        target = args.out / filename
        manifest["files"][filename] = {"bytes": target.stat().st_size, "sha256": sha_file(target)}
    manifest_path = args.out / "generation_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    files = sorted(path for path in args.out.rglob("*") if path.is_file() and path.name != "SHA256SUMS")
    (args.out / "SHA256SUMS").write_text("".join(f"{sha_file(path)}  {path.relative_to(args.out).as_posix()}\n" for path in files), encoding="utf-8")
    print(json.dumps({"archive": str(args.out), "status": manifest["status"], "files": manifest["files"]}, indent=2))


if __name__ == "__main__":
    main()
