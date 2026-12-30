"""Independent tiny Reiter-default semantic fixture for LogicNMR source audit.

Only Python standard library. This is a hand-authored propositional case, not
upstream LogicNMR data and not a general ASP/default-logic implementation.
"""
from itertools import product
import json

ATOMS = ("bird(a)", "injured(a)", "fly(a)", "swim(a)")
UNIVERSE = frozenset(x for atom in ATOMS for x in (atom, "not " + atom))
RULES = (
    {"id": "r1", "prerequisites": ("bird(a)",), "justifications": ("not injured(a)",), "conclusion": "fly(a)"},
    {"id": "r2", "prerequisites": ("injured(a)",), "justifications": (), "conclusion": "not fly(a)"},
)


def complement(literal):
    return literal[4:] if literal.startswith("not ") else "not " + literal


def consistent(literals):
    return all(complement(x) not in literals for x in literals)


def gamma(candidate_extension, facts):
    """Least Reiter closure Γ(E), over the finite literal language."""
    closure = set(facts)
    changed = True
    while changed:
        changed = False
        for rule in RULES:
            prereq_ok = all(p in closure for p in rule["prerequisites"])
            justifications_ok = all(complement(j) not in candidate_extension for j in rule["justifications"])
            if prereq_ok and justifications_ok and rule["conclusion"] not in closure:
                closure.add(rule["conclusion"])
                changed = True
                if not consistent(closure):
                    return set(UNIVERSE)  # finite classical deductive closure of contradiction
    return closure


def enumerate_extensions(facts):
    literals = sorted(UNIVERSE)
    fixed_points = []
    for bits in product((False, True), repeat=len(literals)):
        candidate = frozenset(lit for lit, bit in zip(literals, bits) if bit)
        if gamma(candidate, facts) == set(candidate):
            fixed_points.append(sorted(candidate))
    return fixed_points


def forward_closure(facts):
    """Operational worklist-style executor with defaults checked against current E."""
    extension = set(facts)
    proof = []
    changed = True
    while changed:
        changed = False
        for rule in RULES:
            if all(p in extension for p in rule["prerequisites"]) and all(complement(j) not in extension for j in rule["justifications"]):
                if rule["conclusion"] not in extension:
                    extension.add(rule["conclusion"])
                    proof.append({"rule": rule["id"], "conclusion": rule["conclusion"]})
                    changed = True
                    if not consistent(extension):
                        extension = set(UNIVERSE)
                        return extension, proof
    return extension, proof


def label(query, extension):
    positive = query in extension
    negative = complement(query) in extension
    if positive and negative:
        return "BOTH"
    if positive:
        return "T"
    if negative:
        return "F"
    return "M"


def restriction_check():
    # Every negation of a justification must be absent from all rule conclusions.
    conclusions = {rule["conclusion"] for rule in RULES}
    violated = []
    for rule in RULES:
        for just in rule["justifications"]:
            neg_just = complement(just)
            if neg_just in conclusions:
                violated.append({"rule": rule["id"], "justification": just, "forbidden_conclusion": neg_just})
    return {"passed": not violated, "violations": violated}


def run():
    cases = [
        {"stage": "initial", "facts": {"bird(a)"}},
        {"stage": "after_injury_update", "facts": {"bird(a)", "injured(a)"}},
    ]
    outputs = []
    for case in cases:
        extension, proof = forward_closure(case["facts"])
        all_extensions = enumerate_extensions(case["facts"])
        outputs.append({
            "stage": case["stage"],
            "facts": sorted(case["facts"]),
            "forward_extension": sorted(extension),
            "candidate_fixed_points": all_extensions,
            "unique_extension_count": len(all_extensions),
            "methods_agree": len(all_extensions) == 1 and set(all_extensions[0]) == extension,
            "proof_trace": proof,
            "fly_label": label("fly(a)", extension),
            "swim_label": label("swim(a)", extension),
        })
    return {
        "rules": list(RULES),
        "paper_restriction": restriction_check(),
        "stages": outputs,
        "bounded_fixture_pass": (
            restriction_check()["passed"]
            and all(row["methods_agree"] and row["unique_extension_count"] == 1 for row in outputs)
            and outputs[0]["fly_label"] == "T"
            and outputs[0]["swim_label"] == "M"
            and outputs[1]["fly_label"] == "F"
            and outputs[1]["swim_label"] == "M"
            and [p["rule"] for p in outputs[0]["proof_trace"]] == ["r1"]
            and [p["rule"] for p in outputs[1]["proof_trace"]] == ["r2"]
        ),
        "scope": "bounded hand-authored propositional semantic fixture; not general proof, benchmark, or efficiency evidence",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
