#!/usr/bin/env python3
"""Fail-closed, data-free validator for a frozen R75 template registry.

This validates registry metadata and review records. It does not generate data,
prove natural-language entailment, or certify model/benchmark validity.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
from datetime import date
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("I", "D", "S", "C", "F")
ROLE_CONTRACT = {
    "I": ("individual", "class"),
    "D": ("subclass", "superclass"),
    "S": ("frame_or_class", "relation_slot"),
    "C": ("relation_slot", "filler_type"),
    "F": ("relation_slot", "actual_filler"),
}
BOUND_DOCS = {
    "r75_plan": ROOT / "research/R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md",
    "amendment_001": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_001.md",
    "amendment_002": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_002.md",
    "amendment_003": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_003.md",
    "amendment_004": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_004.md",
    "amendment_005": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_005.md",
    "amendment_007": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_007.md",
    "amendment_008": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_008.md",
    "source_crosswalk": ROOT / "research/R75_SOURCE_IMPLEMENTATION_CROSSWALK.md",
    "audit_spec": ROOT / "research/R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md",
}
SPLIT_COUNTS = {"train": 12, "validation": 8, "confirmation": 8}
ROW_TOTALS = {"train": 2000, "validation": 500, "confirmation": 1000}
EXPECTED = {
    "train": {167: 8, 166: 4},
    "validation": {63: 4, 62: 4},
    "confirmation": {125: 8},
}
PRIOR_MANIFESTS = (
    ROOT / "experiments/r18_minilm_h1/template_manifest_v1.json",
    ROOT / "experiments/faustus_r19/template_manifest_v1.json",
    ROOT / "experiments/r61_faustus_transfer/template_manifest_v1.json",
    ROOT / "experiments/r63_text_to_graph/template_manifest_v1.json",
    ROOT / "experiments/r63_text_to_graph/template_manifest_r64_v1.json",
)
R1_CUES_PATH = ROOT / "experiments/faustus_minimal/surface_extraction_h1.py"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def norm(text: str) -> str:
    text = text.lower().replace("’", "'")
    text = re.sub(r"\{[a-z][a-z0-9_]*\}", "argplaceholder", text)
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def norm_trigger(text: str) -> str:
    """Canonicalize exact trigger phrases for cross-split linkage checks."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def valid_review_date(value) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def extract_strings(value) -> list[str]:
    if isinstance(value, str):
        return [value] if "{" in value and "}" in value else []
    if isinstance(value, list):
        return [s for item in value for s in extract_strings(item)]
    if isinstance(value, dict):
        return [s for item in value.values() for s in extract_strings(item)]
    return []


def load_r1_cues() -> list[str]:
    tree = ast.parse(R1_CUES_PATH.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "CUES" for t in node.targets
        ):
            mapping = ast.literal_eval(node.value)
            return [cue for group in mapping.values() for cue in group]
    raise ValueError("R1 CUES assignment not found")


def prior_strings() -> list[tuple[str, str]]:
    rows = [("R1_cues", cue) for cue in load_r1_cues()]
    for path in PRIOR_MANIFESTS:
        rows.extend((path.name, text) for text in extract_strings(json.loads(path.read_text())))
    return [(source, norm(text)) for source, text in rows if norm(text)]


