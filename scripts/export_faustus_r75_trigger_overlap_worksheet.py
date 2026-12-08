#!/usr/bin/env python3
"""Export blank, exact-phrase cross-split overlap adjudications for an R75 draft."""
from __future__ import annotations
import argparse, csv, hashlib, json, re
from collections import defaultdict
from pathlib import Path

LABELS = ("I", "D", "S", "C", "F")
SPLITS = ("train", "validation", "confirmation")
PAIRS = (("train", "validation"), ("train", "confirmation"), ("validation", "confirmation"))
FIELDS = ("overlap_id", "label", "normalized_phrase", "split_a", "forms_a_json",
          "split_b", "forms_b_json", "decision", "reviewer_role", "review_date", "rationale")

def norm_trigger(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def export(registry_path: Path, out: Path) -> dict:
    doc = json.loads(registry_path.read_text())
    forms = defaultdict(lambda: defaultdict(list))
    for lineage in doc["lineages"]:
        for label in LABELS:
            item = lineage["templates"][label]
            for phrase in item.get("primary_triggers", []):
                normalized = norm_trigger(str(phrase))
                if normalized:
                    forms[(label, normalized)][lineage["split"]].append({
                        "review_item_id": f"{lineage['lineage_id']}-{label}",
                        "template_id": item["template_id"],
                        "text": item["text"],
                        "declared_phrase": phrase,
                    })
    rows = []
    for (label, phrase), split_forms in sorted(forms.items()):
        for a, b in PAIRS:
            if split_forms[a] and split_forms[b]:
                rows.append({
                    "overlap_id": f"{label}-{phrase.replace(' ', '_')}-{a}-{b}",
                    "label": label, "normalized_phrase": phrase,
                    "split_a": a,
                    "forms_a_json": json.dumps(split_forms[a], ensure_ascii=False, sort_keys=True),
                    "split_b": b,
                    "forms_b_json": json.dumps(split_forms[b], ensure_ascii=False, sort_keys=True),
                    "decision": "", "reviewer_role": "", "review_date": "", "rationale": "",
                })
    if out.exists():
        raise FileExistsError(f"refusing to overwrite {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader(); writer.writerows(rows)
    return {"status": "BLANK_TRIGGER_OVERLAP_REVIEW_AID",
            "registry_sha256": sha(registry_path), "worksheet_sha256": sha(out),
            "row_count": len(rows), "answer_cells_blank": all(not r[k] for r in rows for k in FIELDS[7:]),
            "note": "Overlaps arise from unreviewed author-declared trigger inventories; each exact phrase/context requires independent human adjudication."}

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("registry", type=Path); ap.add_argument("output", type=Path)
    args = ap.parse_args(); print(json.dumps(export(args.registry, args.output), indent=2, sort_keys=True))

if __name__ == "__main__": main()
