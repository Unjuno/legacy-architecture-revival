#!/usr/bin/env python3
"""Generate frozen R18 project-authored relational stories and path queries."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_PATH = ROOT / "experiments/r18_minilm_h1/template_manifest_v1.json"
RELATIONS = ["parent_of", "part_of", "located_in", "works_for"]
TEST_SEEDS = list(range(20261210, 20261220))
NAME_START = ["br", "cl", "dr", "fl", "gr", "pl", "st", "tr", "v", "z"]
NAME_MIDDLE = ["a", "e", "i", "o", "u"]
NAME_END = ["n", "m", "r", "s", "t", "v", "x", "z"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class NameFactory:
    def __init__(self, rng: random.Random, used: set[str]):
        self.rng = rng
        self.used = used

    def make(self) -> str:
        while True:
            value = (self.rng.choice(NAME_START) + self.rng.choice(NAME_MIDDLE)
                     + self.rng.choice(NAME_START) + self.rng.choice(NAME_END)
                     + str(self.rng.randrange(1000, 10000)))
            if value not in self.used:
                self.used.add(value)
                return value


def render(template: str, head: str, tail: str) -> str:
    return template.format(head=head, tail=tail)


def make_story(rng: random.Random, names: NameFactory, templates: dict, story_id: str,
               template_ids: list[int]) -> dict:
    n_path = rng.randint(2, 4)
    n_facts = rng.randint(max(4, n_path), 8)
    path_nodes = [names.make() for _ in range(n_path + 1)]
    facts = []
    path_relations = []
    for i in range(n_path):
        relation = rng.choice(RELATIONS)
        template_id = rng.choice(template_ids)
        head, tail = path_nodes[i], path_nodes[i + 1]
        facts.append({
            "fact_id": f"{story_id}-f{i:02d}", "head": head, "tail": tail,
            "relation": relation, "template_id": template_id,
            "text": render(templates[relation][template_id], head, tail),
        })
        path_relations.append(relation)
    for j in range(n_facts - n_path):
        relation = rng.choice(RELATIONS)
        template_id = rng.choice(template_ids)
        head, tail = names.make(), names.make()
        facts.append({
            "fact_id": f"{story_id}-f{n_path + j:02d}", "head": head, "tail": tail,
            "relation": relation, "template_id": template_id,
            "text": render(templates[relation][template_id], head, tail),
        })
    rng.shuffle(facts)
    neg_target = names.make()
    queries = [
        {"query_id": f"{story_id}-qpos", "relations": path_relations,
         "start": path_nodes[0], "target": path_nodes[-1], "answer": True},
        {"query_id": f"{story_id}-qneg", "relations": path_relations,
         "start": path_nodes[0], "target": neg_target, "answer": False},
    ]
    return {"story_id": story_id, "facts": facts, "queries": queries}


def make_split(count: int, seeds: list[int], templates: dict, template_ids: list[int],
               label: str, used_names: set[str]) -> list[dict]:
    rows = []
    for seed in seeds:
        rng = random.Random(seed)
        names = NameFactory(rng, used_names)
        per_seed = count // len(seeds)
        for local_i in range(per_seed):
            story_id = f"{label}-s{seed}-i{local_i:04d}"
            rows.append(make_story(rng, names, templates, story_id, template_ids))
    if len(rows) != count:
        raise ValueError(f"requested {count}, generated {len(rows)}")
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    manifest = json.loads(TEMPLATE_PATH.read_text())
    templates = manifest["templates"]
    used_names: set[str] = set()
    train = make_split(4000, [20261206], templates, [0, 1, 2, 3], "train", used_names)
    validation = make_split(200, [20261208], templates, [4, 5, 6, 7], "validation", used_names)
    test = make_split(1000, TEST_SEEDS, templates, [4, 5, 6, 7], "test", used_names)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, rows in (("train", train), ("validation", validation), ("test", test)):
        path = args.output_dir / f"{name}.jsonl"
        write_jsonl(path, rows)
        files[path.name] = {"stories": len(rows), "bytes": path.stat().st_size,
                            "sha256": sha256(path)}
    data_manifest = {
        "protocol": "R18 MiniLM relation representation feasibility/H1",
        "template_manifest": str(TEMPLATE_PATH.relative_to(ROOT)),
        "template_manifest_sha256": sha256(TEMPLATE_PATH),
        "generator_sha256": sha256(Path(__file__).resolve()),
        "relation_labels": RELATIONS,
        "split_files": files,
        "test_cluster_seeds": TEST_SEEDS,
        "test_evaluation_status": "SEALED_NOT_SCORED_BY_GENERATOR",
    }
    (args.output_dir / "data_manifest.json").write_text(json.dumps(data_manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output_dir": str(args.output_dir), "splits": {
        key: {"stories": val["stories"], "bytes": val["bytes"], "sha256": val["sha256"]}
        for key, val in files.items()}, "test_evaluation_status": data_manifest["test_evaluation_status"]}))


if __name__ == "__main__":
    main()
