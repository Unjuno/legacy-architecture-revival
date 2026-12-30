#!/usr/bin/env python3
"""Strict truth-table audit of LogicBench(Aug) propositional commutation labels."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

SOURCE = Path("results/r72_logicbench_aug_preflight_20261206_r2/source/propositional_logic/commutation/data_instances.json")
EXPECTED_SHA256 = "c59038c38801b88661f003a07bb41380e987914a4603679fa99da4c47c84a7d0"


def norm(s):
    return " ".join(str(s or "").casefold().replace("’", "'").split()).strip(" .?!")


def third_person(verb):
    irregular = {"have": "has", "be": "is", "do": "does", "go": "goes"}
    if verb in irregular:
        return irregular[verb]
    if verb.endswith("y") and len(verb) > 1 and verb[-2] not in "aeiou":
        return verb[:-1] + "ies"
    if verb.endswith(("s", "x", "z", "ch", "sh", "o")):
        return verb + "es"
    return verb + "s"


def past(verb):
    irregular = {"go": "went", "be": "was", "have": "had", "do": "did", "run": "ran", "write": "wrote", "read": "read", "eat": "ate", "win": "won", "take": "took"}
    if verb in irregular:
        return irregular[verb]
    if verb.endswith("e"):
        return verb + "d"
    if verb.endswith("y") and len(verb) > 1 and verb[-2] not in "aeiou":
        return verb[:-1] + "ied"
    return verb + "ed"


def tokens(text):
    return norm(text).split()


def negated_form_matches(candidate, positive):
    """Return True only for an exact one-marker auxiliary/inflection contrast."""
    n, p = tokens(candidate), tokens(positive)
    for negative, affirmative in (("isn't", "is"), ("aren't", "are"), ("wasn't", "was"), ("weren't", "were"), ("hasn't", "has"), ("haven't", "have"), ("hadn't", "had"), ("can't", "can"), ("won't", "will")):
        for i, word in enumerate(n):
            if word == negative and n[:i] == p[:i] and n[i + 1:] == p[i + 1:] and i < len(p) and p[i] == affirmative:
                return True
    for negative, conjugate in (("doesn't", third_person), ("don't", lambda x: x), ("didn't", past)):
        for i, word in enumerate(n):
            if word == negative and len(n) > i + 1 and n[:i] == p[:i] and p[i + 1:] == n[i + 2:] and conjugate(n[i + 1]) == p[i + 1]:
                return True
    return False


def match_literal(phrase, atoms):
    key = norm(phrase)
    found = []
    for atom_id, atom in enumerate(atoms):
        if key == norm(atom):
            found.append((atom_id, True))
        elif negated_form_matches(key, norm(atom)):
            found.append((atom_id, False))
    return found[0] if len(found) == 1 else None


def parse_context(context):
    m = re.search(r"\(1\)\s*(.*?)\s+and\s+\(2\)\s*(.*?)\.\s*Note that", context, re.I)
    if not m:
        return None
    p, q = (norm(x) for x in m.groups())
    if not p or not q or p == q:
        return None
    return [p, q]


def parse_question(question):
    prefix = re.match(r"^If at least one of \(1\) and \(2\) is true, can we say, at least one of the following must always be true\?\s*\(a\)\s+", question, re.I)
    if not prefix:
        return None
    body = question[prefix.end():]
    m = re.search(r"\s+(?:and|or)\s+\(b\)\s+", body, re.I)
    if not m:
        return None
    a, b = norm(body[:m.start()]), norm(body[m.end():])
    if not a or not b:
        return None
    return [a, b]


def entails_disjunction(atoms, literals):
    for bits in range(1 << len(atoms)):
        valuation = {i: bool(bits & (1 << i)) for i in range(len(atoms))}
        premise = valuation[0] or valuation[1]
        query = any(valuation[i] if positive else not valuation[i] for i, positive in literals)
        if premise and not query:
            return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    src = root / SOURCE
    out = args.output if args.output.is_absolute() else root / args.output
    if out.exists():
        raise SystemExit(f"preserve existing audit attempt: {out}")
    out.mkdir(parents=True)
    raw = src.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit("pinned Aug source SHA-256 mismatch")
    data = json.loads(raw)
    rows = []
    unresolved = collections.Counter()
    mismatches = inconsistent = 0
    for si, sample in enumerate(data["data_samples"]):
        atoms = parse_context(sample.get("context", ""))
        if atoms is None:
            unresolved["context_parse"] += len(sample.get("qa_pairs", []))
            continue
        for qi, qa in enumerate(sample.get("qa_pairs", [])):
            options = parse_question(qa.get("question", ""))
            literals = [match_literal(x, atoms) for x in options] if options else None
            if not literals or any(x is None for x in literals):
                unresolved["question_or_atom_match"] += 1
                continue
            oracle = entails_disjunction(atoms, literals)
            source_label = norm(qa.get("answer", ""))
            if source_label not in {"yes", "no"}:
                unresolved["label_parse"] += 1
                continue
            oracle_label = "yes" if oracle else "no"
            mismatch = source_label != oracle_label
            mismatches += mismatch
            key = "commutation\0" + str(si) + "\0" + str(qi) + "\0" + norm(sample["context"]) + "\0" + norm(qa["question"])
            rows.append({"row_hash": hashlib.sha256(key.encode()).hexdigest(), "sample_index": si, "query_index": qi, "atom_ids": [x[0] for x in literals], "literal_polarities": [x[1] for x in literals], "source_label": source_label, "oracle_label": oracle_label, "mismatch": mismatch})
    total = sum(len(s.get("qa_pairs", [])) for s in data["data_samples"])
    status = "UNRESOLVED_PARSE" if unresolved else ("SEMANTICS_MISMATCH" if mismatches or inconsistent else "AUDIT_PASS")
    (out / "audit_rows.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in rows))
    report = {"study_id": "R72c", "status": status, "scope": "LogicBench(Aug) propositional commutation only", "source_path": SOURCE.as_posix(), "source_sha256": digest, "contexts": len(data["data_samples"]), "total_queries": total, "parsed_queries": len(rows), "unresolved": dict(sorted(unresolved.items())), "label_mismatches": mismatches, "inconsistent_premises": inconsistent, "evaluation_payload_accessed": False, "models_fit": False, "semantics": "sole premise P OR Q; question asks whether at least one option A OR B must always be true"}
    (out / "summary.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"study_id": "R72c", "status": status, "queries": total, "parsed": len(rows), "unresolved": dict(unresolved), "mismatches": mismatches}, sort_keys=True))


if __name__ == "__main__":
    main()
