#!/usr/bin/env python3
"""Build a non-frozen R75 registry draft; this script never generates data."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_CANDIDATE = ROOT / "experiments/faustus_r75/template_manifest_candidate_v1.json"
BOUND_DOCS = {
    "r75_plan": ROOT / "research/R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md",
    "amendment_001": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_001.md",
    "amendment_002": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_002.md",
    "amendment_003": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_003.md",
    "amendment_004": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_004.md",
    "source_crosswalk": ROOT / "research/R75_SOURCE_IMPLEMENTATION_CROSSWALK.md",
    "audit_spec": ROOT / "research/R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md",
}
LABELS = ("I", "D", "S", "C", "F")
ROLES = {
    "I": ("individual", "class"),
    "D": ("subclass", "superclass"),
    "S": ("frame_or_class", "relation_slot"),
    "C": ("relation_slot", "filler_type"),
    "F": ("relation_slot", "actual_filler"),
}
TRIGGERS = {
    "I": ["individual", "member", "instance", "object", "category"],
    "D": ["subclass", "narrower", "superclass", "broader", "hierarchy"],
    "S": ["frame", "schema", "slot", "relation", "field"],
    "C": ["every", "all", "possible", "permitted", "type", "filler"],
    "F": ["recorded value", "stored value", "assigned", "actual value", "filler"],
}
TRUTH = {
    "I": "A particular individual is a member of the target class.",
    "D": "The source class is a subclass of the target superclass.",
    "S": "The source frame/class has the named target relation slot.",
    "C": "Every possible filler of the source relation slot belongs to the target type.",
    "F": "The target object is the specific value assigned to the source relation slot.",
}
NON_ENTAILMENTS = {
    "I": ["The source is not thereby a subclass of the target.", "No relation slot or value is asserted."],
    "D": ["The source is a class, not an individual instance.", "No relation slot or value is asserted."],
    "S": ["No actual filler is assigned.", "No admissible filler type is specified."],
    "C": ["No particular value is assigned to the slot.", "No actual filler edge is asserted."],
    "F": ["No range restriction on every possible value is asserted.", "No class membership for the value is asserted."],
}

# F always maps the slot to an actual object. C maps the same source role to a
# filler type, so C/F pairs share slot vocabulary but not their target entity.
F_TEMPLATES = [
    "The recorded value of slot {a} is object {b}.",
    "For relation {a}, the stored value is object {b}.",
    "Object {b} is recorded as the value of field {a}.",
    "The value assigned in this record to {a} is {b}.",
    "This instance assigns object {b} to relation {a}.",
    "Field {a} holds the actual value {b}.",
    "The record stores object {b} under slot {a}.",
    "For this record, {b} fills slot {a} as its value.",
    "The specific filler recorded for relation {a} is object {b}.",
    "Slot {a} is set to object {b} in this instance.",
    "The value entered for relation {a} is the object {b}.",
    "In the data entry, field {a} points to value {b}.",
    "The instance records {b} as the value held by relation {a}.",
    "Object {b} occupies the value position for slot {a}.",
    "The current entry for field {a} names object {b}.",
    "For slot {a}, this record gives {b} as its value.",
    "The relation {a} has the assigned object {b} in this case.",
    "For field {a}, the assigned item is object {b}.",
    "The stored object at relation {a} is {b}.",
    "The record links field {a} to its value, object {b}.",
    "Object {b} is the particular value attached to relation {a}.",
    "This record fills slot {a} with object {b}.",
    "The value attached to {a} in this instance is entity {b}.",
    "For the present entry, slot {a} contains object {b} as its value.",
    "The entry assigns {b} as the actual filler of relation {a}.",
    "In this frame instance, the value of {a} is the object {b}.",
    "The relation record specifies object {b} for slot {a}.",
    "The recorded filler object for slot {a} is {b}.",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def surface_order(text: str) -> list[str]:
    return [m.group(1) for m in sorted(re.finditer(r"\{([ab])\}", text), key=lambda m: m.start())]


def role_metadata(label: str, text: str, lineage_id: str) -> dict:
    src_role, tgt_role = ROLES[label]
    phrase_triggers = [term for term in TRIGGERS[label] if term.lower() in text.lower()]
    return {
        "text": text,
        "source_role": src_role,
        "target_role": tgt_role,
        "surface_argument_order": surface_order(text),
        "source_label": "Table 1",
        "source_doi": "10.1016/0364-0213(89)90024-4",
        "truth_condition": TRUTH[label],
        "non_entailments": NON_ENTAILMENTS[label],
        "contrast_group_id": f"{lineage_id}-{'CF' if label in ('C', 'F') else 'ID'}" if label in ("C", "F", "I", "D") else None,
        "primary_triggers": phrase_triggers or ["PENDING_HUMAN_TRIGGER_REVIEW"],
        "linguistic_tags": {
            "surface_argument_order": surface_order(text),
            "voice": "PENDING_HUMAN_REVIEW",
            "negation": "PENDING_HUMAN_REVIEW",
            "relative_clause": "PENDING_HUMAN_REVIEW",
            "optional_modifiers": "PENDING_HUMAN_REVIEW",
        },
        "review": {
            "decision": "PENDING",
            "reviewer_role": "PENDING_HUMAN_REVIEW",
            "review_date": None,
            "rationale": "Draft form; no semantic or language review completed.",
            "revisions": [],
        },
    }


def build() -> dict:
    old = json.loads(SOURCE_CANDIDATE.read_text())
    old_templates = old["templates"]
    # Remove two known direct R1 cue substrings from inherited draft wording.
    old_templates["I"][22] = "The record for {a} places this object inside class {b}."
    old_templates["D"][0] = "Class {a} is narrower than class {b} in the hierarchy."
    old_templates["C"][10] = "A value may occupy {a} only when it belongs to type {b}."
    old_templates["C"][22] = "The type rule for relation {a} restricts every possible filler to class {b}."

    lineages = []
    for number in range(1, 29):
        lid = f"L{number:03d}"
        if number <= 12:
            split = "train"
            count = 167 if number <= 8 else 166
        elif number <= 20:
            split = "validation"
            count = 63 if number <= 16 else 62
        else:
            split = "confirmation"
            count = 125
        forms = {}
        family_index = number - 1
        for label in LABELS:
            text = F_TEMPLATES[family_index] if label == "F" else old_templates[label][family_index]
            tid = f"R75-{lid}-{label}"
            item = role_metadata(label, text, lid)
            item["template_id"] = tid
            forms[label] = item
        lineages.append({
            "lineage_id": lid,
            "split": split,
            "statement_counts": {label: count for label in LABELS},
            "templates": forms,
        })
    return {
        "schema": "lar-r75-template-registry-v1",
        "status": "DRAFT_REVIEW_REQUIRED",
        "license": "CC0-1.0",
        "source_hashes": {name: sha(path) for name, path in BOUND_DOCS.items()},
        "builder_sha256": sha(Path(__file__)),
        "source_candidate_sha256": sha(SOURCE_CANDIDATE),
        "lineages": lineages,
        "near_duplicate_adjudications": [],
        "generation_status": "NO_DATA_GENERATED",
        "decision_note": "Draft registry only. This builder does not approve templates or generate data. The inherited I/D/S/C wording is from a rejected candidate and remains unreviewed; F forms were rewritten for the actual-filler target role.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    if output.exists():
        raise FileExistsError(f"refusing to overwrite existing draft: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(build(), indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"status": "DRAFT_CREATED_NO_DATA", "path": str(output), "sha256": sha(output)}, indent=2))


if __name__ == "__main__":
    main()
