#!/usr/bin/env python3
"""Independent verifier for the R26 Task 18 train-only R-GCN adequacy run."""
from __future__ import annotations
import argparse, hashlib, json, random, re, tarfile
from pathlib import Path
import numpy as np
import torch
from torch import nn

ARCHIVE_SHA = "0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
MEMBER = "tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt"
SEEDS = (11, 22, 33)
WIDTH, BATCH = 128, 128


def sha(data):
    return hashlib.sha256(data).hexdigest()


def parse(raw):
    records, current, sid = [], [], -1
    for lineno, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        ntext, body = line.split(" ", 1)
        if int(ntext) == 1:
            sid += 1
            current = []
        if "\t" not in body:
            text = body
            if " fits inside the " in text:
                lhs, rhs = text[4:-1].split(" fits inside the ", 1)
                current.append((lhs, rhs))
            elif " is bigger than the " in text:
                lhs, rhs = text[4:-1].split(" is bigger than the ", 1)
                current.append((rhs, lhs))
            else:
                raise ValueError(f"unrecognized fact line {lineno}")
            continue
        question, label, support = body.split("\t")
        if question.startswith("Does the "):
            lhs, rhs = question[len("Does the "):-1].split(" fit in the ", 1)
            src, dst = lhs, rhs
        elif question.startswith("Is the "):
            lhs, rhs = question[len("Is the "):-1].split(" bigger than the ", 1)
            src, dst = rhs, lhs
        else:
            raise ValueError(f"unrecognized query line {lineno}")
        records.append({"story_id": sid, "line": int(ntext), "facts": list(current),
                        "source": src, "target": dst, "gold": label,
                        "support": [int(x) for x in support.split()]})
    return records


def split_ids(records, seed):
    ids = sorted({int(x["story_id"]) for x in records})
    random.Random(seed).shuffle(ids)
    n = max(1, round(.10 * len(ids)))
    return {"score": sorted(ids[:n]), "stop": sorted(ids[n:2*n]), "fit": sorted(ids[2*n:])}


def encode(records, node_count):
    out = []
    for ex in records:
        nouns = sorted({z for e in ex["facts"] for z in e} | {ex["source"], ex["target"]})
        ix = {x: i for i, x in enumerate(nouns)}
        x = torch.zeros((node_count, 2)); x[ix[ex["source"]], 0] = 1; x[ix[ex["target"]], 1] = 1
        a = torch.zeros((node_count, node_count))
        for u, v in ex["facts"]:
            a[ix[v], ix[u]] = 1
        out.append((x, a, ix[ex["target"]], int(ex["gold"] == "yes")))
    return out


class AuditNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.root1 = nn.Linear(2, WIDTH); self.rel1 = nn.Linear(2, WIDTH, bias=False)
        self.root2 = nn.Linear(WIDTH, WIDTH); self.rel2 = nn.Linear(WIDTH, WIDTH, bias=False)
        self.classifier = nn.Linear(WIDTH, 2)
    def forward(self, x, a, target):
        h = torch.relu(self.root1(x) + self.rel1(torch.bmm(a, x)))
        h = torch.relu(self.root2(h) + self.rel2(torch.bmm(a, h)))
        return self.classifier(h[torch.arange(len(h)), target])


def predict(model, rows, indices):
    output = []
    model.eval()
    with torch.no_grad():
        for start in range(0, len(indices), BATCH):
            selected = [rows[i] for i in indices[start:start+BATCH]]
            x = torch.stack([z[0] for z in selected]); a = torch.stack([z[1] for z in selected])
            t = torch.tensor([z[2] for z in selected])
            output.extend(model(x, a, t).argmax(-1).tolist())
    return output


def confidence(records, indices, predictions, seed):
    by_story = {}
    for idx, pred in zip(indices, predictions):
        by_story.setdefault(records[idx]["story_id"], []).append(int(pred == (records[idx]["gold"] == "yes")))
    ids = sorted(by_story); rng = np.random.default_rng(seed); values = np.empty(5000)
    for j in range(len(values)):
        chosen = rng.integers(0, len(ids), size=len(ids))
        sample = [v for k in chosen for v in by_story[ids[int(k)]]]
        values[j] = sum(sample) / len(sample)
    return [float(z) for z in np.quantile(values, [.025, .975])]


