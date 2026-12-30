#!/usr/bin/env python3
"""Extract the frozen R19 template table and audit it against prior cue banks."""
from __future__ import annotations

import ast
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "research/R19_FAUSTUS_MINILM_H1_PLAN.md"
AMENDMENT = ROOT / "research/R19_PRE_DATA_AMENDMENT.md"
OLD_R1 = ROOT / "experiments/faustus_minimal/surface_extraction_h1.py"
OLD_R18 = ROOT / "experiments/r18_minilm_h1/template_manifest_v1.json"
OUT = ROOT / "experiments/faustus_r19/template_manifest_v1.json"
LABELS = ("I", "D", "S", "C", "F", "V", "=", "#")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_old_r1_cues() -> list[str]:
    tree = ast.parse(OLD_R1.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "CUES" for target in node.targets
        ):
            mapping = ast.literal_eval(node.value)
            return [cue for cues in mapping.values() for cue in cues]
    raise RuntimeError("R1 cue manifest not found")


def load_old_r18_texts() -> list[str]:
    doc = json.loads(OLD_R18.read_text())
    return [template for templates in doc["templates"].values() for template in templates]


def parse_table(text: str) -> dict[str, list[str]]:
    rows: dict[str, list[str]] = {}
    in_table = False
    for line in text.splitlines():
        if line.startswith("| Link | Family 0 |"):
            in_table = True
            continue
        if in_table and line.startswith("|---"):
            continue
        if in_table and line.startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            label = cells[0].strip("`")
            if label in LABELS:
                if len(cells) != 9:
                    raise ValueError(f"expected 8 families for {label}, got {len(cells)-1}")
                rows[label] = [cell.strip("`") for cell in cells[1:]]
        elif in_table:
            break
    if tuple(rows) != LABELS:
        raise ValueError(f"template table labels/order mismatch: {tuple(rows)}")
    return rows


def norm(value: str) -> str:
    return re.sub(r"\s+", " ", value.lower().replace("’", "'")).strip()


def main() -> None:
    templates = parse_table(PLAN.read_text())
    errors: list[str] = []
    flattened: list[str] = []
    for label, variants in templates.items():
        for family, text in enumerate(variants):
            if text.count("{a}") != 1 or text.count("{b}") != 1:
                errors.append(f"{label}[{family}]: expected one '{{a}}' and one '{{b}}' placeholder")
            elif text.index("{a}") > text.index("{b}"):
                errors.append(f"{label}[{family}]: supplied source span is mentioned after target")
            flattened.append(norm(text))
    if len(set(flattened)) != len(flattened):
        errors.append("duplicate full-sentence realization")

    prior = [*load_old_r1_cues(), *load_old_r18_texts()]
    for label, variants in templates.items():
        for family, text in enumerate(variants):
            rendered = norm(text.format(a="abstractsource", b="abstracttarget"))
            for cue in prior:
                old = norm(cue)
                if old and old in rendered:
                    errors.append(f"{label}[{family}]: exact old cue-string overlap: {cue!r}")

    if errors:
        raise SystemExit("R19 template audit FAIL:\n- " + "\n- ".join(errors))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "version": 1,
        "status": "FROZEN_BEFORE_R19_DATA_GENERATION",
        "plan_sha256": sha(PLAN),
        "amendment_sha256": sha(AMENDMENT),
        "argument_contract": "Each template mentions supplied source argument {a} before target argument {b}; graph compilation uses that fixed order.",
        "split": {"train": [0, 1, 2, 3, 4, 5], "validation": [6], "test": [7]},
        "templates": templates,
        "audit": {
            "status": "PASS",
            "template_count": len(flattened),
            "unique_full_sentences": len(set(flattened)),
            "prior_r1_r18_exact_cue_overlap_count": 0,
            "prior_r1_cue_count": len(load_old_r1_cues()),
            "prior_r18_sentence_count": len(load_old_r18_texts()),
            "checks": ["8 labels x 8 distinct templates", "one ordered pair of argument placeholders", "no exact full sentence duplication", "no old R1 cue or R18 sentence appears as a substring"],
        },
    }
    OUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(manifest["audit"], indent=2))


if __name__ == "__main__":
    main()
