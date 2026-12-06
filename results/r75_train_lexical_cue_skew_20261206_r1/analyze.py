#!/usr/bin/env python3
"""Describe lexical cue concentration in R75 training templates only.

No validation/confirmation text is used, and this script does not modify the
candidate, train a benchmark model, or create corpus examples.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("I", "D", "S", "C", "F")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tokens(text: str) -> list[str]:
    text = text.replace("{a}", "sourceentity").replace("{b}", "targetentity").lower()
    return re.findall(r"[a-z]+", text)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("registry", type=Path)
    args = ap.parse_args()
    registry_path = args.registry if args.registry.is_absolute() else ROOT / args.registry
    registry = json.loads(registry_path.read_text())
    train = [row for row in registry["lineages"] if row.get("split") == "train"]
    if len(train) != 12:
        raise ValueError(f"expected 12 training lineages, got {len(train)}")

    docs_by_label: dict[str, list[set[str]]] = {label: [] for label in LABELS}
    counts_by_label: dict[str, Counter] = {label: Counter() for label in LABELS}
    label_presence: dict[str, set[str]] = defaultdict(set)
    examples: dict[str, dict[str, list[str]]] = {label: defaultdict(list) for label in LABELS}
    for lineage in train:
        for label in LABELS:
            words = tokens(lineage["templates"][label]["text"])
            unique = set(words)
            docs_by_label[label].append(unique)
            counts_by_label[label].update(words)
            for word in unique:
                label_presence[word].add(label)
                examples[label][word].append(lineage["lineage_id"])

    exclusive = {label: [] for label in LABELS}
    shared_top = {label: [] for label in LABELS}
    for label in LABELS:
        for word, lineages in examples[label].items():
            item = {"word": word, "template_count": len(lineages), "lineages": sorted(lineages),
                    "token_count": counts_by_label[label][word],
                    "labels_present": sorted(label_presence[word])}
            if len(label_presence[word]) == 1:
                exclusive[label].append(item)
            else:
                shared_top[label].append(item)
        exclusive[label].sort(key=lambda x: (-x["template_count"], -x["token_count"], x["word"]))
        shared_top[label].sort(key=lambda x: (-x["template_count"], -x["token_count"], x["word"]))

    c_presence = {word: len(examples["C"].get(word, [])) for word in examples["C"]}
    f_presence = {word: len(examples["F"].get(word, [])) for word in examples["F"]}
    union_cf = sorted(set(c_presence) | set(f_presence))
    c_f_diagnostic = []
    for word in union_cf:
        c_n, f_n = c_presence.get(word, 0), f_presence.get(word, 0)
        if c_n >= 3 or f_n >= 3:
            c_f_diagnostic.append({"word": word, "C_templates": c_n, "F_templates": f_n,
                                   "C_only": c_n > 0 and f_n == 0, "F_only": f_n > 0 and c_n == 0})
    c_f_diagnostic.sort(key=lambda x: (-(x["C_templates"] + x["F_templates"]), x["word"]))

    report: dict[str, Any] = {
        "status": "TRAIN_ONLY_LEXICAL_DESCRIPTION",
        "scope": "60 template forms from the 12 registered train lineages only; no validation/confirmation text or corpus rows",
        "registry_path": str(registry_path),
        "registry_sha256": sha(registry_path),
        "script_sha256": sha(Path(__file__)),
        "counts": {"lineages": len(train), "templates": sum(len(x) for x in docs_by_label.values()),
                   "templates_per_label": {label: len(docs_by_label[label]) for label in LABELS},
                   "unique_unigrams": len(label_presence),
                   "label_exclusive_unigrams": sum(1 for labels in label_presence.values() if len(labels) == 1),
                   "exclusive_unigrams_by_label": {label: len(exclusive[label]) for label in LABELS}},
        "top_exclusive_words_by_template_frequency": {label: exclusive[label][:20] for label in LABELS},
        "top_shared_words_by_template_frequency": {label: shared_top[label][:15] for label in LABELS},
        "C_vs_F_word_presence_descriptive": c_f_diagnostic,
        "interpretation_limit": "Token presence is a small-corpus description, not evidence of entailment, naturalness, reviewer acceptance, held-out performance, or H1. The data are authored templates, not independent language samples.",
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
