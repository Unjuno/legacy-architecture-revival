#!/usr/bin/env python3
"""Train-lineage-only feasibility audit for a frozen, source-informed Parser A.

This is a descriptive parser-development diagnostic. It reads only the 12 R75
training lineages in a candidate registry, never loads validation/confirmation
surface forms into parser features or scores, and creates no corpus examples.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
from collections import Counter
from pathlib import Path
from typing import Any

from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import GroupKFold

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("I", "D", "S", "C", "F")
ID_RE = re.compile(r"(?<![A-Z0-9])[A-Z0-9]{10}(?![A-Z0-9])")

# Frozen before scoring: source/target-role cue vocabularies are derived from
# Table 1 definitions and are intentionally broad. C/F cues overlap by design;
# ambiguity abstains instead of silently assigning a primitive.
LABEL_CUES = {
    "I": (r"\bindividual\b", r"\bmember\w*\b", r"\binstance\w*\b", r"\binstantiat\w*\b", r"\bextension\b", r"\bexemplar\b"),
    "D": (r"\bsubclass\b", r"\bsuperclass\b", r"\bnarrower\b", r"\bbroader\b", r"\bhierarch\w*\b", r"\btaxonom\w*\b", r"\bspeciali[sz]\w*\b", r"\bparent\b", r"\bchild\b", r"\bdescendant\b", r"\bsubtype\b", r"\bgeneraliz\w*\b", r"\brefin\w*\b"),
    "S": (r"\bframe\b", r"\bschema\b", r"\bstructure\b", r"\bslot\b", r"\bfield\b", r"\brelation\s+inventory\b", r"\bframe\s+specification\b", r"\bclass\s+description\b"),
    "C": (r"\badmissible\b", r"\bpermitted\b", r"\ballow(?:ed|able)?\b", r"\bpossible\s+(?:filler|value)\w*\b", r"\brange\s+(?:type|restriction|condition)\b", r"\bconstraint\b", r"\brestrict\w*\b", r"\brequire\w*\b", r"\bevery\b", r"\ball\s+(?:possible|admissible|allowable)\b"),
    "F": (r"\bactual\b", r"\brecorded\b", r"\bspecific\b", r"\bparticular\b", r"\bconcrete\b", r"\bfiller\b", r"\boccup\w*\b", r"\bvalue\b", r"\bcontent\b"),
}

ROLE_CUES = {
    "I": {
        "source": (r"\bindividual\b", r"\bobject\b", r"\binstance\b", r"\bmember\b", r"\bexemplar\b"),
        "target": (r"\bclass\b", r"\btype\b", r"\bcategory\b", r"\bconcept\b"),
    },
    "D": {
        "source": (r"\bsubclass\b", r"\bnarrower\b", r"\bchild\b", r"\bspecific\b", r"\bspeciali[sz]ed?\b", r"\brefine\w*\b"),
        "target": (r"\bsuperclass\b", r"\bbroader\b", r"\bparent\b", r"\bgeneral\b", r"\bmore\s+inclusive\b"),
    },
    "S": {
        "source": (r"\bframe\b", r"\bclass\b", r"\bschema\b", r"\brecord\s+type\b", r"\bstructure\b"),
        "target": (r"\bslot\b", r"\brelation\b", r"\bfield\b", r"\bposition\b"),
    },
    "C": {
        "source": (r"\bslot\b", r"\brelation\b", r"\bfield\b"),
        "target": (r"\btype\b", r"\bclass\b", r"\bcategory\b"),
    },
    "F": {
        "source": (r"\bslot\b", r"\brelation\b", r"\bfield\b"),
        "target": (r"\bobject\b", r"\bfiller\b", r"\bvalue\b", r"\bcontent\b", r"\bitem\b"),
    },
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_arguments(text: str) -> str:
    return text.replace("{a}", "AAAAAAAAAA").replace("{b}", "BBBBBBBBBB")


def role_score(text: str, entity: str, patterns: tuple[str, ...], radius: int = 30) -> float:
    """Score role cues by proximity to an entity; distant cues count less."""
    match = re.search(re.escape(entity), text)
    if match is None:
        return 0.0
    start, end = match.span()
    left, right = max(0, start - radius), min(len(text), end + radius)
    window = text[left:right].lower()
    score = 0.0
    for pattern in patterns:
        for cue in re.finditer(pattern, window, flags=re.I):
            absolute_mid = left + (cue.start() + cue.end()) / 2
            entity_mid = (start + end) / 2
            distance = abs(absolute_mid - entity_mid)
            score += 1.0 / (1.0 + distance)
    return score


def predict(text: str) -> dict[str, Any]:
    entities = ID_RE.findall(text)
    if len(entities) != 2 or entities[0] == entities[1]:
        return {"label": None, "source": None, "target": None, "reason": "entity_parse"}
    lowered = text.lower()
    # Broad classes share generic words like "slot", "value", and "class".
    # Prefer class-specific semantic triggers over these low-information terms.
    hit_counts = {label: 0.0 for label in LABELS}
    for label, patterns in LABEL_CUES.items():
        for pattern in patterns:
            if re.search(pattern, lowered, flags=re.I):
                weight = 0.25 if pattern in (r"\bslot\b", r"\bfield\b", r"\bvalue\b", r"\bclass\b") else 1.0
                hit_counts[label] += weight
    # Positive universal/range semantics distinguish C from an actual F value.
    if re.search(r"\b(?:every|all|any|each|only|permitted|admissible|allowable|range)\b", lowered):
        hit_counts["C"] += 1.5
    # Specific stored-value semantics distinguish F from a universal constraint.
    if re.search(r"\b(?:actual|recorded|particular|concrete|specific)\b", lowered):
        hit_counts["F"] += 1.5
    best = max(hit_counts.values(), default=0)
    winners = [label for label, score in hit_counts.items() if score == best and score > 0]
    if len(winners) != 1:
        return {"label": None, "source": None, "target": None, "reason": "label_ambiguous_or_unmatched", "label_scores": hit_counts}
    label = winners[0]
    first, second = entities
    src_patterns = ROLE_CUES[label]["source"]
    tgt_patterns = ROLE_CUES[label]["target"]
    scores = {
        first: (role_score(text, first, src_patterns), role_score(text, first, tgt_patterns)),
        second: (role_score(text, second, src_patterns), role_score(text, second, tgt_patterns)),
    }
    assignments = []
    for source, target in ((first, second), (second, first)):
        assignments.append((scores[source][0] + scores[target][1], source, target))
    assignments.sort(reverse=True)
    if assignments[0][0] == 0 or assignments[0][0] == assignments[1][0]:
        return {"label": label, "source": None, "target": None, "reason": "role_ambiguous", "role_scores": scores}
    return {"label": label, "source": assignments[0][1], "target": assignments[0][2], "reason": "parsed", "role_scores": scores}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("registry", type=Path)
    args = parser.parse_args()
    registry_path = args.registry if args.registry.is_absolute() else ROOT / args.registry
    registry = json.loads(registry_path.read_text())
    train = [lineage for lineage in registry["lineages"] if lineage.get("split") == "train"]
    rows = []
    for lineage in train:
        for label in LABELS:
            item = lineage["templates"][label]
            text = replace_arguments(item["text"])
            result = predict(text)
            expected_source = "AAAAAAAAAA"
            expected_target = "BBBBBBBBBB"
            rows.append({
                "lineage": lineage["lineage_id"],
                "text": text,
                "gold_label": label,
                "gold_source": expected_source,
                "gold_target": expected_target,
                "predicted": result,
            })
    if len(train) != 12 or len(rows) != 60:
        raise ValueError(f"expected 12 train lineages and 60 forms, got {len(train)} and {len(rows)}")

    # Frozen parser rules are fixed; GroupKFold is used only to report stability
    # across held-out train lineages. No rule is tuned to these folds.
    folds = []
    y_gold, y_pred = [], []
    exact_gold, exact_pred = [], []
    covered = []
    groups = [row["lineage"] for row in rows]
    for fold_idx, (_, test_idx) in enumerate(GroupKFold(n_splits=5).split(rows, [r["gold_label"] for r in rows], groups), 1):
        subset = [rows[i] for i in test_idx]
        fold_labels_gold = [r["gold_label"] for r in subset]
        fold_labels_pred = [r["predicted"]["label"] for r in subset]
        fold_covered = [p is not None for p in fold_labels_pred]
        fold_exact = [
            r["predicted"]["label"] == r["gold_label"]
            and r["predicted"]["source"] == r["gold_source"]
            and r["predicted"]["target"] == r["gold_target"]
            for r in subset
        ]
        fold_direction = [
            r["predicted"]["source"] == r["gold_source"]
            and r["predicted"]["target"] == r["gold_target"]
            for r in subset
        ]
        folds.append({
            "fold": fold_idx,
            "heldout_lineages": sorted({r["lineage"] for r in subset}),
            "n": len(subset),
            "label_coverage": sum(fold_covered) / len(subset),
            "label_accuracy_covered": accuracy_score([g for g, c in zip(fold_labels_gold, fold_covered) if c], [p for p, c in zip(fold_labels_pred, fold_covered) if c]) if any(fold_covered) else None,
            "exact_edge_accuracy_all_rows": sum(fold_exact) / len(subset),
            "direction_accuracy_all_rows": sum(fold_direction) / len(subset),
            "abstentions": sum(not x for x in fold_covered),
        })
        y_gold.extend(fold_labels_gold)
        y_pred.extend(fold_labels_pred)
        exact_gold.extend(fold_exact)
        covered.extend(fold_covered)

    covered_gold = [g for g, c in zip(y_gold, covered) if c]
    covered_pred = [p for p, c in zip(y_pred, covered) if c]
    direction_correct = [
        row["predicted"]["source"] == row["gold_source"]
        and row["predicted"]["target"] == row["gold_target"]
        for row in rows
    ]
    report = {
        "status": "TRAIN_TEMPLATE_PARSER_DIAGNOSTIC_ONLY",
        "scope": "60 authored training templates only; candidate validation/confirmation surfaces are not accessed; no corpus rows or labels generated",
        "registry_path": str(registry_path),
        "registry_sha256": sha(registry_path),
        "script_sha256": sha(Path(__file__)),
        "train_lineages": sorted({r["lineage"] for r in rows}),
        "fold_protocol": "fixed parser rules; GroupKFold(n_splits=5) by whole training lineage; v2 is a separately versioned train-only revision after v1 found role-context contamination and C/F cue ties",
        "label_cues": LABEL_CUES,
        "argument_role_cues": ROLE_CUES,
        "aggregate": {
            "rows": len(rows),
            "label_coverage": sum(covered) / len(covered),
            "label_accuracy_covered": accuracy_score(covered_gold, covered_pred) if covered_gold else None,
            "label_confusion_matrix_labels_gold_rows_predicted_columns": {"labels": list(LABELS), "counts": confusion_matrix(covered_gold, covered_pred, labels=LABELS).tolist() if covered_gold else []},
            "exact_edge_accuracy_all_rows": sum(exact_gold) / len(exact_gold),
            "direction_accuracy_all_rows": sum(direction_correct) / len(direction_correct),
            "abstentions": sum(not x for x in covered),
        },
        "folds": folds,
        "software": {"python": platform.python_version()},
        "interpretation_limit": "The rule set is a pre-evaluation prototype, not a validated competent parser or an H1 result. Training-template cross-validation does not estimate held-out validation performance, and no rule may be adjusted using confirmation data.",
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
