#!/usr/bin/env python3
"""Temporary synthetic mechanics smoke for the three-sheet R75 bundle verifier.

All plausible-looking values live in TemporaryDirectory only; they are never
review decisions and never modify the actual blank worksheets or candidate.
"""
from __future__ import annotations
import argparse,csv,json,tempfile
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.verify_faustus_r75_review_bundle import (
    ROOT,SEMANTIC_FIELDS,METADATA_FIELDS,OVERLAP_FIELDS,audit,sha,
)

REGISTRY=ROOT/"experiments/faustus_r75/template_registry_candidate_v8_r8.json"
SEM=ROOT/"research/R75_CANDIDATE_V8_R8_REVIEW_WORKBOOK.csv"
META=ROOT/"research/R75_CANDIDATE_V8_R8_TRIGGER_TAG_WORKSHEET.csv"
OVER=ROOT/"research/R75_CANDIDATE_V8_R8_TRIGGER_OVERLAP_WORKSHEET.csv"


def rows(path):
    with path.open(newline="",encoding="utf-8-sig") as f:return list(csv.DictReader(f))

def write(path,fields,data):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    if a.output.exists():raise FileExistsError(a.output)
    with tempfile.TemporaryDirectory(prefix="r75-bundle-smoke-") as td:
        d=Path(td);s=rows(SEM);m=rows(META);o=rows(OVER)
        for r in s:r.update(entailment_decision="APPROVED",edge_direction_correct="YES",extra_edge_present="NO",naturalness_1_to_5="4",reviewer_notes="synthetic fixture only",proposed_revision="")
        for r in m:r.update(reviewed_primary_trigger_phrases=r["declared_label_trigger_inventory_reference"],trigger_rationale="synthetic fixture only",reviewed_voice="active",reviewed_construction="fixture",reviewed_negation="none",reviewed_modifiers="none",reviewer_role="independent human synthetic fixture only",review_date="2099-01-01",review_notes="not a real review")
        for r in o:r.update(decision="ACCEPT_NECESSARY_CUE",reviewer_role="independent human synthetic fixture only",review_date="2099-01-01",rationale="synthetic fixture only")
        sp,mp,op=d/"semantic.csv",d/"metadata.csv",d/"overlaps.csv"
        write(sp,SEMANTIC_FIELDS,s);write(mp,METADATA_FIELDS,m);write(op,OVERLAP_FIELDS,o)
        candidate_sha=sha(REGISTRY)
        good=audit(sp,mp,op,REGISTRY,candidate_sha)
        if good["status"]!="STRUCTURALLY_COMPLETE_REQUIRES_INDEPENDENT_IDENTITY_AND_SEMANTIC_AUDIT":raise SystemExit("synthetic complete bundle was not recognized")
        bad_hash=audit(sp,mp,op,REGISTRY,"0"*64)
        if bad_hash["status"]!="NOT_READY_REVIEW_BUNDLE_INCOMPLETE_OR_MISALIGNED":raise SystemExit("wrong candidate hash was accepted")
        broken=list(s);broken[0]=dict(broken[0]);broken[0]["template_text"]="tampered"
        write(sp,SEMANTIC_FIELDS,broken)
        bad_text=audit(sp,mp,op,REGISTRY,candidate_sha)
        if bad_text["status"]!="NOT_READY_REVIEW_BUNDLE_INCOMPLETE_OR_MISALIGNED":raise SystemExit("tampered semantic text was accepted")
        report={"status":"MECHANICS_SMOKE_PASS","scope":"temporary synthetic placeholder values only; no actual review decisions","candidate_hash_binding_case":bad_hash["status"],"identity_tamper_case":bad_text["status"],"synthetic_complete_case":good["status"],"semantic_rows":good["semantic_rows"],"metadata_rows":good["metadata_rows"],"overlap_rows":good["overlap_rows"],"actual_review_worksheets_modified":False,"candidate_modified":False,"limitations":["This tests structural code behavior only; it does not validate a real reviewer, truth conditions, naturalness, or independence."]}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n");print(json.dumps(report,indent=2,sort_keys=True))

if __name__=="__main__":main()
