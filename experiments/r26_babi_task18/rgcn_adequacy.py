#!/usr/bin/env python3
"""Train-only, story-disjoint R-GCN adequacy screen for bAbI Task 18."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, subprocess, tarfile, time
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz"
ARCHIVE_SHA = "0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
TRAIN_MEMBER = "tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt"
SEEDS = (11, 22, 33)
WIDTH, BATCH, MAX_EPOCHS, PATIENCE = 128, 128, 100, 10


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_train(raw: bytes) -> list[dict]:
    examples, facts, story_id = [], [], -1
    for line_no, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        number_text, body = line.split(" ", 1)
        number = int(number_text)
        if number == 1:
            story_id += 1
            facts = []
        if "\t" not in body:
            if body.startswith("The ") and " fits inside the " in body:
                left, right = body[4:-1].split(" fits inside the ", 1)
                facts.append((left, right))  # smaller -> larger
            elif body.startswith("The ") and " is bigger than the " in body:
                left, right = body[4:-1].split(" is bigger than the ", 1)
                facts.append((right, left))  # the second noun is smaller
            else:
                raise ValueError(f"unrecognized Task 18 fact at source line {line_no}")
            continue
        fields = body.split("\t")
        if len(fields) != 3:
            raise ValueError(f"query must have question, label and support at line {line_no}")
        question, answer, support = fields
        if question.startswith("Does the ") and " fit in the " in question:
            a, b = question[len("Does the "):-1].split(" fit in the ", 1)
            source, target = a, b
        elif question.startswith("Is the ") and " bigger than the " in question:
            a, b = question[len("Is the "):-1].split(" bigger than the ", 1)
            source, target = b, a
        else:
            raise ValueError(f"unrecognized Task 18 query at source line {line_no}")
        if answer not in ("yes", "no"):
            raise ValueError(f"unsupported binary label at source line {line_no}")
        examples.append({"story_id": story_id, "line": number, "facts": list(facts),
                         "source": source, "target": target, "gold": answer,
                         "support": [int(x) for x in support.split()]})
    return examples


def reachable(edges, source, target):
    adj = {}
    for u, v in edges:
        adj.setdefault(u, set()).add(v)
    seen, todo = {source}, [source]
    while todo:
        u = todo.pop()
        for v in adj.get(u, ()):
            if v == target:
                return True
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return source == target


def encode(examples, node_count):
    rows = []
    for ex in examples:
        names = sorted({x for edge in ex["facts"] for x in edge} | {ex["source"], ex["target"]})
        if len(names) > node_count:
            raise ValueError("train-derived padded entity dimension is too small")
        ids = {name: i for i, name in enumerate(names)}
        x = torch.zeros((node_count, 2), dtype=torch.float32)
        x[ids[ex["source"]], 0] = 1.0
        x[ids[ex["target"]], 1] = 1.0
        a = torch.zeros((node_count, node_count), dtype=torch.float32)
        for u, v in ex["facts"]:
            a[ids[v], ids[u]] = 1.0  # A @ state sends smaller -> larger
        rows.append((x, a, ids[ex["target"]], int(ex["gold"] == "yes")))
    return rows


class RGCN(nn.Module):
    def __init__(self, width=WIDTH):
        super().__init__()
        self.root1, self.rel1 = nn.Linear(2, width), nn.Linear(2, width, bias=False)
        self.root2, self.rel2 = nn.Linear(width, width), nn.Linear(width, width, bias=False)
        self.classifier = nn.Linear(width, 2)

    def layer(self, x, a, root, relation):
        return torch.relu(root(x) + relation(torch.bmm(a, x)))

    def forward(self, x, a, target):
        h = self.layer(x, a, self.root1, self.rel1)
        h = self.layer(h, a, self.root2, self.rel2)
        return self.classifier(h[torch.arange(len(h), device=h.device), target])


def stack(rows, indices):
    selected = [rows[i] for i in indices]
    return (torch.stack([r[0] for r in selected]), torch.stack([r[1] for r in selected]),
            torch.tensor([r[2] for r in selected], dtype=torch.long),
            torch.tensor([r[3] for r in selected], dtype=torch.long))


def infer(model, rows, indices):
    model.eval()
    predictions = []
    with torch.no_grad():
        for start in range(0, len(indices), BATCH):
            x, a, t, _ = stack(rows, indices[start:start+BATCH])
            predictions.extend(model(x, a, t).argmax(-1).tolist())
    return predictions


def split_stories(examples, seed):
    story_ids = sorted({int(e["story_id"]) for e in examples})
    random.Random(seed).shuffle(story_ids)
    n = max(1, round(.10 * len(story_ids)))
    score_stories, stop_stories = set(story_ids[:n]), set(story_ids[n:2*n])
    fit_stories = set(story_ids[2*n:])
    fit = [i for i, e in enumerate(examples) if e["story_id"] in fit_stories]
    stop = [i for i, e in enumerate(examples) if e["story_id"] in stop_stories]
    score = [i for i, e in enumerate(examples) if e["story_id"] in score_stories]
    return fit, stop, score, {"fit": sorted(fit_stories), "stop": sorted(stop_stories), "score": sorted(score_stories)}


def story_ci(examples, indices, predictions, seed, reps=5000):
    by_story = {}
    for idx, pred in zip(indices, predictions):
        ex = examples[idx]
        by_story.setdefault(int(ex["story_id"]), []).append(int(pred == (ex["gold"] == "yes")))
    ids = sorted(by_story)
    rng = np.random.default_rng(seed)
    scores = np.empty(reps)
    for j in range(reps):
        chosen = rng.integers(0, len(ids), size=len(ids))
        values = [v for k in chosen for v in by_story[ids[int(k)]]]
        scores[j] = sum(values) / len(values)
    return [float(x) for x in np.quantile(scores, [.025, .975])]


def digest(path):
    return sha_bytes(Path(path).read_bytes())


def run(out: Path, registered_commit: str):
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != registered_commit or dirty:
        raise RuntimeError(f"clean registered commit required: expected={registered_commit}; current={head}; dirty={bool(dirty)}")
    archive_hash = digest(ARCHIVE)
    if archive_hash != ARCHIVE_SHA:
        raise ValueError("pinned bAbI archive digest mismatch")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    with tarfile.open(ARCHIVE, "r:gz") as tf:
        raw = tf.extractfile(TRAIN_MEMBER).read()
    parse_start = time.perf_counter()
    examples = parse_train(raw)
    parse_seconds = time.perf_counter() - parse_start
    node_count = max(len({x for edge in e["facts"] for x in edge} | {e["source"], e["target"]}) for e in examples)
    encode_start = time.perf_counter()
    rows = encode(examples, node_count)
    encode_seconds = time.perf_counter() - encode_start
    metrics, prediction_rows, split_records = [], [], []
    for seed in SEEDS:
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        fit, stop, score, story_splits = split_stories(examples, seed)
        split_records.append({"seed": seed,
                              "fit_story_ids": story_splits["fit"],
                              "stop_story_ids": story_splits["stop"],
                              "score_story_ids": story_splits["score"],
                              "fit_story_ids_sha256": sha_bytes(json.dumps(story_splits["fit"]).encode()),
                              "stop_story_ids_sha256": sha_bytes(json.dumps(story_splits["stop"]).encode()),
                              "score_story_ids_sha256": sha_bytes(json.dumps(story_splits["score"]).encode())})
        model = RGCN().cpu()
        optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
        best, best_epoch, best_state, stale = -1.0, 0, None, 0
        fit_start = time.perf_counter()
        for epoch in range(1, MAX_EPOCHS + 1):
            model.train()
            order = fit.copy()
            random.shuffle(order)
            for start in range(0, len(order), BATCH):
                selected = order[start:start+BATCH]
                x, a, t, y = stack(rows, selected)
                optimizer.zero_grad(set_to_none=True)
                loss = nn.functional.cross_entropy(model(x, a, t), y)
                loss.backward()
                nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
            stop_pred = infer(model, rows, stop)
            stop_accuracy = sum(p == rows[i][3] for i, p in zip(stop, stop_pred)) / len(stop)
            if stop_accuracy > best:
                best, best_epoch = stop_accuracy, epoch
                best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
                stale = 0
            else:
                stale += 1
            if stale >= PATIENCE:
                break
        fit_seconds = time.perf_counter() - fit_start
        model.load_state_dict(best_state)
        checkpoint = out / f"rgcn_seed{seed}.pt"
        torch.save(model.state_dict(), checkpoint)
        score_pred = infer(model, rows, score)
        gold = [rows[i][3] for i in score]
        accuracy = sum(p == y for p, y in zip(score_pred, gold)) / len(score)
        interval = story_ci(examples, score, score_pred, 26000 + seed)
        metrics.append({"seed": seed, "fit_questions": len(fit), "stop_questions": len(stop),
                        "score_questions": len(score), "best_epoch": best_epoch,
                        "best_stop_accuracy": best, "score_accuracy": accuracy,
                        "score_story_bootstrap_95ci": interval, "fit_seconds": fit_seconds,
                        "model_bytes": checkpoint.stat().st_size,
                        "parameter_bytes_fp32": sum(p.numel()*p.element_size() for p in model.parameters())})
        for idx, pred in zip(score, score_pred):
            ex = examples[idx]
            prediction_rows.append({"seed": seed, "example_index": idx, "story_id": ex["story_id"],
                                    "line": ex["line"], "gold": "yes" if rows[idx][3] else "no",
                                    "prediction": "yes" if pred else "no", "correct": pred == rows[idx][3]})
        # Frozen classical oracle comparison on the exact same score examples.
        for idx in score:
            if reachable(examples[idx]["facts"], examples[idx]["source"], examples[idx]["target"]) != bool(rows[idx][3]):
                raise RuntimeError("train-only semantic oracle disagrees with released label")
    mean_accuracy = sum(m["score_accuracy"] for m in metrics) / len(metrics)
    minimum = min(m["score_accuracy"] for m in metrics)
    adequate = mean_accuracy >= .95 and minimum >= .90
    summary = {"status": "COMPARATOR_ADEQUACY_PASS" if adequate else "COMPARATOR_ADEQUACY_FAIL",
               "confirmatory_h3": False, "test_member_accessed_hashed_or_parsed": False,
               "mean_score_accuracy": mean_accuracy, "minimum_seed_score_accuracy": minimum,
               "mean_gate": .95, "per_seed_gate": .90, "candidate_metrics": metrics,
               "train_member": TRAIN_MEMBER, "train_member_sha256": sha_bytes(raw),
               "archive_sha256": archive_hash, "questions": len(examples),
               "worlds": len({e["story_id"] for e in examples}), "max_entities_train_derived": node_count,
               "semantics": "prefix facts; directed smaller-to-larger; query label by transitive reachability",
               "classical_oracle": "train-score rows checked exact against prefix reachability for all seed splits",
               "architecture": {"name": "two-layer single-relation R-GCN", "width": WIDTH,
                                "node_features": ["is_query_source", "is_query_target"],
                                "attention": False, "entity_name_embeddings": False,
                                "relations": ["smaller_to_larger"], "aggregation": "sum",
                                "readout": "query-target node", "classes": ["no", "yes"],
                                "optimizer": "Adam lr 0.001", "batch_size": BATCH,
                                "max_epochs": MAX_EPOCHS, "patience": PATIENCE,
                                "gradient_norm_cap": 1.0, "seeds": list(SEEDS),
                                "story_split": "10% score, next 10% stop, remaining 80% fit"},
               "timing": {"train_parse_seconds": parse_seconds, "graph_encoding_seconds": encode_seconds},
               "environment": {"python": platform.python_version(), "torch": torch.__version__,
                               "numpy": np.__version__, "platform": platform.platform(),
                               "threads": torch.get_num_threads()}}
    (out / "score_predictions.jsonl").write_text("".join(json.dumps(x, separators=(",", ":"))+"\n" for x in prediction_rows))
    (out / "story_splits.json").write_text(json.dumps(split_records, indent=2)+"\n")
    (out / "summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    (out / "environment.json").write_text(json.dumps({"registered_commit": head, "runner_sha256": digest(__file__),
        "source_archive_sha256": archive_hash, "train_member_sha256": summary["train_member_sha256"],
        "test_member_accessed_hashed_or_parsed": False}, indent=2)+"\n")
    sums = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            sums.append(f"{digest(path)}  {path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(sums)+"\n")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("registered_commit")
    args = ap.parse_args()
    print(json.dumps(run(args.run, args.registered_commit), indent=2))


if __name__ == "__main__":
    main()
