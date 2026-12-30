"""Generate only preregistered graph facts and candidate query pairs (no labels)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from experiments.r101_teacher_pilot.common import (
    CANDIDATE_PAIRS_PER_HEAD, CLUSTERS_PER_SPLIT, DATA_SEEDS, DERIVED_RELATIONS,
    NODE_COUNT, PROGRAM_SEEDS, RELATIONS, canonical_rules, make_program,
    sha256_file, verify_freeze, write_jsonl,
)


def witness_for_program(program: dict, rng: np.random.Generator):
    permuted_nodes = [int(x) for x in rng.permutation(np.arange(NODE_COUNT))]
    path = [permuted_nodes[0], permuted_nodes[1], permuted_nodes[2]]
    edges = {
        (path[0], int(program["rules"][0]["body"][0]), path[1]),
        (path[1], int(program["rules"][0]["body"][1]), path[2]),
    }
    endpoints = {4: (path[0], path[-1])}
    unused_nodes = iter(permuted_nodes[3:])
    for row in program["rules"][1:]:
        head = int(row["head"])
        prior = head - 1
        left_rel, right_rel = map(int, row["body"])
        current = endpoints[prior]
        if left_rel == prior:
            new_node = next(unused_nodes)
            edges.add((current[1], right_rel, new_node))
            path.append(new_node)
            endpoints[head] = (current[0], new_node)
        else:
            new_node = next(unused_nodes)
            edges.add((new_node, left_rel, current[0]))
            path.insert(0, new_node)
            endpoints[head] = (new_node, current[1])
    return edges, endpoints, path


def make_graph(program: dict, split: str, index: int, rng: np.random.Generator):
    witness_edges, witness_endpoints, witness_path = witness_for_program(program, rng)
    edges = set(witness_edges)
    witness_nodes = set(witness_path)
    distractor_nodes = [node for node in range(NODE_COUNT) if node not in witness_nodes]
    for relation in RELATIONS:
        added = 0
        while added < 2:
            source, target = map(int, rng.choice(distractor_nodes, size=2, replace=False))
            if source == target:
                continue
            edge = (source, int(relation), target)
            if edge in edges:
                continue
            edges.add(edge)
            added += 1

    candidate_pairs = {}
    all_pairs = [(s, t) for s in range(NODE_COUNT) for t in range(NODE_COUNT) if s != t]
    for head in DERIVED_RELATIONS:
        witness = tuple(map(int, witness_endpoints[head]))
        # Keep the complete pair domain and randomize order, with the witness
        # fixed first for auditability. No query labels are produced here.
        remaining = [pair for pair in all_pairs if pair != witness]
        selected = [remaining[int(i)] for i in rng.permutation(len(remaining))]
        pairs = [list(witness)] + [list(pair) for pair in selected]
        candidate_pairs[str(head)] = pairs

    graph_id = f"p{program['program_seed']}_{split}_{index:05d}"
    request_candidates = {
        "graph_id": graph_id,
        "nodes": NODE_COUNT,
        "edges": [list(edge) for edge in sorted(edges)],
        "candidate_pairs": candidate_pairs,
    }
    audit = {
        "graph_id": graph_id,
        "split": split,
        "program_seed": int(program["program_seed"]),
        "graph_index": index,
        "witness_path": witness_path,
        "witness_endpoints": {str(k): list(v) for k, v in witness_endpoints.items()},
    }
    return request_candidates, audit


def generate(out_dir: Path, freeze_path: Path):
    freeze = verify_freeze(freeze_path, require_clean=True)
    freeze_hash = sha256_file(freeze_path)
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError(f"refusing to overwrite nonempty directory: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "code_freeze.json").write_text(freeze_path.read_text())
    program_entries = []
    input_entries = []
    for program_seed in PROGRAM_SEEDS:
        program = make_program(program_seed)
        program_dir = out_dir / f"program_{program_seed}"
        program_dir.mkdir()
        program_path = program_dir / "program.json"
        program_path.write_text(json.dumps(program, indent=2, sort_keys=True) + "\n")
        program_entries.append({"program_seed": program_seed, "path": str(program_path.relative_to(out_dir)),
                                "sha256": sha256_file(program_path)})
        for split in ("fit", "development"):
            rng = np.random.Generator(np.random.PCG64(DATA_SEEDS[program_seed][split]))
            rows, audit_rows = [], []
            for index in range(CLUSTERS_PER_SPLIT):
                row, audit = make_graph(program, split, index, rng)
                rows.append(row)
                audit_rows.append(audit)
            input_path = program_dir / f"{split}_candidate_inputs.jsonl"
            audit_path = program_dir / f"{split}_audit_metadata.jsonl"
            write_jsonl(input_path, rows)
            write_jsonl(audit_path, audit_rows)
            input_entries.append({
                "program_seed": program_seed, "split": split,
                "graph_clusters": len(rows), "data_seed": DATA_SEEDS[program_seed][split],
                "inputs_path": str(input_path.relative_to(out_dir)),
                "inputs_sha256": sha256_file(input_path),
                "audit_path": str(audit_path.relative_to(out_dir)),
                "audit_sha256": sha256_file(audit_path),
            })
    manifest = {
        "study_id": "R101_TEACHER_DEPTH_PILOT_001",
        "stage": "INPUT_ONLY_PRE_LABEL",
        "code_freeze_sha256": freeze_hash,
        "source_commit": freeze["git_commit"],
        "programs": program_entries,
        "splits": input_entries,
        "labels_generated": False,
        "rule_tables_are_separate_metadata": True,
    }
    manifest_path = out_dir / "input_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "INPUTS_ONLY_GENERATED", "programs": len(program_entries),
                      "split_files": len(input_entries), "manifest_sha256": sha256_file(manifest_path)}, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--freeze", required=True)
    args = parser.parse_args()
    generate(Path(args.out), Path(args.freeze))


if __name__ == "__main__":
    main()
