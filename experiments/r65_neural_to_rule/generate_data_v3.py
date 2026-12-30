#!/usr/bin/env python3
"""Generate only R65 v3 train/development data; confirmation is intentionally sealed."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def make_rule_table(seed):
    rng = np.random.default_rng(seed)
    pairs = [(left, right) for left in range(4) for right in range(4)]
    permuted = list(np.asarray(pairs, dtype=object)[rng.permutation(16)])
    return {tuple(map(int, pair)): 4 + i // 4 for i, pair in enumerate(permuted)}


def one_step_closure(edges, rules):
    by_source = {}
    for source, relation, target in edges:
        by_source.setdefault((source, relation), []).append(target)
    derived = set()
    for source, r1, middle in edges:
        for r2 in range(4):
            for target in by_source.get((middle, r2), ()):
                derived.add((source, rules[(r1, r2)], target))
    return derived


def sample_cluster(split, prefix, index, n, rng, rules):
    cluster_id = f"r65_{split}_{index:05d}"
    entities = [f"{prefix}_{index:05d}_{node:02d}" for node in range(n)]
    by_head = {head: [(r1, r2) for (r1, r2), h in rules.items() if h == head] for head in range(4, 8)}
    witness = set()
    witness_nodes = rng.permutation(n)[:12]
    for head in range(4, 8):
        r1, r2 = by_head[head][int(rng.integers(0, len(by_head[head])))]
        witness_index = head - 4
        nodes = witness_nodes[witness_index * 3:(witness_index + 1) * 3]
        source, middle, target = (entities[int(x)] for x in nodes)
        witness.add((source, r1, middle))
        witness.add((middle, r2, target))

    edges = set(witness)
    for relation in range(4):
        need = n // 2
        added = 0
        while added < need:
            source_i, target_i = map(int, rng.integers(0, n, size=2))
            if source_i == target_i:
                continue
            edge = (entities[source_i], relation, entities[target_i])
            if edge in edges:
                continue
            edges.add(edge)
            added += 1

    closure = one_step_closure(edges, rules)
    queries = []
    for head in range(4, 8):
        positives = sorted((s, r, t) for s, r, t in closure if r == head and s != t)
        if not positives:
            raise RuntimeError(f"missing guaranteed witness for derived relation {head}")
        pos = positives[int(rng.integers(0, len(positives)))]
        negative_candidates = [(s, head, t) for s in entities for t in entities if s != t and (s, head, t) not in closure]
        if not negative_candidates:
            raise RuntimeError(f"no negative candidate for derived relation {head}")
        neg = negative_candidates[int(rng.integers(0, len(negative_candidates)))]
        queries.extend([
            {"query_id": f"{cluster_id}_q{len(queries):02d}", "source": pos[0], "relation": head, "target": pos[2], "answer": "TRUE"},
            {"query_id": f"{cluster_id}_q{len(queries)+1:02d}", "source": neg[0], "relation": head, "target": neg[2], "answer": "FALSE"},
        ])
    rng.shuffle(queries)
    edge_list = [list(edge) for edge in edges]
    rng.shuffle(edge_list)
    return {"cluster_id": cluster_id, "split": split, "entities": entities, "edges": edge_list, "queries": queries}


def write_jsonl(path, rows):
    with Path(path).open("x") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stage", choices=["development", "confirmation"], required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--config", default="experiments/r65_neural_to_rule/configuration_v3.json")
    args = p.parse_args()
    if args.stage == "confirmation":
        raise RuntimeError("R65 confirmation generation is not implemented and remains sealed")
    config = json.loads(Path(args.config).read_text())
    out = Path(args.output)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"refusing to overwrite nonempty output directory: {out}")
    out.mkdir(parents=True, exist_ok=True)
    table = make_rule_table(config["oracle_program"]["seed"])
    table_rows = [{"body1": a, "body2": b, "head": h} for (a, b), h in sorted(table.items())]
    oracle_file = out / "oracle_rule_table.json"
    oracle_file.write_text(json.dumps({"rules": table_rows}, indent=2, sort_keys=True) + "\n")
    generated = {}
    for split in ("train", "development"):
        spec = config["splits"][split]
        rng = np.random.default_rng(spec["seed"])
        low, high = spec["entities_half_open"]
        prefix = "r65v3tr" if split == "train" else "r65v3dv"
        even_sizes = np.arange(low + (low % 2), high, 2, dtype=int)
        rows = [sample_cluster(split, prefix, i, int(rng.choice(even_sizes)), rng, table) for i in range(spec["clusters"])]
        file = out / ("train.jsonl" if split == "train" else "development.jsonl")
        write_jsonl(file, rows)
        generated[split] = {"path": file.name, "clusters": len(rows), "sha256": sha(file)}
    manifest = {
        "study_id": "R65",
        "protocol_version": config["version"],
        "stage": "development",
        "config_sha256": sha(args.config),
        "generator_sha256": sha(Path(__file__)),
        "oracle_rule_table_sha256": sha(oracle_file),
        "splits": generated,
        "confirmation_generated": False,
        "warning": "oracle_rule_table.json is for ideal diagnostic and independent audit only; teacher training, extraction and student runtime must not read it",
    }
    (out / "data_manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, sort_keys=True))


if __name__ == "__main__":
    main()