def validate(path: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    if not path.exists():
        return {"status": "FAIL", "errors": [f"registry does not exist: {path}"]}
    try:
        doc = json.loads(path.read_text())
    except Exception as exc:
        return {"status": "FAIL", "errors": [f"invalid JSON: {exc}"]}

    if doc.get("schema") != "lar-r75-template-registry-v1":
        errors.append("schema must be lar-r75-template-registry-v1")
    if doc.get("status") != "FROZEN_BEFORE_DATA_GENERATION":
        errors.append("registry status is not FROZEN_BEFORE_DATA_GENERATION")
    if doc.get("license") != "CC0-1.0":
        errors.append("license must be CC0-1.0")
    bindings = doc.get("source_hashes")
    if not isinstance(bindings, dict):
        errors.append("source_hashes must bind plan, amendments, source crosswalk, and audit spec")
    else:
        for name, bound_path in BOUND_DOCS.items():
            if bindings.get(name) != sha(bound_path):
                errors.append(f"source_hashes.{name} does not match current registered document")
    lineages = doc.get("lineages")
    if not isinstance(lineages, list):
        errors.append("lineages must be a list")
        lineages = []

    lineage_ids: set[str] = set()
    template_ids: set[str] = set()
    normalized_templates: dict[str, tuple[str, str]] = {}
    forms_by_split: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    counts_by_split: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    counts_by_lineage: dict[str, dict[str, int]] = defaultdict(dict)
    labels_per_split: Counter = Counter()
    lineages_per_split: Counter = Counter()
    pair_members: dict[tuple[str, str], list[str]] = defaultdict(list)
    trigger_inventories: dict[str, dict[str, set[str]]] = {
        split: {label: set() for label in LABELS} for split in SPLIT_COUNTS
    }
    bad_review: list[str] = []
    split_by_lineage: dict[str, str] = {}

    for lineage in lineages:
        if not isinstance(lineage, dict):
            errors.append("lineage entries must be objects")
            continue
        lid = lineage.get("lineage_id")
        split = lineage.get("split")
        if not isinstance(lid, str) or not lid:
            errors.append("lineage missing nonempty lineage_id")
            continue
        if lid in lineage_ids:
            errors.append(f"duplicate lineage_id {lid}")
        lineage_ids.add(lid)
        if split not in SPLIT_COUNTS:
            errors.append(f"{lid}: invalid split {split!r}")
            continue
        lineages_per_split[split] += 1
        split_by_lineage[lid] = split
        forms = lineage.get("templates")
        if not isinstance(forms, dict) or set(forms) != set(LABELS):
            errors.append(f"{lid}: templates must have exactly labels {LABELS}")
            continue
        row_counts = lineage.get("statement_counts")
        if not isinstance(row_counts, dict) or set(row_counts) != set(LABELS):
            errors.append(f"{lid}: statement_counts must contain exactly {LABELS}")
            row_counts = {}

        for label in LABELS:
            count = row_counts.get(label)
            if not isinstance(count, int) or count < 0:
                errors.append(f"{lid}/{label}: invalid statement count")
            else:
                counts_by_split[split][label].append(count)
                counts_by_lineage[lid][label] = count
            item = forms[label]
            if not isinstance(item, dict):
                errors.append(f"{lid}/{label}: template entry must be an object")
                continue
            tid = item.get("template_id")
            if not isinstance(tid, str) or not tid:
                errors.append(f"{lid}/{label}: missing template_id")
            elif tid in template_ids:
                errors.append(f"duplicate template_id {tid}")
            else:
                template_ids.add(tid)
            text = item.get("text")
            if not isinstance(text, str) or not text.strip():
                errors.append(f"{lid}/{label}: missing template text")
                continue
            if text.count("{a}") != 1 or text.count("{b}") != 1:
                errors.append(f"{lid}/{label}: text must contain {{a}} and {{b}} exactly once")
            other_slots = re.findall(r"\{([^{}]+)\}", text)
            if sorted(other_slots) != ["a", "b"]:
                errors.append(f"{lid}/{label}: only placeholders {{a}} and {{b}} are allowed")
            source_role, target_role = ROLE_CONTRACT[label]
            if item.get("source_role") != source_role or item.get("target_role") != target_role:
                errors.append(f"{lid}/{label}: source/target role mismatch; expected {(source_role, target_role)}")
            surface_order = item.get("surface_argument_order")
            if surface_order not in (["a", "b"], ["b", "a"]):
                errors.append(f"{lid}/{label}: surface_argument_order must be ['a','b'] or ['b','a']")
            elif sorted(re.findall(r"\{([ab])\}", text)) != ["a", "b"]:
                errors.append(f"{lid}/{label}: cannot verify surface argument order")
            else:
                actual_order = [x[1] for x in sorted(re.finditer(r"\{([ab])\}", text), key=lambda m:m.start())]
                if actual_order != surface_order:
                    errors.append(f"{lid}/{label}: declared surface order {surface_order} != rendered {actual_order}")
            if item.get("source_label") != "Table 1" or "10.1016/0364-0213(89)90024-4" not in str(item.get("source_doi", "")):
                errors.append(f"{lid}/{label}: missing Norvig Table 1 source citation")
            primary_triggers = item.get("primary_triggers")
            if not isinstance(primary_triggers, list) or not primary_triggers:
                errors.append(f"{lid}/{label}: primary_triggers must be a nonempty list")
                primary_triggers = []
            normalized_triggers = []
            for phrase in primary_triggers:
                if not isinstance(phrase, str) or not phrase.strip():
                    errors.append(f"{lid}/{label}: primary_triggers entries must be nonempty strings")
                    continue
                normalized = norm_trigger(phrase)
                if not normalized:
                    errors.append(f"{lid}/{label}: primary trigger normalizes to empty")
                    continue
                normalized_triggers.append(normalized)
                trigger_inventories[split][label].add(normalized)
            if len(set(normalized_triggers)) != len(normalized_triggers):
                errors.append(f"{lid}/{label}: duplicate normalized primary trigger")
            trigger_review = item.get("trigger_review")
            if not isinstance(trigger_review, dict):
                errors.append(f"{lid}/{label}: missing trigger_review object")
            else:
                reviewed_phrases = trigger_review.get("phrases")
                if not isinstance(reviewed_phrases, list) or not reviewed_phrases:
                    errors.append(f"{lid}/{label}: trigger_review.phrases must be a nonempty list")
                else:
                    reviewed_normalized = [
                        norm_trigger(value) for value in reviewed_phrases
                        if isinstance(value, str) and value.strip()
                    ]
                    if len(reviewed_normalized) != len(reviewed_phrases):
                        errors.append(f"{lid}/{label}: reviewed trigger phrases must be nonempty strings")
                    if sorted(reviewed_normalized) != sorted(normalized_triggers):
                        errors.append(f"{lid}/{label}: reviewed trigger phrases differ from primary_triggers")
                trigger_reviewer = str(trigger_review.get("reviewer_role", "")).lower()
                if "independent" not in trigger_reviewer or "human" not in trigger_reviewer:
                    errors.append(f"{lid}/{label}: trigger reviewer role must identify an independent human")
                if (not valid_review_date(trigger_review.get("review_date"))
                        or not isinstance(trigger_review.get("rationale"), str)
                        or not trigger_review["rationale"].strip()):
                    errors.append(f"{lid}/{label}: trigger review date and rationale are required")
            if not isinstance(item.get("truth_condition"), str) or not item["truth_condition"].strip():
                errors.append(f"{lid}/{label}: missing truth_condition")
            if not isinstance(item.get("non_entailments"), list) or not item["non_entailments"]:
                errors.append(f"{lid}/{label}: non_entailments must be a nonempty list")
            review = item.get("review")
            if not isinstance(review, dict) or review.get("decision") != "APPROVED":
                bad_review.append(f"{lid}/{label}: decision is not APPROVED")
            else:
                reviewer = str(review.get("reviewer_role", "")).lower()
                if "human" not in reviewer or "independent" not in reviewer:
                    bad_review.append(f"{lid}/{label}: reviewer_role must identify an independent human reviewer")
                if not review.get("review_date") or not review.get("rationale"):
                    bad_review.append(f"{lid}/{label}: review_date and rationale are required")
            contrast_id = item.get("contrast_group_id")
            if label in ("C", "F", "I", "D"):
                expected_pair = f"{lid}-{'CF' if label in ('C', 'F') else 'ID'}"
                if contrast_id != expected_pair:
                    errors.append(f"{lid}/{label}: expected contrast_group_id {expected_pair}")
                else:
                    pair_members[(lid, expected_pair)].append(label)
            normed = norm(text)
            if normed in normalized_templates:
                prior_lid, prior_label = normalized_templates[normed]
                errors.append(f"normalized duplicate: {prior_lid}/{prior_label} and {lid}/{label}")
            else:
                normalized_templates[normed] = (lid, label)
            forms_by_split[split].append((lid, label, normed))
            labels_per_split[(split, label)] += 1

    if len(lineage_ids) != 28:
        errors.append(f"expected 28 unique lineages, got {len(lineage_ids)}")
    for split, expected_n in SPLIT_COUNTS.items():
        if lineages_per_split[split] != expected_n:
            errors.append(f"{split}: expected {expected_n} lineages, got {lineages_per_split[split]}")
        for label in LABELS:
            got = labels_per_split[(split, label)]
            if got != expected_n:
                errors.append(f"{split}/{label}: expected {expected_n} forms, got {got}")
            counts = counts_by_split[split][label]
            if len(counts) == expected_n and sum(counts) != ROW_TOTALS[split]:
                errors.append(f"{split}/{label}: row count sum {sum(counts)} != {ROW_TOTALS[split]}")
            if len(counts) == expected_n and Counter(counts) != Counter(EXPECTED[split]):
                errors.append(f"{split}/{label}: per-lineage count distribution {Counter(counts)} != {EXPECTED[split]}")
        per_label_distributions = [Counter(counts_by_split[split][label]) for label in LABELS]
        if len(per_label_distributions) == len(LABELS) and len(set(map(tuple, [sorted(x.items()) for x in per_label_distributions]))) > 1:
            errors.append(f"{split}: high/low row allocation differs across labels")

    for (lid, pair_id), labels in pair_members.items():
        needed = ["C", "F"] if pair_id.endswith("CF") else ["I", "D"]
        if Counter(labels) != Counter(needed):
            errors.append(f"{lid}/{pair_id}: contrast must have exactly {needed}")

    for lid, label_counts in counts_by_lineage.items():
        if set(label_counts) == set(LABELS) and len(set(label_counts.values())) != 1:
            errors.append(f"{lid}: per-label statement counts differ within lineage")

    # Flag near-duplicates with a pre-data string-similarity heuristic; require
    # explicit human adjudication rather than silently accepting them.
    near_duplicates = []
    near_adjudications = {}
    for item in doc.get("near_duplicate_adjudications", []):
        if isinstance(item, dict):
            key = tuple(sorted((str(item.get("left", "")), str(item.get("right", "")))))
            near_adjudications[key] = item
    entries = [(lid, label, text) for split_rows in forms_by_split.values() for lid, label, text in split_rows]
    for i, (lid_a, label_a, text_a) in enumerate(entries):
        for lid_b, label_b, text_b in entries[i + 1:]:
            if lid_a == lid_b:
                continue
            ratio = SequenceMatcher(None, text_a, text_b).ratio()
            if ratio >= 0.90:
                left, right = f"{lid_a}/{label_a}", f"{lid_b}/{label_b}"
                key = tuple(sorted((left, right)))
                adjudication = near_adjudications.get(key)
                near_duplicates.append({"left": left, "right": right, "similarity": round(ratio, 4), "adjudication": adjudication})
                if (not adjudication or adjudication.get("decision") != "DISTINCT"
                        or not adjudication.get("rationale")
                        or "human" not in str(adjudication.get("reviewer_role", "")).lower()):
                    errors.append(f"potential near duplicate {left}/{right} requires human DISTINCT adjudication")

    old_strings = prior_strings()
    cue_hits = []
    single_label_words: dict[str, set[str]] = defaultdict(set)
    words_by_label: dict[str, Counter] = defaultdict(Counter)
    for split_rows in forms_by_split.values():
        for lid, label, text in split_rows:
            for word in set(text.split()):
                single_label_words[word].add(label)
                words_by_label[label][word] += 1
            for source, old in old_strings:
                if len(old.split()) >= 3 and old in text:
                    cue_hits.append({"template": f"{lid}/{label}", "prior_source": source, "phrase": old})

    expected_trigger_overlap: dict[tuple[str, str, tuple[str, str]], dict] = {}
    split_order = ("train", "validation", "confirmation")
    for label in LABELS:
        for left_index, left_split in enumerate(split_order):
            for right_split in split_order[left_index + 1:]:
                for phrase in trigger_inventories[left_split][label] & trigger_inventories[right_split][label]:
                    key = (label, phrase, (left_split, right_split))
                    expected_trigger_overlap[key] = {
                        "label": label,
                        "phrase": phrase,
                        "split_pair": [left_split, right_split],
                    }
    adjudications = doc.get("trigger_overlap_adjudications")
    if not isinstance(adjudications, list):
        errors.append("trigger_overlap_adjudications must be a list, including an empty list when no overlaps exist")
        adjudications = []
    found_trigger_overlap: dict[tuple[str, str, tuple[str, str]], dict] = {}
    for adjudication in adjudications:
        if not isinstance(adjudication, dict):
            errors.append("trigger overlap adjudication entries must be objects")
            continue
        label = adjudication.get("label")
        phrase = adjudication.get("phrase")
        split_pair = adjudication.get("split_pair")
        if (label not in LABELS or not isinstance(phrase, str) or not phrase.strip()
                or not isinstance(split_pair, list) or len(split_pair) != 2
                or not all(isinstance(value, str) for value in split_pair)
                or tuple(split_pair) not in {
                    ("train", "validation"),
                    ("train", "confirmation"),
                    ("validation", "confirmation"),
                }):
            errors.append("trigger overlap adjudication has an invalid label, phrase, or split_pair")
            continue
        key = (label, norm_trigger(phrase), tuple(split_pair))
        if key not in expected_trigger_overlap:
            errors.append(f"unexpected trigger overlap adjudication: {key}")
        if key in found_trigger_overlap:
            errors.append(f"duplicate trigger overlap adjudication: {key}")
        found_trigger_overlap[key] = adjudication
        if phrase != key[1]:
            errors.append(f"trigger overlap phrase must use canonical normalized form: {phrase!r}")
        reviewer = str(adjudication.get("reviewer_role", "")).lower()
        if "independent" not in reviewer or "human" not in reviewer:
            errors.append(f"trigger overlap {key}: reviewer role must identify an independent human")
        if (not valid_review_date(adjudication.get("review_date"))
                or not isinstance(adjudication.get("rationale"), str)
                or not adjudication["rationale"].strip()):
            errors.append(f"trigger overlap {key}: review date and rationale are required")
        if adjudication.get("decision") != "ACCEPT_NECESSARY_CUE":
            errors.append(f"trigger overlap {key}: decision must be ACCEPT_NECESSARY_CUE to pass freeze gate")
    for key in sorted(set(expected_trigger_overlap) - set(found_trigger_overlap)):
        errors.append(f"missing trigger overlap adjudication: {key}")

    trigger_overlap_report = []
    for key, expected_entry in sorted(expected_trigger_overlap.items()):
        trigger_overlap_report.append({
            **expected_entry,
            "adjudication": found_trigger_overlap.get(key),
            "status": "ACCEPTED" if found_trigger_overlap.get(key, {}).get("decision") == "ACCEPT_NECESSARY_CUE" else "NOT_ACCEPTED_OR_MISSING",
        })

    status = "PASS_FREEZE_GATE" if not errors and not bad_review and not cue_hits else "FAIL_DO_NOT_GENERATE"
    return {
        "status": status,
        "scope": "registry metadata/review/overlap checks only; no corpus generation",
        "registry_path": str(path),
        "registry_sha256": sha(path),
        "validator_sha256": sha(Path(__file__)),
        "bound_document_sha256": {name: sha(bound_path) for name, bound_path in BOUND_DOCS.items()},
        "lineage_counts": dict(lineages_per_split),
        "template_count": len(template_ids),
        "normalized_unique_templates": len(normalized_templates),
        "row_totals": {split: {label: sum(counts_by_split[split][label]) for label in LABELS} for split in SPLIT_COUNTS},
        "near_duplicate_pairs_at_0_90_descriptive_only": near_duplicates,
        "trigger_inventories_by_split_and_label": {
            split: {label: sorted(phrases) for label, phrases in by_label.items()}
            for split, by_label in trigger_inventories.items()
        },
        "cross_split_trigger_overlap_adjudications": trigger_overlap_report,
        "prior_cue_overlap_count": len(cue_hits),
        "prior_cue_overlaps": cue_hits,
        "label_exclusive_word_count": sum(1 for labels in single_label_words.values() if len(labels) == 1),
        "review_errors": bad_review,
        "errors": errors,
        "warnings": warnings,
        "limits": [
            "String and metadata checks do not establish natural-language entailment.",
            "A normalized-string similarity ratio of 0.90 is a conservative near-duplicate review trigger; it requires a human DISTINCT rationale, not automatic acceptance.",
            "Lexical exclusivity is descriptive; human semantic review is required.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("registry", type=Path, help="candidate or frozen R75 registry JSON")
    args = parser.parse_args()
    result = validate(args.registry)
    print(json.dumps(result, indent=2, sort_keys=True))
    if result.get("status") != "PASS_FREEZE_GATE":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
