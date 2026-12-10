"""Exhaustive two-atom/two-rule Reiter fixed-point audit.

Standard-library only. Not an ASP implementation or general theorem prover.
"""
from itertools import combinations
import json

# Atom pairs: p / not-p = 0/1; q / not-q = 2/3.
LITERALS = ("p", "not p", "q", "not q")
N = len(LITERALS)
ALL = (1 << N) - 1
COMPLEMENT = (1, 0, 3, 2)
CONSISTENT_FACT_MASKS = []
for mask in range(1 << N):
    if all(not (mask & (1 << x) and mask & (1 << COMPLEMENT[x])) for x in range(N)):
        CONSISTENT_FACT_MASKS.append(mask)


def comp_mask(mask):
    out = 0
    for x in range(N):
        if mask & (1 << x):
            out |= 1 << COMPLEMENT[x]
    return out


def subsets_upto_two():
    items = range(N)
    return [sum(1 << x for x in subset) for k in range(3) for subset in combinations(items, k)]


LITERAL_SETS = subsets_upto_two()
RULES = [
    (pre, just, concl)
    for pre in LITERAL_SETS
    for just in LITERAL_SETS
    for concl in range(N)
]


def restriction_pass(theory, include_self):
    conclusions = sum(1 << rule[2] for rule in theory)
    for i, (_, just, _) in enumerate(theory):
        neg_justifications = comp_mask(just)
        if include_self:
            other_conclusions = conclusions
        else:
            other_conclusions = sum(1 << rule[2] for j, rule in enumerate(theory) if i != j)
        if neg_justifications & other_conclusions:
            return False
    return True


def gamma(candidate_extension, facts, theory):
    closure = facts
    while True:
        old = closure
        for pre, just, conclusion in theory:
            just_ok = (comp_mask(just) & candidate_extension) == 0
            if (pre & closure) == pre and just_ok:
                closure |= 1 << conclusion
                # Classical deductive closure of any contradiction within the finite language.
                if comp_mask(closure) & closure:
                    return ALL
        if closure == old:
            return closure


def fixed_points(facts, theory):
    return [e for e in range(1 << N) if gamma(e, facts, theory) == e]


def lit_names(mask):
    return [LITERALS[x] for x in range(N) if mask & (1 << x)]


def inspect(include_self):
    theory_counts = {0: 0, 1: 0, 2: 0}
    case_counts = {"unique": 0, "zero": 0, "multiple": 0}
    examples = []
    for k in range(3):
        for theory in combinations(RULES, k):
            if not restriction_pass(theory, include_self):
                continue
            theory_counts[k] += 1
            for facts in CONSISTENT_FACT_MASKS:
                fps = fixed_points(facts, theory)
                bucket = "zero" if not fps else "unique" if len(fps) == 1 else "multiple"
                case_counts[bucket] += 1
                if bucket != "unique" and len(examples) < 3:
                    examples.append({
                        "facts": lit_names(facts),
                        "rules": [
                            {"prerequisites": lit_names(pre), "justifications": lit_names(just), "conclusion": LITERALS[concl]}
                            for pre, just, concl in theory
                        ],
                        "fixed_points": [lit_names(e) for e in fps],
                    })
    return {
        "theories_by_rule_count": theory_counts,
        "theory_fact_cases_by_extension_count": case_counts,
        "counterexamples": examples,
    }


def run():
    inclusive = inspect(include_self=True)
    distinct_other = inspect(include_self=False)
    return {
        "language": list(LITERALS),
        "rule_space_size": len(RULES),
        "consistent_fact_sets": len(CONSISTENT_FACT_MASKS),
        "candidate_extensions_per_case": 1 << N,
        "inclusive_restriction": inclusive,
        "distinct_other_only_restriction": distinct_other,
        "bounded_hypothesis_confirmed": (
            inclusive["theory_fact_cases_by_extension_count"]["zero"] == 0
            and inclusive["theory_fact_cases_by_extension_count"]["multiple"] == 0
            and (distinct_other["theory_fact_cases_by_extension_count"]["zero"] > 0
                 or distinct_other["theory_fact_cases_by_extension_count"]["multiple"] > 0)
        ),
        "scope": "exhaustive two-atom, at-most-two-default propositional fragment only",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
