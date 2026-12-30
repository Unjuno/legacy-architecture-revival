"""Data-free exhaustive probe of ABD-Partial best-case cost semantics."""
from itertools import product
import json


def enumerate_completions():
    rows = []
    # unknown bits represent R(a,a) and R(b,a); theory: exists x R(x,a).
    for r_aa, r_ba in product((False, True), repeat=2):
        satisfies_theory = r_aa or r_ba
        # alpha(x) := R(x,a), so the cost is the number of true unknown bits.
        cost = int(r_aa) + int(r_ba)
        rows.append({
            "R(a,a)": r_aa,
            "R(b,a)": r_ba,
            "satisfies_theory": satisfies_theory,
            "alpha_cost": cost,
        })
    valid_costs = [row["alpha_cost"] for row in rows if row["satisfies_theory"]]
    return {
        "domain": ["a", "b"],
        "unknown_atoms": ["R(a,a)", "R(b,a)"],
        "theory": "exists x R(x,a)",
        "alpha": "R(x,a)",
        "completion_count": len(rows),
        "satisfying_completion_count": sum(row["satisfies_theory"] for row in rows),
        "all_completions": rows,
        "valid_completion_costs": valid_costs,
        "best_case_minimum": min(valid_costs),
        "maximum_valid_witness_cost": max(valid_costs),
        "costs_not_invariant": len(set(valid_costs)) > 1,
        "semantic_counterexample_confirmed": min(valid_costs) < max(valid_costs),
        "scope": "semantic counterexample only; upstream Z3/evaluator not executed",
    }


if __name__ == "__main__":
    print(json.dumps(enumerate_completions(), indent=2, sort_keys=True))
