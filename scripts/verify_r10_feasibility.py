#!/usr/bin/env python3
"""Independent audit of the R10 train/validation representation screen."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRAIN = ROOT / "results/r10_generated_mechanics_20261204_r1/train.jsonl"
VALID = ROOT / "results/r10_generated_mechanics_20261204_r1/validation.jsonl"
MODEL = "distilbert/distilbert-base-uncased"
REV = "12040accade4e8a0f71eabdb258fecc2e7e948be"
LABELS = ("north", "south", "east", "west")
NAMES = ("bedroom", "bathroom", "kitchen", "office", "garden", "hallway")
VECTORS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}
TEMPLATES = {
    "P1": {"north": "above", "south": "below", "east": "to the right of", "west": "to the left of"},
    "P2": {"north": "located north of", "south": "located south of", "east": "located east of", "west": "located west of"},
    "P3": {"north": "situated to the north of", "south": "situated to the south of", "east": "situated to the east of", "west": "situated to the west of"},
    "P4": {"north": "lies north of", "south": "lies south of", "east": "lies east of", "west": "lies west of"},
    "P5": {"north": "positioned above", "south": "positioned below", "east": "positioned right of", "west": "positioned left of"},
}


def load_jsonl(path: Path):
    return [json.loads(s) for s in path.read_text().splitlines() if s]


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independent_encoder():
    import torch
    from transformers import AutoModel, AutoTokenizer
    torch.set_num_threads(1)
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REV, local_files_only=True)
    enc = AutoModel.from_pretrained(MODEL, revision=REV, local_files_only=True).eval()
    for p in enc.parameters():
        p.requires_grad_(False)
    return torch, tok, enc


def embed(sentences, torch, tok, enc):
    import torch as t
    vectors = []
    with t.no_grad():
        for start in range(0, len(sentences), 64):
            x = tok(sentences[start:start + 64], padding=True, truncation=True,
                    max_length=64, return_tensors="pt")
            vectors.append(enc(**x).last_hidden_state[:, 0, :].cpu())
    return torch.cat(vectors)


def independent_parse_fact(text):
    # Explicit alternation over the frozen entity inventory, separate from runner parsing.
    names = "|".join(map(re.escape, NAMES))
    m = re.fullmatch(rf"The ({names}) is (.+?) the ({names})\.", text)
    return m.groups() if m else None


def independent_parse_query(text):
    names = "|".join(map(re.escape, NAMES))
    m = re.fullmatch(rf"How do you go from the ({names}) to the ({names})\?", text)
    return m.groups() if m else None


def independent_path(graph, src, dst):
    frontier = [src]
    reached = {src: ()}
    while frontier:
        node = frontier.pop(0)
        if node == dst:
            return list(reached[node])
        for nxt, label in sorted(graph.get(node, []), key=lambda pair: (pair[1], pair[0])):
            if nxt not in reached:
                reached[nxt] = reached[node] + (label,)
                frontier.append(nxt)
    return None


def independent_answers(story, labels, cue_table, route):
    graph = {}
    for i, fact in enumerate(story["facts"]):
        parsed = independent_parse_fact(fact["text"])
        if not parsed:
            continue
        subject, cue, obj = parsed
        if route == "A":
            direction = cue[:-3] if cue in {d + " of" for d in LABELS} else None
        elif route == "B":
            direction = labels[i]
        elif route == "C":
            direction = cue_table.get(cue)
        elif route == "O":
            direction = fact["direction"]
        else:
            raise ValueError(route)
        if direction in OPP:
            graph.setdefault(obj, []).append((subject, direction))
            graph.setdefault(subject, []).append((obj, OPP[direction]))
    out = []
    for query in story["queries"]:
        pair = independent_parse_query(query["text"])
        pred = independent_path(graph, *pair) if pair else None
        out.append(pred)
    return out


def audit(run: Path):
    errors = []
    train, valid = load_jsonl(TRAIN), load_jsonl(VALID)
    heads = json.loads((run / "heads.json").read_text())
    saved_q = load_jsonl(run / "validation_queries.jsonl")
    saved_r = load_jsonl(run / "validation_relations.jsonl")
    summary = json.loads((run / "summary.json").read_text())
    environment = json.loads((run / "environment.json").read_text())
    torch, tok, enc = independent_encoder()
    vfacts = [f for story in valid for f in story["facts"]]
    vectors = embed([f["text"] for f in vfacts], torch, tok, enc)
    cue_list = sorted({cue for mp in TEMPLATES.values() for cue in mp.values()})
    cue_vectors = embed([f"The kitchen is {cue} the bathroom." for cue in cue_list], torch, tok, enc)
    query_lookup = {(r["seed"], r["method"], r["story_id"], r["query_index"]): r for r in saved_q}
    relation_lookup = {(r["seed"], r["fact_index"]): r for r in saved_r}
    metrics = {m: [0, 0] for m in ("A", "B", "C", "O")}
    for seed_text, record in heads.items():
        seed = int(seed_text)
        linear = torch.nn.Linear(vectors.shape[1], len(LABELS))
        linear.weight.data = torch.tensor(record["weight"])
        linear.bias.data = torch.tensor(record["bias"])
        with torch.no_grad():
            b_labels = [LABELS[i] for i in linear(vectors).argmax(-1).tolist()]
            compiled_predictions = [LABELS[i] for i in linear(cue_vectors).argmax(-1).tolist()]
        cue_table = dict(zip(cue_list, compiled_predictions))
        if record["compiled_cue_map"] != cue_table:
            errors.append(f"compiled_map:{seed}")
        fact_cursor = 0
        for story in valid:
            for local_i, fact in enumerate(story["facts"]):
                parsed = independent_parse_fact(fact["text"])
                label = b_labels[fact_cursor]
                cue = parsed[1] if parsed else None
                observed = relation_lookup.get((seed, fact_cursor))
                expected_c = cue_table.get(cue)
                if observed is None or observed["B"] != label or observed["C"] != expected_c or observed["gold"] != fact["direction"]:
                    errors.append(f"relation:{seed}:{story['story_id']}:{local_i}")
                fact_cursor += 1
            for method in ("A", "B", "C", "O"):
                expected = independent_answers(story, b_labels[fact_cursor-len(story["facts"]):fact_cursor], cue_table, method)
                for qi, (pred, q) in enumerate(zip(expected, story["queries"])):
                    saved = query_lookup.get((seed, method, story["story_id"], qi))
                    correct = pred == q["gold"]
                    if saved is None or saved["prediction"] != pred or saved["gold"] != q["gold"] or saved["correct"] != correct:
                        errors.append(f"query:{seed}:{method}:{story['story_id']}:{qi}")
                    metrics[method][0] += int(correct)
                    metrics[method][1] += 1
    recomputed = {m: {"correct": v[0], "total": v[1], "accuracy": v[0] / v[1]} for m, v in metrics.items()}
    for method, value in recomputed.items():
        if value != summary["validation_query_metrics"][method]:
            # Float division should reproduce exactly from the same integer counts.
            errors.append(f"summary_metric:{method}")
    if environment.get("test_data_generated_or_accessed") is not False or summary.get("test_data_generated_or_accessed") is not False:
        errors.append("test_access_flag")
    if len(train) != summary["training_stories"] or len(valid) != summary["validation_stories"]:
        errors.append("split_counts")
    for file, expected in (("validation_queries.jsonl", None), ("validation_relations.jsonl", None),
                           ("heads.json", None), ("summary.json", None), ("environment.json", None)):
        if not (run / file).is_file():
            errors.append(f"missing:{file}")
    result = {"status": "PASS" if not errors else "FAIL", "error_count": len(errors),
              "errors": errors[:100], "stories": len(valid), "facts": len(vfacts),
              "queries_per_seed": sum(len(r["queries"]) for r in valid),
              "metrics": recomputed, "train_sha256": sha(TRAIN), "validation_sha256": sha(VALID)}
    (run / "independent_verification.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, type=Path)
    args = ap.parse_args()
    result = audit(args.run)
    print(json.dumps(result, sort_keys=True))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
