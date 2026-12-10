#!/usr/bin/env python3
"""Data-free offset/BIO mechanics fixture for subword tokenizers."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/controlled_property_inheritance"))
import runtime  # noqa: E402


def segmented_symbol(text: str, symbol: str, kind: str):
    start = text.index(symbol)
    # Deliberately split a typed symbol into arbitrary subword-like offsets.
    cuts = [start, start + 3, start + 6, start + len(symbol)]
    offsets = [(cuts[i], cuts[i + 1]) for i in range(3)]
    labels = [f"B-{kind}", f"I-{kind}", f"I-{kind}"]
    return offsets, labels


def run() -> dict:
    rows = {}
    text = "entity_03 belongs to class category_01."
    ent_offsets, ent_labels = segmented_symbol(text, "entity_03", "ENTITY")
    cat_offsets, cat_labels = segmented_symbol(text, "category_01", "CATEGORY")
    offsets = [(0, 0), *ent_offsets, (9, text.index("category_01")), *cat_offsets, (len(text) - 1, len(text)), (0, 0), (0, 0)]
    labels = ["O", *ent_labels, "O", *cat_labels, "O", "O", "O"]
    decoded = runtime.decode_bio_fact_offsets(text, offsets, labels)
    rows["subword_entity_category_with_special_and_padding_offsets"] = {
        "pass": decoded == ("instance_of", "entity_03", "category_01"),
        "decoded": decoded,
    }
    entcat_offsets, entcat_labels = offsets[:], labels[:]

    prop = "category_01 has trait value_07."
    cat_offsets, cat_labels = segmented_symbol(prop, "category_01", "CATEGORY")
    val_offsets, val_labels = segmented_symbol(prop, "value_07", "VALUE")
    offsets = [(0, 0), *cat_offsets, (len("category_01"), prop.index("value_07")), *val_offsets, (len(prop) - 1, len(prop)), (0, 0)]
    labels = ["O", *cat_labels, "O", *val_labels, "O", "O"]
    decoded = runtime.decode_bio_fact_offsets(prop, offsets, labels)
    rows["subword_category_value"] = {"pass": decoded == ("has_property", "category_01", "value_07"), "decoded": decoded}

    mutations = {}
    cases = {
        "continuation_without_begin": (text, entcat_offsets, ["O", "I-ENTITY", *entcat_labels[2:]]),
        "typed_special_token": (text, [(0, 0), *entcat_offsets[1:]], ["B-ENTITY", *entcat_labels[1:]]),
        "offset_out_of_range": (text, [(0, 0), (0, len(text) + 1), *entcat_offsets[2:]], entcat_labels),
    }
    for name, (surface, bad_offsets, bad_labels) in cases.items():
        try:
            runtime.decode_bio_fact_offsets(surface, bad_offsets, bad_labels)
            mutations[name] = {"rejected": False, "error": None}
        except ValueError as exc:
            mutations[name] = {"rejected": True, "error": str(exc)}
    rows["mutations"] = mutations
    passed = all(rows[k]["pass"] for k in ("subword_entity_category_with_special_and_padding_offsets", "subword_category_value")) and all(v["rejected"] for v in mutations.values())
    return {"status": "PASS_MECHANICS_ONLY" if passed else "FAIL_MECHANICS", "scope": "hand-authored offset fixture; no tokenizer/model/data used", "cases": rows}


if __name__ == "__main__":
    report = run()
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["status"] == "PASS_MECHANICS_ONLY" else 2)
