#!/usr/bin/env python3
"""Reproduce a small arithmetic counterexample to QUITE Appendix E's printed factorization.

This is a paper-math check only. It does not access corpus rows, original BN assets,
or the authors' subnetwork-generation code.
"""
from itertools import product


def main() -> None:
    # A,B are independent fair binary roots; C = A XOR B deterministically.
    p_root = {0: 0.5, 1: 0.5}

    def p_c_given_ab(c: int, a: int, b: int) -> float:
        return float(c == (a ^ b))

    correct = {c: 0.0 for c in (0, 1)}
    printed = {c: 0.0 for c in (0, 1)}
    for a, b in product((0, 1), repeat=2):
        p_ab = p_root[a] * p_root[b]
        for c in (0, 1):
            p_c_ab = p_c_given_ab(c, a, b)
            correct[c] += p_c_ab * p_ab

    # Compute the ordinary conditionals appearing in the printed equation.
    p_c_a = {}
    p_c_b = {}
    for c in (0, 1):
        for a in (0, 1):
            p_c_a[c, a] = sum(
                p_c_given_ab(c, a, b) * p_root[b] for b in (0, 1)
            )
        for b in (0, 1):
            p_c_b[c, b] = sum(
                p_c_given_ab(c, a, b) * p_root[a] for a in (0, 1)
            )

    for a, b in product((0, 1), repeat=2):
        for c in (0, 1):
            printed[c] += (
                p_c_a[c, a] * p_c_b[c, b] * p_root[a] * p_root[b]
            )

    assert correct == {0: 0.5, 1: 0.5}
    assert printed == {0: 0.25, 1: 0.25}
    assert abs(sum(correct.values()) - 1.0) < 1e-12
    assert abs(sum(printed.values()) - 1.0) > 1e-12
    print({
        "network": "A,B independent fair roots; C = A XOR B",
        "correct_marginal_using_P_C_given_AB": correct,
        "literal_printed_factorization_using_P_C_given_A_times_P_C_given_B": printed,
        "correct_total_mass": sum(correct.values()),
        "printed_total_mass": sum(printed.values()),
        "scope": "paper-equation counterexample only; implementation behavior unknown",
    })


if __name__ == "__main__":
    main()
