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
    # Model the paper's downward-restrictor example as entailment between
    # generalized quantifiers: every predicate satisfying broad athletes
    # under FEW must also satisfy narrow sprinters under FEW.
    universe = frozenset(range(n))
    broad_athletes = frozenset(range(max(1, n - 1)))
    narrow_sprinters = frozenset({0}) if broad_athletes else frozenset()
    source_example_rows = []
    relative_counterexamples = []
    for predicate in sets:
        broad_fixed = denotation("few", broad_athletes, predicate, few_threshold, "fixed_count")
        narrow_fixed = denotation("few", narrow_sprinters, predicate, few_threshold, "fixed_count")
        broad_relative = denotation("few", broad_athletes, predicate, few_threshold, "relative_fraction")
        narrow_relative = denotation("few", narrow_sprinters, predicate, few_threshold, "relative_fraction")
        source_example_rows.append({"predicate_extension": sorted(predicate),
                                    "broad_athletes_few": broad_fixed,
                                    "narrow_sprinters_few": narrow_fixed,
                                    "fixed_count_entailment_holds": (not broad_fixed or narrow_fixed)})
        if broad_relative and not narrow_relative:
            relative_counterexamples.append({"predicate_extension": sorted(predicate),
                                             "broad_athletes_few": broad_relative,
                                             "narrow_sprinters_few": narrow_relative})
    source_example = {
        "paper_example": "few athletes entails few sprinters",
        "finite_encoding": {"domain": sorted(universe), "athletes": sorted(broad_athletes), "sprinters": sorted(narrow_sprinters)},
        "predicate_extensions_checked": len(sets),
        "fixed_count_entailment_passes_all_predicates": all(r["fixed_count_entailment_holds"] for r in source_example_rows),
        "fixed_count_rows": source_example_rows,
        "relative_fraction_counterexamples": relative_counterexamples,
    }
    fish = frozenset({0, 1, 2}) if n >= 3 else universe
    sharks = frozenset({0, 1}) if n >= 2 else universe
    boats = frozenset({0, 1}) if n >= 2 else universe
    vehicles = universe
    swims = frozenset({0, 1}) if n >= 2 else universe
    moves = frozenset({0, 1, 2}) if n >= 3 else universe
    every_restrictor_checks = [
        {"predicate_extension": sorted(p),
         "fish_every_p": denotation("every", fish, p),
         "shark_every_p": denotation("every", sharks, p),
         "entailment_holds": (not denotation("every", fish, p) or denotation("every", sharks, p))}
        for p in sets
    ]
    fish_swims = fish
    sharks_swim = sharks
    most_boats_to_vehicles = [p for p in sets if denotation("most", boats, p) and not denotation("most", vehicles, p)]
    most_vehicles_to_boats = [p for p in sets if denotation("most", vehicles, p) and not denotation("most", boats, p)]
    source_examples = {
        "every_fish_entails_every_shark": {
            "primary_text_location": "MacCartney & Manning (2007), p.194-195",
            "finite_encoding": {"domain": sorted(universe), "fish": sorted(fish), "sharks": sorted(sharks)},
            "predicate_extensions_checked": len(sets),
            "entailment_holds_for_all_predicates": all(x["entailment_holds"] for x in every_restrictor_checks),
            "source_sentence_encoding": {"swims": sorted(fish_swims),
                                         "every_fish_swims": denotation("every", fish, fish_swims),
                                         "every_shark_swims": denotation("every", sharks, fish_swims),
                                         "sentence_entailment_holds": (not denotation("every", fish, fish_swims) or denotation("every", sharks, fish_swims))},
            "rows": every_restrictor_checks,
        },
        "every_shark_swims_entails_every_shark_moves": {
            "primary_text_location": "MacCartney & Manning (2007), p.194-195",
            "finite_encoding": {"domain": sorted(universe), "sharks": sorted(sharks), "swims": sorted(swims), "moves": sorted(moves)},
            "antecedent_true": denotation("every", sharks, swims),
            "consequent_true": denotation("every", sharks, moves),
            "entailment_holds": (not denotation("every", sharks, swims) or denotation("every", sharks, moves)),
            "scope_relation": "swims subset moves",
        },
        "most_boats_independent_of_most_vehicles": {
            "primary_text_location": "MacCartney & Manning (2007), p.194",
            "finite_encoding": {"domain": sorted(universe), "boats": sorted(boats), "vehicles": sorted(vehicles)},
            "predicate_extensions_checked": len(sets),
            "boats_entails_vehicles_counterexample": sorted(most_boats_to_vehicles[0]) if most_boats_to_vehicles else None,
            "vehicles_entails_boats_counterexample": sorted(most_vehicles_to_boats[0]) if most_vehicles_to_boats else None,
            "independence_demonstrated": bool(most_boats_to_vehicles and most_vehicles_to_boats),
        },
    }
    source_examples_pass = n < 4 or (
        source_examples["every_fish_entails_every_shark"]["entailment_holds_for_all_predicates"]
        and source_examples["every_fish_entails_every_shark"]["source_sentence_encoding"]["sentence_entailment_holds"]
        and source_examples["every_shark_swims_entails_every_shark_moves"]["entailment_holds"]
        and source_examples["most_boats_independent_of_most_vehicles"]["independence_demonstrated"]
    )
    all_match = all(r["matches_adapter"] and r["matches_source_interpretation"] for r in rows) and source_examples_pass
    return {
        "status": "PASS_FIXED_COUNT_FEW_MECHANICS; FEW_RESTRICTOR_FORMALIZATION_IS_PROJECT_CHOICE" if all_match else "FAIL_QUANTIFIER_SIGNATURE_MISMATCH",
        "domain_size": n, "subset_count": len(sets),
        "subset_inclusion_pairs": sum(1 for a in sets for b in sets if a <= b),
        "comparisons_per_direction_per_argument": sum(1 for a in sets for b in sets if a <= b) * len(sets),
        "few_semantics": f"|A intersection B| < {few_threshold} (fixed absolute threshold)",
        "additional_primary_examples_pass": source_examples_pass,
        "few_relative_alternative": {"semantics": "A is empty or |A intersection B|/|A| < 0.5", "arguments": few_relative},
        "source_example_check": source_example,
        "additional_primary_example_checks": source_examples,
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
