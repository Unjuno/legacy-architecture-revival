#!/usr/bin/env python3
"""Posthoc descriptive lexical-vocabulary audit for saved R80 dev predictions.

This diagnostic compares ProbLog predicate symbols in fit targets, development
reference targets, and generated development programs. It is not a semantic
metric, model-selection criterion, or gate. Use only the frozen fit and dev
files; do not pass confirmation/test data.
"""
from __future__ import annotations
import argparse
import collections
import json
import re
from pathlib import Path

PREDICATE = re.compile(r"(?<![A-Za-z0-9_])([a-z][A-Za-z0-9_]*)\s*\(")


def load_rows(path: Path):
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def pred_symbols(program: str) -> list[str]:
    return PREDICATE.findall(program)


def summarize_rows(rows, fit_vocab):
    gold_occurrences = []
    predicted_occurrences = []
    exact = 0
    row_precision = []
    row_recall = []
    any_gold_symbol = 0
    predicted_top = collections.Counter()
    for row in rows:
        gold = pred_symbols(row["gold_target"])
        predicted = pred_symbols(row["predicted_target"])
        gold_set, predicted_set = set(gold), set(predicted)
        overlap = gold_set & predicted_set
        gold_occurrences.extend(gold)
        predicted_occurrences.extend(predicted)
        predicted_top.update(predicted)
        exact += bool(row.get("program_exact_match", row["gold_target"] == row["predicted_target"]))
        row_precision.append(len(overlap) / len(predicted_set) if predicted_set else 0.0)
        row_recall.append(len(overlap) / len(gold_set) if gold_set else 0.0)
        any_gold_symbol += bool(overlap)
    n = len(rows)
    unseen_predicted = [x for x in predicted_occurrences if x not in fit_vocab]
    unseen_gold = [x for x in gold_occurrences if x not in fit_vocab]
    return {
        "rows": n,
        "exact_program_matches": exact,
        "exact_program_match_rate": exact / n if n else None,
        "gold_predicate_occurrences": len(gold_occurrences),
        "gold_unique_predicate_symbols": len(set(gold_occurrences)),
        "gold_occurrences_unseen_in_fit": len(unseen_gold),
        "gold_occurrence_rate_unseen_in_fit": len(unseen_gold) / len(gold_occurrences) if gold_occurrences else None,
        "predicted_predicate_occurrences": len(predicted_occurrences),
        "predicted_unique_predicate_symbols": len(set(predicted_occurrences)),
        "predicted_occurrences_unseen_in_fit": len(unseen_predicted),
        "predicted_occurrence_rate_unseen_in_fit": len(unseen_predicted) / len(predicted_occurrences) if predicted_occurrences else None,
        "macro_row_predicate_symbol_precision_vs_gold": sum(row_precision) / n if n else None,
        "macro_row_predicate_symbol_recall_vs_gold": sum(row_recall) / n if n else None,
        "rows_with_any_gold_predicate_symbol": any_gold_symbol,
        "top_predicted_predicate_symbols": predicted_top.most_common(12),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-jsonl", type=Path, required=True)
    ap.add_argument("--development-jsonl", type=Path, required=True)
    ap.add_argument("--predictions-jsonl", type=Path, nargs="+", required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    train = load_rows(args.train_jsonl)
    dev = load_rows(args.development_jsonl)
    assert {r["split"] for r in train} == {"train"}
    assert {r["split"] for r in dev} == {"development"}
    fit_vocab = {x for row in train for x in pred_symbols(row["target"])}
    by_kind = {k: [r for r in dev if r["kind"] == k] for k in ("premise", "qe")}
    gold_profiles = {}
    for kind, rows in by_kind.items():
        occurrences = [x for row in rows for x in pred_symbols(row["target"])]
        unseen = [x for x in occurrences if x not in fit_vocab]
        gold_profiles[kind] = {
            "rows": len(rows),
            "gold_predicate_occurrences": len(occurrences),
            "gold_unique_predicate_symbols": len(set(occurrences)),
            "gold_occurrences_unseen_in_fit": len(unseen),
            "gold_occurrence_rate_unseen_in_fit": len(unseen) / len(occurrences) if occurrences else None,
        }
    runs = []
    for path in args.predictions_jsonl:
        pred = load_rows(path)
        keys = sorted({(r["method"], r["seed"]) for r in pred})
        assert len(keys) == 1, f"expected one model-seed in {path}"
        method, seed = keys[0]
        run = {"method": method, "seed": seed, "prediction_sha256": __import__("hashlib").sha256(path.read_bytes()).hexdigest(), "prediction_file": str(path)}
        for kind in ("premise", "qe"):
            selected = [r for r in pred if r["kind"] == kind]
            assert len(selected) == len(by_kind[kind]), (path, kind, len(selected), len(by_kind[kind]))
            run[kind] = summarize_rows(selected, fit_vocab)
        runs.append(run)
    sha = lambda path: __import__("hashlib").sha256(path.read_bytes()).hexdigest()
    report = {
        "status": "POSTHOC_DESCRIPTIVE_ONLY_NO_TUNING",
        "python": __import__("sys").version.split()[0],
        "train_sha256": sha(args.train_jsonl),
        "development_sha256": sha(args.development_jsonl),
        "analyzer_sha256": sha(Path(__file__).resolve()),
        "scope": "fit and HAILFINDER development predicate-symbol vocabulary only; no confirmation/test data",
        "train_rows": len(train),
        "development_rows": len(dev),
        "fit_predicate_symbol_types": len(fit_vocab),
        "gold_development": gold_profiles,
        "per_model_seed": runs,
        "interpretation_limit": "Predicate-symbol overlap does not measure semantic equivalence or parse validity. The source-network split intentionally holds out network vocabularies. This posthoc profile is descriptive and was not part of the R80 gate.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "per_model_seed"} | {"runs": len(runs)}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
