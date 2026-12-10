#!/usr/bin/env python3
"""Train-only / validation-only R10 representation feasibility screen.

This script has no test-data path. It consumes only the committed synthetic
train/validation files in the mechanics archive.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import resource
import subprocess
import time
from collections import deque
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"

ROOT = Path(__file__).resolve().parents[2]
TRAIN = ROOT / "results/r10_generated_mechanics_20261204_r1/train.jsonl"
VALID = ROOT / "results/r10_generated_mechanics_20261204_r1/validation.jsonl"
MODEL = "distilbert/distilbert-base-uncased"
REV = "12040accade4e8a0f71eabdb258fecc2e7e948be"
LABELS = ("north", "south", "east", "west")
NAMES = ("bedroom", "bathroom", "kitchen", "office", "garden", "hallway")
P1 = {"north": "above", "south": "below", "east": "to the right of", "west": "to the left of"}
P2 = {"north": "located north of", "south": "located south of", "east": "located east of", "west": "located west of"}
P3 = {"north": "situated to the north of", "south": "situated to the south of", "east": "situated to the east of", "west": "situated to the west of"}
P4 = {"north": "lies north of", "south": "lies south of", "east": "lies east of", "west": "lies west of"}
P5 = {"north": "positioned above", "south": "positioned below", "east": "positioned right of", "west": "positioned left of"}
TEMPLATES = {"P1": P1, "P2": P2, "P3": P3, "P4": P4, "P5": P5}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def model_stack():
    import torch
    from transformers import AutoModel, AutoTokenizer
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REV, local_files_only=True)
    encoder = AutoModel.from_pretrained(MODEL, revision=REV, local_files_only=True).eval()
    for p in encoder.parameters():
        p.requires_grad_(False)
    return torch, tokenizer, encoder


def encode(texts: list[str], torch, tokenizer, encoder):
    vectors = []
    with torch.no_grad():
        for i in range(0, len(texts), 64):
            batch = tokenizer(texts[i:i + 64], padding=True, truncation=True,
                              max_length=64, return_tensors="pt")
            vectors.append(encoder(**batch).last_hidden_state[:, 0, :].cpu())
    return torch.cat(vectors, dim=0)


def parse_fact(text: str):
    for obj in NAMES:
        suffix = f"the {obj}."
        if text.endswith(suffix):
            prefix = text[:-len(suffix)]
            if not prefix.startswith("The "):
                continue
            body = prefix[4:]
            for subj in NAMES:
                marker = f"{subj} is "
                if body.startswith(marker):
                    return subj, body[len(marker):].strip(), obj
    return None


def parse_query(text: str):
    for src in NAMES:
        for dst in NAMES:
            if text == f"How do you go from the {src} to the {dst}?":
                return src, dst
    return None


def cue_for(direction: str, template: str) -> str:
    return direction + " of" if template == "CANONICAL" else TEMPLATES[template][direction]


def fit_head(seed: int, torch, features, labels, story_ids):
    import torch.nn as nn
    rng = random.Random(880000 + seed)
    unique = sorted(set(story_ids))
    rng.shuffle(unique)
    hold_stories = set(unique[:max(1, round(.10 * len(unique)))])
    fit_ids = [i for i, s in enumerate(story_ids) if s not in hold_stories]
    dev_ids = [i for i, s in enumerate(story_ids) if s in hold_stories]
    torch.manual_seed(seed)
    head = nn.Linear(features.shape[1], len(LABELS))
    opt = torch.optim.AdamW(head.parameters(), lr=.01, weight_decay=.01)
    best_score = -1.0
    best_state = None
    best_epoch = 0
    stale = 0
    history = []
    for epoch in range(1, 101):
        head.train()
        order = list(fit_ids)
        random.Random(seed * 1000 + epoch).shuffle(order)
        for start in range(0, len(order), 32):
            idx = order[start:start + 32]
            x = features[idx]
            y = torch.tensor([LABELS.index(labels[j]) for j in idx], dtype=torch.long)
            opt.zero_grad(set_to_none=True)
            loss = nn.functional.cross_entropy(head(x), y)
            loss.backward()
            opt.step()
        head.eval()
        with torch.no_grad():
            pred = head(features[dev_ids]).argmax(-1).tolist()
        score = sum(LABELS[p] == labels[i] for p, i in zip(pred, dev_ids)) / len(dev_ids)
        history.append({"epoch": epoch, "internal_story_holdout_accuracy": score})
        if score > best_score:
            best_score, best_epoch, stale = score, epoch, 0
            best_state = {k: v.detach().clone() for k, v in head.state_dict().items()}
        else:
            stale += 1
        if stale >= 10:
            break
    head.load_state_dict(best_state)
    return head, {"seed": seed, "best_epoch": best_epoch,
                  "internal_story_holdout_accuracy": best_score,
                  "fit_examples": len(fit_ids), "holdout_examples": len(dev_ids),
                  "history": history}


def predict_head(head, torch, features):
    head.eval()
    with torch.no_grad():
        return [LABELS[i] for i in head(features).argmax(-1).tolist()]


def compile_map(head, torch, tokenizer, encoder):
    cues = sorted({cue for template in TEMPLATES.values() for cue in template.values()})
    prompts = [f"The kitchen is {cue} the bathroom." for cue in cues]
    feats = encode(prompts, torch, tokenizer, encoder)
    labels = predict_head(head, torch, feats)
    return dict(zip(cues, labels))


def add_fact(graph, subject: str, direction: str, obj: str):
    if direction not in OPP:
        return
    graph.setdefault(obj, []).append((direction, subject))
    graph.setdefault(subject, []).append((OPP[direction], obj))


def answer(graph, source: str, target: str):
    queue = deque([source])
    pred = {source: None}
    while queue:
        cur = queue.popleft()
        if cur == target:
            path = []
            while pred[cur] is not None:
                prev, direction = pred[cur]
                path.append(direction)
                cur = prev
            return list(reversed(path))
        for direction, nxt in sorted(graph.get(cur, [])):
            if nxt not in pred:
                pred[nxt] = (cur, direction)
                queue.append(nxt)
    return None


def route_predictions(records, raw_labels, c_map, method, seed):
    out = []
    cursor = 0
    for story in records:
        predicted_facts = []
        for fact in story["facts"]:
            parsed = parse_fact(fact["text"])
            if parsed is None:
                cursor += 1
                continue
            subj, cue, obj = parsed
            if method == "A":
                direction = cue[:-3] if cue in {d + " of" for d in LABELS} else None
            elif method == "B":
                direction = raw_labels[cursor]
            elif method == "C":
                direction = c_map.get(cue)
            else:
                direction = fact["direction"]
            cursor += 1
            if direction is not None:
                predicted_facts.append((subj, direction, obj))
        graph = {}
        for subj, direction, obj in predicted_facts:
            add_fact(graph, subj, direction, obj)
        for qi, q in enumerate(story["queries"]):
            parsed_q = parse_query(q["text"])
            pred = answer(graph, *parsed_q) if parsed_q else None
            out.append({"seed": seed, "story_id": story["story_id"], "template_id": story["template_id"],
                        "query_index": qi, "method": method, "prediction": pred,
                        "gold": q["gold"], "correct": pred == q["gold"]})
    return out


def run(out: Path, registered_commit: str):
    head_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head_commit != registered_commit or dirty:
        raise RuntimeError(f"clean registered commit required; head={head_commit}, dirty={bool(dirty)}")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    train, valid = load(TRAIN), load(VALID)
    if any(r["split"] != "train" for r in train) or any(r["split"] != "validation" for r in valid):
        raise ValueError("unexpected split in fixed input archives")
    if any(r["template_id"] != "CANONICAL" for r in train):
        raise ValueError("training inputs must be canonical only")
    if any(r["template_id"] not in {"P1", "P2", "P3", "P4"} for r in valid):
        raise ValueError("validation template guard failed")
    torch, tokenizer, encoder = model_stack()
    train_facts = [(r["story_id"], f) for r in train for f in r["facts"]]
    train_features = encode([f["text"] for _, f in train_facts], torch, tokenizer, encoder)
    train_labels = [f["direction"] for _, f in train_facts]
    train_story_ids = [sid for sid, _ in train_facts]
    valid_fact_meta = [(r["story_id"], f) for r in valid for f in r["facts"]]
    valid_facts = [f for _, f in valid_fact_meta]
    valid_features = encode([f["text"] for f in valid_facts], torch, tokenizer, encoder)
    seeds = (17, 23, 41)
    model_records = {}
    query_rows = []
    relation_rows = []
    fit_seconds = {}
    for seed in seeds:
        t0 = time.perf_counter()
        head, fit_record = fit_head(seed, torch, train_features, train_labels, train_story_ids)
        fit_record["fit_seconds"] = time.perf_counter() - t0
        fit_seconds[str(seed)] = fit_record
        b_labels = predict_head(head, torch, valid_features)
        c_map = compile_map(head, torch, tokenizer, encoder)
        model_records[str(seed)] = {"weight": head.weight.detach().tolist(),
                                    "bias": head.bias.detach().tolist(),
                                    "compiled_cue_map": c_map}
        for i, ((story_id, fact), label) in enumerate(zip(valid_fact_meta, b_labels)):
            relation_rows.append({"seed": seed, "fact_index": i, "story_id": story_id,
                                 "text": fact["text"], "gold": fact["direction"], "B": label,
                                 "C": c_map.get(parse_fact(fact["text"])[1]),
                                 "cue": parse_fact(fact["text"])[1]})
        query_rows.extend(route_predictions(valid, b_labels, c_map, "A", seed))
        query_rows.extend(route_predictions(valid, b_labels, c_map, "B", seed))
        query_rows.extend(route_predictions(valid, b_labels, c_map, "C", seed))
        query_rows.extend(route_predictions(valid, [f["direction"] for f in valid_facts], c_map, "O", seed))
    metrics = {}
    for method in ("A", "B", "C", "O"):
        rows = [r for r in query_rows if r["method"] == method]
        metrics[method] = {"correct": sum(r["correct"] for r in rows), "total": len(rows),
                           "accuracy": sum(r["correct"] for r in rows) / len(rows)}
    status = "VALIDATION_CANDIDATE_PASS" if metrics["B"]["accuracy"] >= .85 and metrics["O"]["accuracy"] == 1.0 else "VALIDATION_CANDIDATE_FAIL"
    out.mkdir(parents=True, exist_ok=True)
    (out / "validation_queries.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in query_rows))
    (out / "validation_relations.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in relation_rows))
    (out / "heads.json").write_text(json.dumps(model_records, sort_keys=True))
    env = {"registered_commit": head_commit, "python": platform.python_version(),
           "torch": torch.__version__, "transformers": __import__("transformers").__version__,
           "device": "cpu", "threads": torch.get_num_threads(), "precision": "float32",
           "model": MODEL, "revision": REV, "train_sha256": digest(TRAIN), "validation_sha256": digest(VALID),
           "test_data_generated_or_accessed": False, "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    seed_metrics = {str(seed): {method: {"correct": sum(r["correct"] for r in query_rows if r["seed"] == seed and r["method"] == method),
                                            "total": sum(1 for r in query_rows if r["seed"] == seed and r["method"] == method),
                                            "accuracy": sum(r["correct"] for r in query_rows if r["seed"] == seed and r["method"] == method) / sum(1 for r in query_rows if r["seed"] == seed and r["method"] == method)}
                                  for method in ("A", "B", "C", "O")} for seed in seeds}
    summary = {"status": status, "fit_and_internal_holdout": fit_seconds,
               "seed_validation_query_metrics": seed_metrics, "validation_query_metrics": metrics,
               "training_stories": len(train), "training_facts": len(train_facts),
               "validation_stories": len(valid), "validation_facts": len(valid_facts),
               "validation_queries_per_seed": len(valid_facts) * 0 + sum(len(r["queries"]) for r in valid),
               "H1": "NOT_TESTED_CONFIRMATORY", "H2": "NOT_TESTED_CONFIRMATORY", "H3": "NOT_TESTED",
               "test_data_generated_or_accessed": False,
               "scope": "candidate adequacy screen on new project-generated synthetic path-finding worlds"}
    (out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    (out / "environment.json").write_text(json.dumps(env, indent=2, sort_keys=True) + "\n")
    sums = []
    for p in sorted(out.iterdir()):
        if p.is_file() and p.name != "SHA256SUMS":
            sums.append(f"{digest(p)}  {p.name}")
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, type=Path)
    ap.add_argument("--registered-commit", required=True)
    args = ap.parse_args()
    print(json.dumps(run(args.run, args.registered_commit), sort_keys=True))


if __name__ == "__main__":
    main()
