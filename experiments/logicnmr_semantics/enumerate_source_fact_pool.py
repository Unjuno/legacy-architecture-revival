"""Bounded extension check with initial facts restricted to source-described pool."""
from itertools import combinations
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.logicnmr_semantics.enumerate_restricted_theories import (
    RULES, LITERALS, CONSISTENT_FACT_MASKS, comp_mask, fixed_points, lit_names, restriction_pass,
)


def run():
    theory_counts = {1: 0, 2: 0}
    case_counts = {"unique": 0, "zero": 0, "multiple": 0}
    examples = []
    for k in (1, 2):
        for theory in combinations(RULES, k):
            if not restriction_pass(theory, include_self=True):
                continue
            theory_counts[k] += 1
            fact_pool = 0
            for prereq, just, _ in theory:
                fact_pool |= prereq | comp_mask(just)
            if fact_pool == 0:
                continue
            for facts in CONSISTENT_FACT_MASKS:
                if facts.bit_count() not in (1, 2) or facts & ~fact_pool:
                    continue
                fps = fixed_points(facts, theory)
                bucket = "zero" if not fps else "unique" if len(fps) == 1 else "multiple"
                case_counts[bucket] += 1
                if bucket != "unique" and len(examples) < 5:
                    examples.append({
                        "facts": lit_names(facts),
                        "fact_pool": lit_names(fact_pool),
                        "rules": [
                            {"prerequisites": lit_names(pre), "justifications": lit_names(just), "conclusion": LITERALS[concl]}
                            for pre, just, concl in theory
                        ],
                        "fixed_points": [lit_names(e) for e in fps],
                    })
    return {
        "restriction": "inclusive self-rule ban",
        "facts": "consistent subsets of size 1 or 2 from prerequisite literals or negated justifications",
        "theories_by_rule_count": theory_counts,
        "theory_fact_cases_by_extension_count": case_counts,
        "counterexamples": examples,
        "bounded_source_pool_pass": case_counts["zero"] == 0 and case_counts["multiple"] == 0,
        "scope": "exhaustive two-atom, at-most-two-rule source-pool abstraction only",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
