#!/usr/bin/env python3
"""Train-template-only lexical cue diagnostic; never reads eval split text."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
from pathlib import Path

import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("registry", type=Path)
    args = parser.parse_args()
    path = args.registry if args.registry.is_absolute() else ROOT / args.registry
    registry = json.loads(path.read_text())
    train = [lineage for lineage in registry.get("lineages", []) if lineage.get("split") == "train"]
    texts, labels, groups = [], [], []
    for lineage in train:
        for label in ("I", "D", "S", "C", "F"):
            text = lineage["templates"][label]["text"]
            texts.append(text.replace("{a}", "sourceentity").replace("{b}", "targetentity"))
            labels.append(label)
            groups.append(lineage["lineage_id"])
    if len(set(groups)) != 12 or len(texts) != 60:
        raise ValueError(f"expected only 12 train lineages / 60 templates, got {len(set(groups))}/{len(texts)}")
    if any(x.get("split") != "train" for x in train):
        raise ValueError("split filter failure")

    models = {
        "word_tfidf_unigram": TfidfVectorizer(ngram_range=(1, 1), lowercase=True),
        "char_tfidf_3_5": TfidfVectorizer(analyzer="char", ngram_range=(3, 5), lowercase=True),
    }
    splitter = GroupKFold(n_splits=5)
    results = {}
    for name, vectorizer in models.items():
        folds = []
        all_gold, all_pred = [], []
        for fold_id, (train_idx, test_idx) in enumerate(splitter.split(texts, labels, groups), start=1):
            model = make_pipeline(
                vectorizer,
                LogisticRegression(C=1.0, max_iter=2000, random_state=0),
            )
            x_train = [texts[i] for i in train_idx]
            y_train = [labels[i] for i in train_idx]
            x_test = [texts[i] for i in test_idx]
            y_test = [labels[i] for i in test_idx]
            model.fit(x_train, y_train)
            pred = model.predict(x_test)
            folds.append({
                "fold": fold_id,
                "heldout_lineages": sorted({groups[i] for i in test_idx}),
                "n": len(test_idx),
                "accuracy": accuracy_score(y_test, pred),
                "macro_f1": f1_score(y_test, pred, labels=["I", "D", "S", "C", "F"], average="macro", zero_division=0),
            })
            all_gold.extend(y_test)
            all_pred.extend(pred)
        results[name] = {
            "folds": folds,
            "pooled_accuracy": accuracy_score(all_gold, all_pred),
            "pooled_macro_f1": f1_score(all_gold, all_pred, labels=["I", "D", "S", "C", "F"], average="macro", zero_division=0),
            "confusion_matrix_labels_gold_rows_predicted_columns": {
                "labels": ["I", "D", "S", "C", "F"],
                "counts": confusion_matrix(all_gold, all_pred, labels=["I", "D", "S", "C", "F"]).tolist(),
            },
        }

    report = {
        "status": "TRAIN_TEMPLATE_DIAGNOSTIC_ONLY",
        "scope": "60 train-split template strings only; no validation/confirmation templates loaded into features, fitting, or selection; no corpus examples generated",
        "registry_path": str(path),
        "registry_sha256": sha(path),
        "script_sha256": sha(Path(__file__)),
        "train_lineages": sorted(set(groups)),
        "templates_per_label": {label: labels.count(label) for label in ("I", "D", "S", "C", "F")},
        "splitter": "GroupKFold(n_splits=5), grouped by whole template lineage",
        "models": "fixed C=1 logistic regression over unigram word TF-IDF or character 3-5gram TF-IDF; no tuning",
        "software": {"python": platform.python_version(), "scikit_learn": sklearn.__version__},
        "results": results,
        "interpretation_limit": "This small train-template diagnostic measures label information in authored template wording. It is not H1, not a MiniLM result, not validation evidence, and not a test of general language understanding.",
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
