#!/usr/bin/env python3
"""Enumerate the declared R90 surface forms; generate no benchmark rows."""
from __future__ import annotations
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments" / "r90_text_audit"))
from parser_a_core import parse

SURFACES = {
    "parent": [
        ("{x} is the parent of {y}", "forward"),
        ("{x} is a parent to {y}", "forward"),
        ("{y} is the child of {x}", "forward"),
        ("{y} is {x}'s child", "forward"),
        ("{y} is the offspring of {x}", "heldout"),
        ("{x} is the progenitor of {y}", "heldout"),
    ],
    "sibling": [
        ("{x} and {y} are siblings", "forward"),
        ("{x} is a sibling of {y}", "forward"),
        ("{y} is {x}'s sibling", "forward"),
        ("{x} and {y} are brothers", "heldout"),
        ("{x} and {y} are sisters", "heldout"),
    ],
    "spouse": [
        ("{x} and {y} are married", "forward"),
        ("{x} is married to {y}", "forward"),
        ("{x} and {y} are spouses", "forward"),
        ("{x} wed {y}", "heldout"),
        ("{x} is the spouse of {y}", "heldout"),
    ],
}

def main():
    rows=[]
    for relation, forms in SURFACES.items():
        for i, (template, family) in enumerate(forms):
            text=template.format(x="Alice", y="Bob")
            predicted=parse(text)
            expected=(relation, "Alice", "Bob")
            if relation in {"sibling", "spouse"}:
                expected=(relation, "Alice", "Bob")
            rows.append({"id":f"{relation}_{i+1}","family":family,"text":text,"expected":expected,"predicted":predicted,"exact":predicted==expected})
    output={"status":"DATA_FREE_DESIGN_CEILING_PROBE_ONLY","generated_benchmark_rows":0,"enumerated_declared_surfaces":len(rows),"exact":sum(r["exact"] for r in rows),"accuracy":sum(r["exact"] for r in rows)/len(rows),"rows":rows,"caution":"Parser patterns were authored directly from the declared grammar. This confirms finite-grammar ceiling potential, not independent semantic validity or general-language performance."}
    out=Path("results/r90_parser_ceiling_probe_20261207_r1")
    out.mkdir(parents=True,exist_ok=True)
    (out/"audit.json").write_text(json.dumps(output,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in output.items() if k!="rows"},indent=2))
if __name__=="__main__": main()
