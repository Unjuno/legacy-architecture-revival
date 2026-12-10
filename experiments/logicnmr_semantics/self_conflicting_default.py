"""Exhaustive standard-Reiter fixed-point check for one rule-scope edge case."""
from itertools import product
import json

UNIVERSE = ("p(a)", "not p(a)", "q(a)", "not q(a)")
FACTS = frozenset({"p(a)"})
RULE = {
    "prerequisites": ("p(a)",),
    "justifications": ("q(a)",),
    "conclusion": "not q(a)",
}


def neg(lit):
    return lit[4:] if lit.startswith("not ") else "not " + lit


def gamma(candidate, facts):
    closure = set(facts)
    changed = True
    while changed:
        changed = False
        prerequisite_ok = all(x in closure for x in RULE["prerequisites"])
        justifications_ok = all(neg(x) not in candidate for x in RULE["justifications"])
        if prerequisite_ok and justifications_ok and RULE["conclusion"] not in closure:
            closure.add(RULE["conclusion"])
            changed = True
            # Classical deductive closure of an inconsistent set over this finite language.
            if any(neg(x) in closure for x in closure):
                return set(UNIVERSE)
    return closure


def enumerate_fixed_points():
    found = []
    for bits in product((False, True), repeat=len(UNIVERSE)):
        candidate = frozenset(x for x, bit in zip(UNIVERSE, bits) if bit)
        if gamma(candidate, FACTS) == set(candidate):
            found.append(sorted(candidate))
    return found


def run():
    neg_justifications = {neg(x) for x in RULE["justifications"]}
    other_rule_conclusions = set()  # there are no distinct other rules
    all_rule_conclusions = {RULE["conclusion"]}
    no_other_rule_conflict = not (neg_justifications & other_rule_conclusions)
    no_including_self_conflict = not (neg_justifications & all_rule_conclusions)
    fixed = enumerate_fixed_points()
    return {
        "facts": sorted(FACTS),
        "rule": RULE,
        "syntax_bounds_pass": len(RULE["prerequisites"]) <= 2 and len(RULE["justifications"]) <= 2,
        "conclusion_differs_from_prerequisite": RULE["conclusion"] != RULE["prerequisites"][0],
        "literal_self_excluding_other_rule_restriction_passes": no_other_rule_conflict,
        "strong_including_self_restriction_passes": no_including_self_conflict,
        "candidate_extension_count": 2 ** len(UNIVERSE),
        "fixed_points": fixed,
        "reiter_extension_count": len(fixed),
        "scope_ambiguity_demonstrated": no_other_rule_conflict and not no_including_self_conflict and not fixed,
        "scope": "authored finite propositional edge case; does not test upstream data/code or corpus occurrence",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
