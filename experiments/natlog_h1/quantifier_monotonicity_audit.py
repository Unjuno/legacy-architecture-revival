"""Finite truth-table audit of the adapter's binary quantifier signatures.

`few` is operationalized as a fixed absolute count threshold. This is a
project formalization for checking monotonicity mechanics, not a complete
model of context-sensitive natural-language FEW.
"""

from itertools import combinations
import json

from .dependency_scope import Polarity, QUANTIFIER_RULES


def powerset(n):
    universe = frozenset(range(n))
    return tuple(frozenset(c) for k in range(n + 1) for c in combinations(universe, k))


def denotation(name, restrictor, scope, few_threshold=2, few_mode="fixed_count"):
    overlap = len(restrictor & scope)
    if name in {"every", "each", "all"}:
        return restrictor <= scope
    if name in {"some", "a", "an"}:
        return overlap > 0
    if name == "no":
        return overlap == 0
    if name == "few":
        if few_mode == "fixed_count":
            return overlap < few_threshold
        if few_mode == "relative_fraction":
            return (not restrictor) or overlap / len(restrictor) < 0.5
        raise ValueError(few_mode)
    if name == "most":
        return overlap > len(restrictor - scope)
    raise KeyError(name)


def direction_check(name, arg, direction, sets, threshold, few_mode="fixed_count"):
    failures = []
    witnesses = []
    for narrow in sets:
        for broad in sets:
            if not narrow <= broad:
                continue
            for other in sets:
                left = denotation(name, narrow, other, threshold, few_mode) if arg == 1 else denotation(name, other, narrow, threshold, few_mode)
                right = denotation(name, broad, other, threshold, few_mode) if arg == 1 else denotation(name, other, broad, threshold, few_mode)
                implication = (not left or right) if direction == "up" else (not right or left)
                if not implication:
                    failures.append((narrow, broad, other, left, right))
    if failures:
        row = failures[0]
        witnesses.append({"narrow": sorted(row[0]), "broad": sorted(row[1]), "other_argument": sorted(row[2]), "narrow_truth": row[3], "broad_truth": row[4]})
    return not failures, witnesses, len(failures)


def audit(n=4, few_threshold=2):
    sets = powerset(n)
    rows = []
    expected = {
        "every": ("down", "up"), "each": ("down", "up"), "all": ("down", "up"),
        "some": ("up", "up"), "a": ("up", "up"), "an": ("up", "up"),
        "no": ("down", "down"), "few": ("down", "down"),
        "most": ("nonmonotone", "up"),
    }
    for name, signature in expected.items():
        observed = []
        arg_results = []
        for arg, claimed in enumerate(signature, start=1):
            up_ok, up_witness, up_failures = direction_check(name, arg, "up", sets, few_threshold)
            down_ok, down_witness, down_failures = direction_check(name, arg, "down", sets, few_threshold)
            actual = "up" if up_ok else "down" if down_ok else "nonmonotone"
            observed.append(actual)
            arg_results.append({"argument": arg, "claimed": claimed, "observed": actual,
                                "up_violation_count": up_failures, "down_violation_count": down_failures,
                                "up_counterexample": up_witness, "down_counterexample": down_witness})
        implemented = tuple(x.value for x in QUANTIFIER_RULES[name])
        rows.append({"quantifier": name, "expected": list(signature), "observed": observed,
                     "adapter_signature": list(implemented), "matches_adapter": tuple(observed) == implemented,
                     "matches_source_interpretation": tuple(observed) == signature,
                     "arguments": arg_results})
    few_relative = []
    for arg in (1, 2):
        up_ok, up_witness, up_failures = direction_check("few", arg, "up", sets, few_threshold, "relative_fraction")
        down_ok, down_witness, down_failures = direction_check("few", arg, "down", sets, few_threshold, "relative_fraction")
        few_relative.append({"argument": arg, "observed": "up" if up_ok else "down" if down_ok else "nonmonotone",
                             "up_violation_count": up_failures, "down_violation_count": down_failures,
                             "up_counterexample": up_witness, "down_counterexample": down_witness})
    all_match = all(r["matches_adapter"] and r["matches_source_interpretation"] for r in rows)
    return {
        "status": "PASS_FIXED_COUNT_FEW_MECHANICS; FEW_RESTRICTOR_FORMALIZATION_IS_PROJECT_CHOICE" if all_match else "FAIL_QUANTIFIER_SIGNATURE_MISMATCH",
        "domain_size": n, "subset_count": len(sets),
        "subset_inclusion_pairs": sum(1 for a in sets for b in sets if a <= b),
        "comparisons_per_direction_per_argument": sum(1 for a in sets for b in sets if a <= b) * len(sets),
        "few_semantics": f"|A intersection B| < {few_threshold} (fixed absolute threshold)",
        "few_relative_alternative": {"semantics": "A is empty or |A intersection B|/|A| < 0.5", "arguments": few_relative},
        "source_basis": "MacCartney & Manning (2007), p.194: every, no/few as downward contexts; p.194-195: most restrictor argument nonmonotone and nuclear scope upward. The paper's cited sentence does not uniquely define a binary denotation for context-sensitive FEW; exact FEW restrictor signature is operationalized here and remains a project interpretation.",
        "rows": rows,
        "limitations": [
            "exhaustive only over all subsets of a four-element finite domain",
            "few uses a fixed absolute count threshold, not a context-sensitive natural-language model",
            "mechanics audit does not validate parser structures or linguistic data",
            "no FraCaS/WHiC rows, parser/model weights, or external model outputs accessed",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