def digest_file(path):
    return sha(Path(path).read_bytes())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--archive", type=Path, required=True); ap.add_argument("--run", type=Path, required=True)
    args = ap.parse_args(); errors = []
    archive_bytes = args.archive.read_bytes()
    if sha(archive_bytes) != ARCHIVE_SHA:
        raise ValueError("source archive digest mismatch")
    with tarfile.open(args.archive, "r:gz") as tf:
        raw = tf.extractfile(MEMBER).read()
    records = parse(raw)
    summary = json.loads((args.run / "summary.json").read_text())
    env = json.loads((args.run / "environment.json").read_text())
    if env.get("train_member_sha256") != sha(raw): errors.append("train member digest mismatch")
    if env.get("test_member_accessed_hashed_or_parsed") is not False: errors.append("test access attestation is not false")
    node_count = max(len({y for e in x["facts"] for y in e} | {x["source"], x["target"]}) for x in records)
    if node_count != summary.get("max_entities_train_derived"): errors.append("train-derived node dimension mismatch")
    rows = encode(records, node_count)
    saved_splits = json.loads((args.run / "story_splits.json").read_text())
    saved_predictions = [json.loads(line) for line in (args.run / "score_predictions.jsonl").read_text().splitlines()]
    table = {(int(x["seed"]), int(x["example_index"])): x for x in saved_predictions}
    if len(table) != len(saved_predictions): errors.append("duplicate saved prediction key")
    metrics, accuracy_by_seed = [], {}
    for seed in SEEDS:
        expected = split_ids(records, seed)
        saved = next((x for x in saved_splits if x.get("seed") == seed), None)
        if saved is None or any(saved.get(f"{k}_story_ids") != expected[k] for k in expected):
            errors.append(f"group split mismatch seed={seed}")
        score_ids = [i for i, e in enumerate(records) if e["story_id"] in set(expected["score"])]
        model = AuditNet()
        model.load_state_dict(torch.load(args.run / f"rgcn_seed{seed}.pt", map_location="cpu", weights_only=True))
        pred = predict(model, rows, score_ids)
        correct = 0
        for i, p in zip(score_ids, pred):
            row = table.get((seed, i))
            label = "yes" if p else "no"
            ok = label == records[i]["gold"]
            correct += int(ok)
            if row is None or row.get("prediction") != label or row.get("gold") != records[i]["gold"] or row.get("correct") is not ok:
                errors.append(f"checkpoint/prediction mismatch seed={seed} example={i}")
        expected_keys = {(seed, i) for i in score_ids}
        actual_keys = {k for k in table if k[0] == seed}
        if actual_keys != expected_keys: errors.append(f"prediction coverage mismatch seed={seed}")
        acc = correct / len(score_ids); accuracy_by_seed[str(seed)] = acc
        interval = confidence(records, score_ids, pred, 26000 + seed)
        metric = next((x for x in summary["candidate_metrics"] if x["seed"] == seed), None)
        if metric is None or abs(metric["score_accuracy"] - acc) > 1e-12 or metric["score_story_bootstrap_95ci"] != interval:
            errors.append(f"score metric/bootstrap mismatch seed={seed}")
        for i in score_ids:
            # An independently written closure replay checks the graph semantics too.
            closure = {(a, b) for a, b in records[i]["facts"]}
            changed = True
            while changed:
                expanded = closure | {(a, d) for a, b in closure for c, d in closure if b == c}
                changed = expanded != closure; closure = expanded
            answer = (records[i]["source"], records[i]["target"]) in closure or records[i]["source"] == records[i]["target"]
            if answer != (records[i]["gold"] == "yes"):
                errors.append(f"classical oracle mismatch example={i}")
                break
        metrics.append(acc)
    mean = sum(metrics) / len(metrics); adequate = mean >= .95 and min(metrics) >= .90
    if abs(mean - summary["mean_score_accuracy"]) > 1e-12: errors.append("mean score accuracy mismatch")
    expected_status = "COMPARATOR_ADEQUACY_PASS" if adequate else "COMPARATOR_ADEQUACY_FAIL"
    if summary.get("status") != expected_status: errors.append("frozen adequacy decision mismatch")
    checksums = {}
    for line in (args.run / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1); checksums[name] = digest
    for name, expected in checksums.items():
        path = args.run / name
        if not path.is_file() or digest_file(path) != expected: errors.append(f"archive checksum mismatch {name}")
    report = {"audit": "PASS" if not errors else "FAIL", "errors": errors,
              "train_questions": len(records), "train_worlds": len({e["story_id"] for e in records}),
              "accuracy_by_seed": accuracy_by_seed, "mean_accuracy": mean,
              "adequacy": "PASS" if adequate else "FAIL", "official_test_opened_by_verifier": False}
    print(json.dumps(report, indent=2))
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
