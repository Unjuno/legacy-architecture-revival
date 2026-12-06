#!/usr/bin/env python3
"""Independent truth-table and coverage check for R72c; Aug source only."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path

SOURCE = Path("results/r72_logicbench_aug_preflight_20261206_r2/source/propositional_logic/commutation/data_instances.json")
SOURCE_SHA = "c59038c38801b88661f003a07bb41380e987914a4603679fa99da4c47c84a7d0"


def clean(x):
    return " ".join(str(x or "").casefold().replace("’", "'").split()).strip(" .?!")


def present3(v):
    irregular = {"have": "has", "go": "goes", "do": "does", "be": "is"}
    if v in irregular:
        return irregular[v]
    if len(v) > 1 and v.endswith("y") and v[-2] not in "aeiou":
        return v[:-1] + "ies"
    return v + ("es" if v.endswith(("s", "x", "z", "ch", "sh", "o")) else "s")


def past_form(v):
    irregular = {"go": "went", "be": "was", "have": "had", "do": "did", "run": "ran", "write": "wrote", "read": "read", "eat": "ate", "win": "won", "take": "took"}
    if v in irregular:
        return irregular[v]
    if v.endswith("e"):
        return v + "d"
    if v.endswith("y") and len(v) > 1 and v[-2] not in "aeiou":
        return v[:-1] + "ied"
    return v + "ed"


def is_complement(form, base):
    n, p = clean(form).split(), clean(base).split()
    copulas = {"isn't": "is", "aren't": "are", "wasn't": "was", "weren't": "were", "hasn't": "has", "haven't": "have", "hadn't": "had", "can't": "can", "won't": "will"}
    for i, w in enumerate(n):
        if w in copulas and i < len(p) and n[:i] == p[:i] and n[i+1:] == p[i+1:] and p[i] == copulas[w]:
            return True
    transforms = {"doesn't": present3, "don't": lambda x: x, "didn't": past_form}
    for i, w in enumerate(n):
        if w in transforms and len(n) > i+1 and n[:i] == p[:i] and p[i+1:] == n[i+2:] and transforms[w](n[i+1]) == p[i+1]:
            return True
    return False


def parse_atoms(context):
    m = re.search(r"\(1\)\s*(.*?)\s+and\s+\(2\)\s*(.*?)\.\s*Note that", context, re.I)
    if not m:
        return None
    items = [clean(m.group(1)), clean(m.group(2))]
    return items if all(items) and items[0] != items[1] else None


def parse_options(question):
    start = re.match(r"^If at least one of \(1\) and \(2\) is true, can we say, at least one of the following must always be true\?\s*\(a\)\s+", question, re.I)
    if not start:
        return None
    body = question[start.end():]
    split = re.search(r"\s+(?:and|or)\s+\(b\)\s+", body, re.I)
    if not split:
        return None
    ans = [clean(body[:split.start()]), clean(body[split.end():])]
    return ans if all(ans) else None


def atom_ref(option, atoms):
    refs = []
    for j, atom in enumerate(atoms):
        if clean(option) == atom:
            refs.append((j, True))
        elif is_complement(option, atom):
            refs.append((j, False))
    return refs[0] if len(refs) == 1 else None


def truth_oracle(refs):
    for p, q in itertools.product((False, True), repeat=2):
        valuation = (p, q)
        if not (p or q):
            continue
        answer = any(valuation[j] == polarity for j, polarity in refs)
        if not answer:
            return "no"
    return "yes"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--verification-name", default="independent_verification.json")
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    out = args.output if args.output.is_absolute() else root / args.output
    dest = out / args.verification_name
    if dest.exists():
        raise SystemExit("preserve existing audit verification")
    src = root / SOURCE
    raw = src.read_bytes()
    errors = []
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        errors.append("source_hash")
    data = json.loads(raw)
    saved = [json.loads(x) for x in (out / "audit_rows.jsonl").read_text().splitlines() if x]
    expected = []
    unresolved = 0
    for si, sample in enumerate(data["data_samples"]):
        atoms = parse_atoms(sample.get("context", ""))
        if atoms is None:
            unresolved += len(sample.get("qa_pairs", []))
            continue
        for qi, qa in enumerate(sample.get("qa_pairs", [])):
            opts = parse_options(qa.get("question", ""))
            refs = [atom_ref(x, atoms) for x in opts] if opts else None
            if not refs or any(x is None for x in refs) or clean(qa.get("answer")) not in {"yes", "no"}:
                unresolved += 1
                continue
            gold = clean(qa["answer"])
            oracle = truth_oracle(refs)
            key = "commutation\0" + str(si) + "\0" + str(qi) + "\0" + clean(sample["context"]) + "\0" + clean(qa["question"])
            expected.append({"row_hash": hashlib.sha256(key.encode()).hexdigest(), "sample_index": si, "query_index": qi, "atom_ids": [x[0] for x in refs], "literal_polarities": [x[1] for x in refs], "source_label": gold, "oracle_label": oracle, "mismatch": gold != oracle})
    if len(saved) != len(expected) or saved != expected:
        errors.append("row_replay_or_coverage")
    mismatches = sum(x["mismatch"] for x in expected)
    total = sum(len(s.get("qa_pairs", [])) for s in data["data_samples"])
    status = "UNRESOLVED_PARSE" if unresolved else ("SEMANTICS_MISMATCH" if mismatches else "AUDIT_PASS")
    summary = json.loads((out / "summary.json").read_text())
    if summary.get("source_sha256") != SOURCE_SHA or summary.get("total_queries") != total or summary.get("parsed_queries") != len(expected) or summary.get("label_mismatches") != mismatches or summary.get("status") != status:
        errors.append("summary_reproduction")
    result = {"study_id": "R72c", "status": "PASS" if not errors else "FAIL", "errors": errors, "source_rows": total, "parsed_rows": len(expected), "unresolved_rows": unresolved, "mismatches": mismatches, "semantic_audit_status": status, "eval_payload_opened": False}
    dest.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"study_id": "R72c", "verification": result["status"], "semantic_status": status, "errors": len(errors), "rows": len(expected), "unresolved": unresolved, "mismatches": mismatches}, sort_keys=True))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
