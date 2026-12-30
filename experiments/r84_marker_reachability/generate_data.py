#!/usr/bin/env python3
"""Generate the frozen R84 project-authored reachability data."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import random
from pathlib import Path
from typing import Any

import networkx as nx


PLAN = Path(__file__).resolve().parents[2] / "research" / "R84_MULTISTEP_MARKER_H3_PLAN.md"
FIT_SEEDS = [83011, 83013, 83017, 83019, 83029]
DEV_SEEDS = [84011, 84013, 84017, 84019, 84029]
CONFIRM_SEEDS = [85011, 85013, 85017, 85019, 85029]
GROUP_DEPTHS = {
    "fit": [1, 2, 3, 4],
    "dev": [1, 2, 3, 4],
    "confirm": [5, 6, 7, 8],
}
POSITIVE_PER_DEPTH = {"fit": 4, "dev": 4, "confirm": 32}
NEGATIVE_PER_THEORY = {"fit": 16, "dev": 16, "confirm": 128}
THEORIES_PER_CLUSTER = 200
MAX_TRIALS = 1000


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def graph_hash(graph: nx.DiGraph) -> str:
    return nx.weisfeiler_lehman_graph_hash(graph, iterations=4, digest_size=16)


def make_graph(rng: random.Random) -> tuple[list[list[int]], list[int]]:
    edges: set[tuple[int, int]] = {(i, i + 1) for i in range(8)}
    for i in range(8):
        if rng.random() < 0.20:
            edges.add((i + 1, i))
    for i in range(9):
        for side in range(9, 16):
            if rng.random() < 0.25:
                edges.add((i, side))
    for side in range(9, 16):
        nxt = 9 + ((side - 9 + 1) % 7)
        edges.add((side, nxt))
    cycle = {(side, 9 + ((side - 9 + 1) % 7)) for side in range(9, 16)}
    for source in range(9, 16):
        for target in range(9, 16):
            if source == target or (source, target) in cycle:
                continue
            if rng.random() < 0.15:
                edges.add((source, target))
    permutation = list(range(16))
    rng.shuffle(permutation)
    permuted = sorted((permutation[s], permutation[t]) for s, t in edges)
    return [list(edge) for edge in permuted], permutation


def row_query(theory_id: str, facts: list[int], target: int, label: int, depth: int | None, stratum: str) -> dict[str, Any]:
    body = {"facts": sorted(facts), "target": target}
    qhash = digest(body)
    return {
        "facts": body["facts"],
        "target": target,
        "label": label,
        "shortest_depth": depth,
        "stratum": stratum,
        "query_sha256": qhash,
        "query_id": hashlib.sha256(f"{theory_id}:{qhash}".encode()).hexdigest(),
    }


def make_query_groups(theory_id: str, permutation: list[int], split: str) -> dict[str, list[dict[str, Any]]]:
    groups: dict[str, list[dict[str, Any]]] = {}
    for depth in GROUP_DEPTHS[split]:
        candidates = []
        for source in range(9 - depth):
            target = source + depth
            for mask in range(128):
                facts = [permutation[source]]
                facts.extend(permutation[9 + bit] for bit in range(7) if mask & (1 << bit))
                candidates.append(row_query(theory_id, facts, permutation[target], 1, depth, f"positive_depth_{depth}"))
        candidates.sort(key=lambda row: row["query_sha256"])
        needed = POSITIVE_PER_DEPTH[split]
        if len(candidates) < needed:
            raise RuntimeError(f"insufficient positive query candidates: {theory_id} depth={depth}")
        groups[f"positive_depth_{depth}"] = candidates[:needed]

    negatives = []
    for mask in range(1, 128):
        facts = [permutation[9 + bit] for bit in range(7) if mask & (1 << bit)]
        for target_index in range(9):
            negatives.append(row_query(theory_id, facts, permutation[target_index], 0, None, "negative"))
    negatives.sort(key=lambda row: row["query_sha256"])
    needed = NEGATIVE_PER_THEORY[split]
    if len(negatives) < needed:
        raise RuntimeError(f"insufficient negative query candidates: {theory_id}")
    groups["negative"] = negatives[:needed]
    return groups


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            rows.append(json.loads(line))
    return rows


def graph_from_row(row: dict[str, Any]) -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_nodes_from(range(16))
    graph.add_edges_from((int(a), int(b)) for a, b in row["edges"])
    return graph


def load_prior_graphs(paths: list[Path]) -> dict[str, list[tuple[str, nx.DiGraph]]]:
    by_hash: dict[str, list[tuple[str, nx.DiGraph]]] = {}
    for root in paths:
        for file in sorted(root.glob("*.jsonl")):
            for row in read_jsonl(file):
                graph = graph_from_row(row)
                by_hash.setdefault(graph_hash(graph), []).append((row["theory_id"], graph))
    return by_hash


def is_duplicate_or_isomorphic(graph: nx.DiGraph, by_hash: dict[str, list[tuple[str, nx.DiGraph]]]) -> bool:
    for _, prior in by_hash.get(graph_hash(graph), []):
        if set(graph.nodes()) == set(prior.nodes()) and set(graph.edges()) == set(prior.edges()):
            return True
        if nx.is_isomorphic(graph, prior):
            return True
    return False


def accept_graph(split: str, seed_cluster_index: int, graph_index: int, cluster_seed: int,
                 by_hash: dict[str, list[tuple[str, nx.DiGraph]]]) -> tuple[dict[str, Any], nx.DiGraph]:
    theory_id = f"{split}_c{seed_cluster_index}_g{graph_index:04d}"
    for trial in range(MAX_TRIALS):
        seed = cluster_seed * 2_000_003 + graph_index * 10_000 + trial
        rng = random.Random(seed)
        edges, permutation = make_graph(rng)
        graph = nx.DiGraph()
        graph.add_nodes_from(range(16))
        graph.add_edges_from(edges)
        if is_duplicate_or_isomorphic(graph, by_hash):
            continue
        row = {
            "theory_id": theory_id,
            "split": split,
            "seed_cluster_index": seed_cluster_index,
            "cluster_seed": cluster_seed,
            "graph_index": graph_index,
            "trial": trial,
            "rng_seed": seed,
            "n_nodes": 16,
            "edges": edges,
            "queries_by_stratum": make_query_groups(theory_id, permutation, split),
        }
        by_hash.setdefault(graph_hash(graph), []).append((theory_id, graph))
        return row, graph
    raise RuntimeError(f"SPLIT_FEASIBILITY_FAIL: unable to accept {theory_id} after {MAX_TRIALS} trials")


def write_split(path: Path, split: str, seeds: list[int], by_hash: dict[str, list[tuple[str, nx.DiGraph]]]) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for cluster_index, cluster_seed in enumerate(seeds):
            for graph_index in range(THEORIES_PER_CLUSTER):
                row, _ = accept_graph(split, cluster_index, graph_index, cluster_seed, by_hash)
                stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def write_confirmation(out: Path, by_hash: dict[str, list[tuple[str, nx.DiGraph]]]) -> None:
    input_path = out / "confirm_inputs.jsonl"
    gold_path = out / "confirm_gold.jsonl"
    subset_path = out / "timing_subsets.jsonl"
    with input_path.open("x", encoding="utf-8", newline="\n") as input_stream, \
         gold_path.open("x", encoding="utf-8", newline="\n") as gold_stream, \
         subset_path.open("x", encoding="utf-8", newline="\n") as subset_stream:
        for cluster_index, cluster_seed in enumerate(CONFIRM_SEEDS):
            for graph_index in range(THEORIES_PER_CLUSTER):
                row, _ = accept_graph("confirm", cluster_index, graph_index, cluster_seed, by_hash)
                theory_id = row["theory_id"]
                queries = []
                gold_rows = []
                groups = row["queries_by_stratum"]
                for stratum in sorted(groups):
                    for q in groups[stratum]:
                        queries.append({
                            "query_id": q["query_id"],
                            "query_sha256": q["query_sha256"],
                            "facts": q["facts"],
                            "target": q["target"],
                        })
                        gold_rows.append({
                            "query_id": q["query_id"],
                            "query_sha256": q["query_sha256"],
                            "label": q["label"],
                            "shortest_depth": q["shortest_depth"],
                            "stratum": q["stratum"],
                        })
                queries.sort(key=lambda q: q["query_id"])
                positive_depths = [5, 6, 7, 8]
                timing: dict[str, list[str]] = {}
                q1_strata = [f"positive_depth_{d}" for d in positive_depths] + ["negative"]
                q1_stratum = q1_strata[graph_index % len(q1_strata)]
                timing["1"] = [groups[q1_stratum][0]["query_id"]]
                for density, per_depth, negative_count in [(16, 2, 8), (64, 8, 32), (256, 32, 128)]:
                    selected = []
                    for depth in positive_depths:
                        selected.extend(q["query_id"] for q in groups[f"positive_depth_{depth}"][:per_depth])
                    selected.extend(q["query_id"] for q in groups["negative"][:negative_count])
                    timing[str(density)] = selected
                input_record = {
                    "theory_id": theory_id,
                    "n_nodes": 16,
                    "edges": row["edges"],
                    "queries": queries,
                }
                gold_record = {
                    "theory_id": theory_id,
                    "seed_cluster_index": cluster_index,
                    "cluster_seed": cluster_seed,
                    "graph_index": graph_index,
                    "trial": row["trial"],
                    "rng_seed": row["rng_seed"],
                    "gold": sorted(gold_rows, key=lambda q: q["query_id"]),
                }
                input_stream.write(json.dumps(input_record, sort_keys=True, separators=(",", ":")) + "\n")
                gold_stream.write(json.dumps(gold_record, sort_keys=True, separators=(",", ":")) + "\n")
                subset_stream.write(json.dumps({"theory_id": theory_id, "query_ids_by_q": timing}, sort_keys=True, separators=(",", ":")) + "\n")


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["fit_dev", "confirm"], required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--known-archive", type=Path, action="append", default=[])
    parser.add_argument("--code-lock", type=Path, required=True, help="JSON mapping of frozen relative code paths to SHA-256")
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit(f"refusing to overwrite existing archive: {args.out}")
    if args.stage == "confirm" and not args.known_archive:
        raise SystemExit("confirmation generation requires --known-archive for fit/development isomorphism checks")
    if args.stage == "fit_dev" and args.known_archive:
        raise SystemExit("fit_dev must not use prior archives")
    if not args.code_lock.is_file():
        raise SystemExit("data generation requires committed --code-lock")
    code_lock = json.loads(args.code_lock.read_text(encoding="utf-8"))
    if not code_lock or "experiments/r84_marker_reachability/generate_data.py" not in code_lock:
        raise SystemExit("code lock is empty or incomplete")
    if args.stage == "confirm" and not {"experiments/r84_marker_reachability/confirm_routes.py", "experiments/r84_marker_reachability/independent_predictions.py"}.issubset(code_lock):
        raise SystemExit("confirmation code lock omits timed route or independent evaluator")
    for rel_path, expected in code_lock.items():
        candidate = PLAN.parents[1] / rel_path
        if not candidate.is_file() or file_sha(candidate) != expected:
            raise SystemExit(f"frozen code hash mismatch: {rel_path}")
    args.out.mkdir(parents=True)
    by_hash = load_prior_graphs(args.known_archive)
    if args.stage == "fit_dev":
        write_split(args.out / "fit.jsonl", "fit", FIT_SEEDS, by_hash)
        write_split(args.out / "dev.jsonl", "dev", DEV_SEEDS, by_hash)
    else:
        write_confirmation(args.out, by_hash)
    plan_hash = file_sha(PLAN)
    script_hash = file_sha(Path(__file__).resolve())
    manifest = {
        "status": "GENERATED_UNVERIFIED",
        "stage": args.stage,
        "protocol_path": "research/R84_MULTISTEP_MARKER_H3_PLAN.md",
        "protocol_sha256": plan_hash,
        "generator_path": "experiments/r84_marker_reachability/generate_data.py",
        "generator_sha256": script_hash,
        "code_lock_path": str(args.code_lock),
        "code_lock_sha256": file_sha(args.code_lock),
        "code_lock": code_lock,
        "python": platform.python_version(),
        "networkx": nx.__version__,
        "environment_record": "experiments/r84_marker_reachability/environment.json",
        "environment_record_sha256": file_sha(PLAN.parents[1] / "experiments/r84_marker_reachability/environment.json"),
        "dependency_record": "experiments/r84_marker_reachability/dependencies.json",
        "dependency_record_sha256": file_sha(PLAN.parents[1] / "experiments/r84_marker_reachability/dependencies.json"),
        "fit_seeds": FIT_SEEDS,
        "dev_seeds": DEV_SEEDS,
        "confirm_seeds": CONFIRM_SEEDS,
        "theories_per_split": 1000,
        "theories_per_seed_cluster": THEORIES_PER_CLUSTER,
        "max_trials_per_slot": MAX_TRIALS,
        "known_archives": [str(x) for x in args.known_archive],
        "files": {},
    }
    for file in sorted(args.out.glob("*.jsonl")):
        manifest["files"][file.name] = {"bytes": file.stat().st_size, "sha256": file_sha(file)}
    manifest_path = args.out / "generation_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sums = []
    for file in sorted(args.out.iterdir()):
        if file.is_file() and file.name != "SHA256SUMS":
            sums.append(f"{file_sha(file)}  {file.name}")
    (args.out / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(json.dumps({"archive": str(args.out), "stage": args.stage, "files": manifest["files"]}, indent=2))


if __name__ == "__main__":
    main()
