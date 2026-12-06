#!/usr/bin/env python3
"""Descriptive score-separation audit for frozen R8 checkpoints on viewed dev only.

This script does not fit models, select a decision threshold, or alter R8 gates.
The R8 development split was already opened; outputs are exploratory diagnostics.
"""
from __future__ import annotations
import argparse, hashlib, json, math, sys
from pathlib import Path
import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
R8 = ROOT / "results/webnlg_relation_h1_feasibility_20261204_r3"
MODEL_DIR = Path("/tmp/r8diag-model")
MODEL_REV = "12040accade4e8a0f71eabdb258fecc2e7e948be"
MODEL_HASHES = {
    "config.json": "69c94b0222d5d1f4b0ad027ca7416cdafb98378cbbb8305d0bf47c9365c60c83",
    "tokenizer_config.json": "a025160ef0431f1a392f6f050c1310f4c5d9fb6f275932dbccba73c4d214bf10",
    "vocab.txt": "07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3",
    "tokenizer.json": "ce64fce797c24f68df90b40a3f74f579b336a493db14bd583fd520ea0d8c9a98",
    "model.safetensors": "5e3f1108e3cb34ee048634875d8482665b65ac713291a7e32396fb18f6ff0063",
}

def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def percentile(values, q):
    return float(np.quantile(np.asarray(values, dtype=np.float64), q))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    if a.output.exists():
        raise FileExistsError(a.output)
    model_files = {name: sha(MODEL_DIR / name) for name in MODEL_HASHES}
    if model_files != MODEL_HASHES:
        raise RuntimeError("pinned base model file hashes do not match the R27 artifact ledger")
    train_path = R8 / "inputs/train_records.json"
    dev_path = R8 / "inputs/dev_records.json"
    train = json.loads(train_path.read_text())
    dev = json.loads(dev_path.read_text())
    classes = sorted({p for row in train for triple in row["triples"] for p in (triple[1],)}) + ["NONE"]
    # Match the registered dataset construction: one row for every ordered pair.
    examples = []
    for row in dev:
        rels = {}
        for s, p, o in row["triples"]:
            rels.setdefault((s, o), set()).add(p)
        for pair in row["pairs"]:
            examples.append({"text": pair["text"], "subject": pair["subject"], "object": pair["object"],
                             "gold": sorted(rels.get((pair["subject"], pair["object"]), set())) or ["NONE"],
                             "entry_key": row["entry_key"]})
    class_ix = {name: i for i, name in enumerate(classes)}
    gold = np.zeros((len(examples), len(classes)), dtype=np.bool_)
    for i, ex in enumerate(examples):
        for label in ex["gold"]:
            if label in class_ix:
                gold[i, class_ix[label]] = True
    torch.set_num_threads(1)
    tok = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    tok.add_special_tokens({"additional_special_tokens": ["[SUBJ]", "[/SUBJ]", "[OBJ]", "[/OBJ]"]})
    class Net(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.encoder = AutoModel.from_pretrained(MODEL_DIR, local_files_only=True)
            self.encoder.resize_token_embeddings(len(tok))
            self.drop = torch.nn.Dropout(.1)
            self.head = torch.nn.Linear(self.encoder.config.hidden_size, len(classes))
        def forward(self, input_ids, attention_mask):
            return self.head(self.drop(self.encoder(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state[:, 0]))
    model = Net()
    summary = {}
    saved_predictions = [json.loads(line) for line in (R8 / "dev_predictions.jsonl").read_text().splitlines()]
    for seed in (17, 23, 29):
        ckmeta = json.loads((R8 / f"distilbert_seed{seed}_checkpoint.json").read_text())
        if ckmeta["revision"] != MODEL_REV or ckmeta["classes"] != classes:
            raise RuntimeError(f"checkpoint metadata mismatch for seed {seed}")
        state = {}
        for shard in ckmeta["shards"]:
            part = torch.load(R8 / shard["path"], map_location="cpu", weights_only=True)["state_dict"]
            overlap = set(state).intersection(part)
            if overlap:
                raise RuntimeError(f"duplicate checkpoint tensors: {sorted(overlap)[:3]}")
            state.update(part)
        model.load_state_dict(state, strict=True)
        model.eval()
        logits = []
        with torch.inference_mode():
            for start in range(0, len(examples), 16):
                batch = examples[start:start + 16]
                encoded = tok([x["text"] for x in batch], truncation=True, max_length=192,
                              padding=True, return_tensors="pt")
                logits.append(model(encoded["input_ids"], encoded["attention_mask"]).cpu().numpy())
        scores = np.concatenate(logits, axis=0)
        probs = 1.0 / (1.0 + np.exp(-scores))
        saved_seed = [r for r in saved_predictions if r.get("method") == f"B_seed{seed}"]
        if len(saved_seed) != len(dev):
            raise RuntimeError(f"saved prediction row count mismatch for seed {seed}")
        replay_positive = 0
        row_offset = 0
        for row, saved in zip(dev, saved_seed):
            if row["entry_key"] != saved.get("entry_key") or row["lid"] != saved.get("lid"):
                raise RuntimeError(f"saved prediction row identity mismatch for seed {seed}")
            current = []
            for pair_i, pair in enumerate(row["pairs"]):
                bits = probs[row_offset + pair_i, :-1] >= 0.5
                predicted = sorted(classes[j] for j, bit in enumerate(bits) if bit)
                current.append({"subject": pair["subject"], "object": pair["object"],
                                "gold_seen_relations": [r for r in pair.get("gold_relations", []) if r in class_ix and r != "NONE"],
                                "predicted_relations": predicted})
                replay_positive += len(predicted)
            if current != saved.get("pair_predictions"):
                raise RuntimeError(f"0.5 prediction replay mismatch for seed {seed}, entry {row['entry_key']}")
            row_offset += len(row["pairs"])
        positive = gold[:, :-1]
        negative = ~positive
        # Only properties observed in the registered train class list are included.
        pos_scores = probs[:, :-1][positive]
        neg_scores = probs[:, :-1][negative]
        threshold_prediction = probs[:, :-1] >= 0.5
        tp = int((threshold_prediction & positive).sum())
        fp = int((threshold_prediction & negative).sum())
        fn = int((~threshold_prediction & positive).sum())
        aucs = {}
        try:
            from sklearn.metrics import roc_auc_score
            aucs["micro_seen_property"] = float(roc_auc_score(positive.ravel(), probs[:, :-1].ravel()))
        except ValueError:
            aucs["micro_seen_property"] = None
        # Threshold sweep is diagnostic only; best F1 must never select a new threshold.
        best_f1 = {"f1": -1.0, "threshold": None}
        for threshold in np.linspace(0.0, 1.0, 1001):
            pred = probs[:, :-1] >= threshold
            tp_t = int((pred & positive).sum()); fp_t = int((pred & negative).sum()); fn_t = int((~pred & positive).sum())
            f1 = (2 * tp_t / (2 * tp_t + fp_t + fn_t)) if (2 * tp_t + fp_t + fn_t) else 0.0
            if f1 > best_f1["f1"]:
                best_f1 = {"f1": float(f1), "threshold": float(threshold)}
        summary[str(seed)] = {
            "saved_0_5_prediction_replay": "PASS",
            "replayed_pair_rows": len(examples),
            "replayed_positive_labels": replay_positive,
            "checkpoint_sha256": {s["path"]: sha(R8 / s["path"]) for s in ckmeta["shards"]},
            "threshold_0_5": {"positive_predictions": int(threshold_prediction.sum()), "tp": tp, "fp": fp, "fn": fn,
                              "positive_micro_f1": float(2 * tp / (2 * tp + fp + fn)) if 2 * tp + fp + fn else 0.0},
            "gold": {"positive_labels": int(positive.sum()), "negative_classified_slots": int(negative.sum()),
                     "positive_score_min": float(pos_scores.min()), "positive_score_max": float(pos_scores.max()),
                     "positive_score_p50": percentile(pos_scores, .5), "positive_score_p90": percentile(pos_scores, .9),
                     "negative_score_max": float(neg_scores.max()), "negative_score_p99": percentile(neg_scores, .99)},
            "auc": aucs,
            "threshold_sweep_exploratory_only": {"maximum_micro_f1": best_f1["f1"], "argmax_threshold_not_for_use": best_f1["threshold"]},
        }
    out = {
        "study_id": "R8_POSTHOC_SCORE_SEPARATION_AUDIT",
        "status": "EXPLORATORY_DESCRIPTIVE_ONLY",
        "hypotheses": {"H1": "NOT_CONFIRMED", "H2": "NOT_RUN", "H3": "NOT_RUN"},
        "data_boundary": "previously opened R8 train/dev only; no confirmation or official test data",
        "warning": "This viewed-dev diagnostic does not revise R8 gates, select a deployable threshold, or authorize confirmatory claims.",
        "environment": {"torch": torch.__version__, "transformers": __import__("transformers").__version__,
                        "tokenizers": __import__("tokenizers").__version__, "model_revision": MODEL_REV,
                        "base_model_file_sha256": model_files},
        "input_sha256": {"train_records": sha(train_path), "dev_records": sha(dev_path)},
        "classes": len(classes), "dev_pair_rows": len(examples),
        "results_by_seed": summary,
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": out["status"], "seeds": list(summary), "output": str(a.output)}, sort_keys=True))

if __name__ == "__main__":
    main()
