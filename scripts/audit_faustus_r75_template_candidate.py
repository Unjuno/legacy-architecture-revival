#!/usr/bin/env python3
"""Data-free mechanical audit of the draft R75 template registry."""
from __future__ import annotations

import ast
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "experiments/faustus_r75/template_manifest_candidate_v1.json"
LABELS = ("I", "D", "S", "C", "F")
PRIOR = (
    ROOT / "experiments/r18_minilm_h1/template_manifest_v1.json",
    ROOT / "experiments/faustus_r19/template_manifest_v1.json",
    ROOT / "experiments/r61_faustus_transfer/template_manifest_v1.json",
    ROOT / "experiments/r63_text_to_graph/template_manifest_v1.json",
    ROOT / "experiments/r63_text_to_graph/template_manifest_r64_v1.json",
)
R1_CUES = ROOT / "experiments/faustus_minimal/surface_extraction_h1.py"


def norm(text: str) -> str:
    text = text.lower().replace("’", "'")
    text = re.sub(r"\{[ab]\}", "entityplaceholder", text)
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def r1_cues() -> list[str]:
    tree = ast.parse(R1_CUES.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "CUES" for target in node.targets
        ):
            return [cue for cues in ast.literal_eval(node.value).values() for cue in cues]
    raise RuntimeError("R1 cue table not found")


def prior_templates(path: Path) -> list[str]:
    doc = json.loads(path.read_text())
    out: list[str] = []
    for value in doc.values():
        if isinstance(value, dict):
            for nested in value.values():
                if isinstance(nested, list):
                    out.extend(x for x in nested if isinstance(x, str))
                elif isinstance(nested, dict):
                    out.extend(x for x in nested.values() if isinstance(x, str))
                elif isinstance(nested, str) and "{" in nested and "}" in nested:
                    out.append(nested)
    # Known schema keys, including nested fact and query template maps.
    for key in ("templates", "fact_templates", "rule_templates", "query_templates"):
        value = doc.get(key, {})
        if isinstance(value, dict):
            for vals in value.values():
                if isinstance(vals, list):
                    out.extend(x for x in vals if isinstance(x, str))
                elif isinstance(vals, str):
                    out.append(vals)
    return out


def main() -> None:
    doc = json.loads(MANIFEST.read_text())
    errors: list[str] = []
    flattened: list[tuple[str, int, str]] = []
    for label in LABELS:
        templates = doc["templates"].get(label, [])
        if len(templates) != 28:
            errors.append(f"{label}: expected 28 templates, got {len(templates)}")
        for i, text in enumerate(templates):
            if text.count("{a}") != 1 or text.count("{b}") != 1:
                errors.append(f"{label}[{i}]: each argument placeholder must occur once")
            if norm(text).count("entityplaceholder") != 2:
                errors.append(f"{label}[{i}]: placeholder normalization mismatch")
            flattened.append((label, i, norm(text)))
    normed = [row[2] for row in flattened]
    if len(set(normed)) != len(normed):
        errors.append("duplicate normalized candidate sentences")

    prior = [("R1_cues", s) for s in r1_cues()]
    for path in PRIOR:
        prior.extend((path.name, s) for s in prior_templates(path))
    prior_norm = [(name, norm(text)) for name, text in prior if norm(text)]
    exact = []
    substring = []
    for label, i, text in flattened:
        for source, old in prior_norm:
            if text == old:
                exact.append({"label": label, "template_index": i, "source": source})
            elif len(old.split()) >= 4 and old in text:
                substring.append({"label": label, "template_index": i, "source": source, "prior_phrase": old})

    # Report words whose presence uniquely identifies a label in this draft.
    word_labels: dict[str, set[str]] = defaultdict(set)
    word_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for label, _, text in flattened:
        for word in set(text.split()) - {"entityplaceholder"}:
            word_labels[word].add(label)
    unique_cues = sorted(word for word, labels in word_labels.items() if len(labels) == 1)
    for label, _, text in flattened:
        for word in set(text.split()) - {"entityplaceholder"}:
            word_counts[label][word] += 1
    recurrent_exclusive = {
        label: sorted(
            word for word, count in word_counts[label].items()
            if count >= 2 and all(word not in word_counts[other] for other in LABELS if other != label)
        )
        for label in LABELS
    }

    report = {
        "status": "MECHANICAL_AUDIT_PASS" if not errors and not exact else "MECHANICAL_AUDIT_FAIL",
        "scope": "draft-template form and repository template-overlap audit only; no corpus rows or model outputs generated",
        "candidate_sha256": sha(MANIFEST),
        "templates_by_label": {label: len(doc["templates"].get(label, [])) for label in LABELS},
        "total_templates": len(flattened),
        "unique_normalized_templates": len(set(normed)),
        "placeholder_errors": [e for e in errors if "placeholder" in e],
        "all_errors": errors,
        "prior_source_counts": {"R1_cues": len(r1_cues()), **{path.name: len(prior_templates(path)) for path in PRIOR}},
        "exact_prior_overlap_count": len(exact),
        "exact_prior_overlaps": exact,
        "substring_overlap_count": len(substring),
        "substring_overlap_examples": substring[:25],
        "single_label_words": unique_cues,
        "single_label_word_count": len(unique_cues),
        "recurrent_label_exclusive_words": recurrent_exclusive,
        "recurrent_label_exclusive_word_count": sum(map(len, recurrent_exclusive.values())),
        "candidate_disposition": "REJECTED_BEFORE_DATA_GENERATION" if substring or any(recurrent_exclusive.values()) else "REQUIRES_SEMANTIC_REVIEW",
        "script_sha256": sha(Path(__file__)),
        "semantic_review": "NOT_PERFORMED_BY_THIS_SCRIPT",
        "errors": errors + (["exact prior template overlap"] if exact else []),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True))
    if errors or exact:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
