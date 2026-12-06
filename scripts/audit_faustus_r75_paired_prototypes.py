#!/usr/bin/env python3
"""Data-free lexical diagnostic for draft R75 paired wording probes."""
from __future__ import annotations

import ast
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOTYPES = ROOT / "experiments/faustus_r75/paired_template_prototypes_v1.json"
R1_CUES = ROOT / "experiments/faustus_minimal/surface_extraction_h1.py"
OLD_MANIFESTS = (
    ROOT / "experiments/r18_minilm_h1/template_manifest_v1.json",
    ROOT / "experiments/faustus_r19/template_manifest_v1.json",
    ROOT / "experiments/r61_faustus_transfer/template_manifest_v1.json",
    ROOT / "experiments/r63_text_to_graph/template_manifest_v1.json",
    ROOT / "experiments/r63_text_to_graph/template_manifest_r64_v1.json",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def norm(text: str) -> str:
    text = text.lower().replace("’", "'")
    text = re.sub(r"\{[ab]\}", "entityplaceholder", text)
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def words(text: str) -> set[str]:
    return set(norm(text).split()) - {"entityplaceholder"}


def get_r1_cues() -> list[str]:
    tree = ast.parse(R1_CUES.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "CUES" for target in node.targets
        ):
            return [cue for group in ast.literal_eval(node.value).values() for cue in group]
    raise RuntimeError("R1 cue bank not found")


def find_strings(value) -> list[str]:
    found: list[str] = []
    if isinstance(value, str):
        if "{" in value and "}" in value:
            found.append(value)
    elif isinstance(value, dict):
        for nested in value.values():
            found.extend(find_strings(nested))
    elif isinstance(value, list):
        for nested in value:
            found.extend(find_strings(nested))
    return found


def main() -> None:
    doc = json.loads(PROTOTYPES.read_text())
    old: list[tuple[str, str]] = [("R1_cue", s) for s in get_r1_cues()]
    for path in OLD_MANIFESTS:
        old.extend((path.name, s) for s in find_strings(json.loads(path.read_text())))
    old = [(source, norm(s)) for source, s in old if norm(s)]

    pair_results = []
    errors: list[str] = []
    expected_roles = {
        "C_vs_F": {"C": ["relation_slot", "filler_type"], "F": ["relation_slot", "actual_filler"]},
        "I_vs_D": {"I": ["individual", "class"], "D": ["subclass", "superclass"]},
    }
    for pair in doc["pairs"]:
        left = words(pair[pair["contrast"].split("_vs_")[0]])
        right = words(pair[pair["contrast"].split("_vs_")[1]])
        if pair.get("argument_roles") != expected_roles.get(pair["contrast"]):
            errors.append(f"{pair['id']}: argument-role contract mismatch")
        union = left | right
        overlap = left & right
        sentence_forms = [pair[pair["contrast"].split("_vs_")[0]], pair[pair["contrast"].split("_vs_")[1]]]
        cue_hits = []
        for form in sentence_forms:
            rendered = norm(form)
            for source, cue in old:
                if len(cue.split()) >= 3 and cue in rendered:
                    cue_hits.append({"source": source, "phrase": cue})
        pair_results.append({
            "id": pair["id"],
            "contrast": pair["contrast"],
            "shared_word_count": len(overlap),
            "union_word_count": len(union),
            "jaccard": round(len(overlap) / len(union), 4) if union else 1.0,
            "left_only_words": sorted(left - right),
            "right_only_words": sorted(right - left),
            "old_cue_hits": cue_hits,
            "semantic_review": "PENDING",
        })
    for control in doc["slot_controls"]:
        if control.get("label") != "S" or control["text"].count("{a}") != 1 or control["text"].count("{b}") != 1:
            errors.append(f"invalid slot control {control.get('id')}")

    report = {
        "status": "DESIGN_DIAGNOSTIC_ONLY",
        "scope": "draft wording probes only; no generated examples, models, or evaluation rows",
        "prototype_sha256": sha(PROTOTYPES),
        "script_sha256": sha(Path(__file__)),
        "pair_count": len(pair_results),
        "slot_control_count": len(doc["slot_controls"]),
        "argument_role_contract": "PASS" if not errors else "FAIL",
        "old_manifest_counts": {p.name: len(find_strings(json.loads(p.read_text()))) for p in OLD_MANIFESTS},
        "R1_cue_count": len(get_r1_cues()),
        "pairs": pair_results,
        "errors": errors,
        "interpretation": "Word overlap is a lexical diagnostic only. It cannot establish entailment, parser competence, label leakage in a trained model, or H1 performance.",
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
