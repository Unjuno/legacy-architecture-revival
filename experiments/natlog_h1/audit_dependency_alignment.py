"""Run data-free dependency-scope and token-alignment mechanics fixtures."""

from dataclasses import asdict
from itertools import product
import json

from .dependency_scope import DepToken, Polarity, compose_polarities, target_polarity
from .dependency_label_mapping import canonicalize_spacy_dependency_label
from .token_alignment import align


def dep(i, text, lemma, pos, rel, head):
    return DepToken(i, text, lemma, pos, rel, head)


def audit_polarity_composition(max_length=6):
    """Exhaustively compare signed Boolean-function composition to parity."""
    rows = []
    alphabet = (Polarity.UP, Polarity.DOWN)
    for length in range(max_length + 1):
        for signs in product(alphabet, repeat=length):
            # Independent order-theoretic oracle: strictly monotone maps are
            # identity; strictly antitone maps are Boolean complement.
            image_false, image_true = False, True
            for sign in signs:
                if sign == Polarity.DOWN:
                    image_false, image_true = not image_false, not image_true
            observed = Polarity.UP if image_false < image_true else Polarity.DOWN
            expected = Polarity.UP if sum(s == Polarity.DOWN for s in signs) % 2 == 0 else Polarity.DOWN
            actual = compose_polarities(signs)
            assert observed == expected == actual, (signs, observed, expected, actual)
            rows.append({"input_signs": [s.value for s in signs], "oracle": observed.value,
                         "adapter": actual.value, "matches": True})
    return {"status": "PASS_BOOLEAN_FUNCTION_COMPOSITION", "max_chain_length": max_length,
            "chains_checked": len(rows), "rows": rows}


def audit_dependency_label_normalization():
    cases = [
        ("dobj", "obj"),
        ("obj", "obj"),
        ("nsubj", "nsubj"),
        ("advcl", "advcl"),
        ("ROOT", "ROOT"),
    ]
    rows = []
    for source, expected in cases:
        actual = canonicalize_spacy_dependency_label(source)
        assert actual == expected, (source, actual, expected)
        rows.append({"raw_label": source, "expected_internal_label": expected,
                     "actual_internal_label": actual, "matches": True})
    return {"status": "PASS_NARROW_DEPENDENCY_LABEL_MAPPING", "cases_checked": len(rows), "rows": rows}


FIXTURES = {
    "every_restrictor_down": ([
        dep(0, "every", "every", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
    ], 1, Polarity.DOWN),
    "every_scope_up": ([
        dep(0, "every", "every", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
        dep(3, "loudly", "loudly", "ADV", "advmod", 2),
    ], 3, Polarity.UP),
    "some_restrictor_up": ([
        dep(0, "some", "some", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
    ], 1, Polarity.UP),
    "object_quantifier_rejected": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 4),
        dep(1, "chase", "chase", "VERB", "ROOT", None),
        dep(2, "some", "some", "DET", "det", 3),
        dep(3, "cats", "cat", "NOUN", "obj", 1),
        dep(4, "often", "often", "ADV", "advmod", 1),
    ], 3, Polarity.UNSUPPORTED),
    "unrelated_object_quantifier_does_not_block_subject_target": ([
        dep(0, "every", "every", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
        dep(3, "some", "some", "DET", "det", 4),
        dep(4, "cat", "cat", "NOUN", "obj", 2),
    ], 1, Polarity.DOWN),
    "unknown_object_determiner_rejected": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 2),
        dep(1, "chase", "chase", "VERB", "ROOT", None),
        dep(2, "the", "the", "DET", "det", 3),
        dep(3, "cats", "cat", "NOUN", "obj", 1),
    ], 3, Polarity.UNSUPPORTED),
    "functional_target_rejected": ([
        dep(0, "every", "every", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
    ], 0, Polarity.UNSUPPORTED),
    "orphan_target_rejected": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 1),
        dep(1, "bark", "bark", "VERB", "ROOT", None),
        dep(2, "cats", "cat", "NOUN", "obj", 3),
        dep(3, "orphan", "orphan", "NOUN", "dep", 2),
    ], 3, Polarity.UNSUPPORTED),
    "multiple_roots_rejected": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 1),
        dep(1, "bark", "bark", "VERB", "ROOT", None),
        dep(2, "cats", "cat", "NOUN", "ROOT", None),
    ], 2, Polarity.UNSUPPORTED),
    "no_scope_down": ([
        dep(0, "no", "no", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
        dep(3, "loudly", "loudly", "ADV", "advmod", 2),
    ], 3, Polarity.DOWN),
    "few_restrictor_down_under_fixed_count_formalization": ([
        dep(0, "few", "few", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
    ], 1, Polarity.DOWN),
    "few_scope_down_under_fixed_count_formalization": ([
        dep(0, "few", "few", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
        dep(3, "loudly", "loudly", "ADV", "advmod", 2),
    ], 3, Polarity.DOWN),
    "most_restrictor_nonmonotone": ([
        dep(0, "most", "most", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
    ], 1, Polarity.NONMONOTONE),
    "most_scope_up": ([
        dep(0, "most", "most", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
        dep(3, "loudly", "loudly", "ADV", "advmod", 2),
    ], 3, Polarity.UP),
    "negated_predicate_down": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 3),
        dep(1, "did", "do", "AUX", "aux", 3),
        dep(2, "not", "not", "PART", "neg", 3),
        dep(3, "bark", "bark", "VERB", "ROOT", None),
        dep(4, "loudly", "loudly", "ADV", "advmod", 3),
    ], 4, Polarity.DOWN),
    "negation_does_not_scope_subject": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 3),
        dep(1, "did", "do", "AUX", "aux", 3),
        dep(2, "not", "not", "PART", "neg", 3),
        dep(3, "bark", "bark", "VERB", "ROOT", None),
    ], 0, Polarity.UP),
    "if_antecedent_down": ([
        dep(0, "if", "if", "SCONJ", "mark", 3),
        dep(1, "stocks", "stock", "NOUN", "nsubj", 3),
        dep(2, "prices", "price", "NOUN", "dobj", 3),
        dep(3, "rise", "rise", "VERB", "advcl", 6),
        dep(4, "we", "we", "PRON", "nsubj", 6),
        dep(5, "often", "often", "ADV", "advmod", 6),
        dep(6, "win", "win", "VERB", "ROOT", None),
    ], 1, Polarity.DOWN),
    "if_consequent_up": ([
        dep(0, "if", "if", "SCONJ", "mark", 3),
        dep(1, "stocks", "stock", "NOUN", "nsubj", 3),
        dep(2, "prices", "price", "NOUN", "dobj", 3),
        dep(3, "rise", "rise", "VERB", "advcl", 6),
        dep(4, "we", "we", "PRON", "nsubj", 6),
        dep(5, "often", "often", "ADV", "advmod", 6),
        dep(6, "win", "win", "VERB", "ROOT", None),
    ], 5, Polarity.UP),
    "matrix_negation_does_not_scope_if_antecedent": ([
        dep(0, "if", "if", "SCONJ", "mark", 2),
        dep(1, "stocks", "stock", "NOUN", "nsubj", 3),
        dep(2, "rise", "rise", "VERB", "advcl", 6),
        dep(3, "dogs", "dog", "NOUN", "nsubj", 6),
        dep(4, "did", "do", "AUX", "aux", 6),
        dep(5, "not", "not", "PART", "neg", 6),
        dep(6, "bark", "bark", "VERB", "ROOT", None),
    ], 2, Polarity.DOWN),
    "if_antecedent_negation_composes_with_conditional": ([
        dep(0, "if", "if", "SCONJ", "mark", 4),
        dep(1, "stocks", "stock", "NOUN", "nsubj", 4),
        dep(2, "do", "do", "AUX", "aux", 4),
        dep(3, "not", "not", "PART", "neg", 4),
        dep(4, "rise", "rise", "VERB", "advcl", 6),
        dep(5, "dogs", "dog", "NOUN", "nsubj", 6),
        dep(6, "bark", "bark", "VERB", "ROOT", None),
    ], 4, Polarity.UP),
    "antecedent_negation_does_not_scope_subject": ([
        dep(0, "if", "if", "SCONJ", "mark", 4),
        dep(1, "stocks", "stock", "NOUN", "nsubj", 4),
        dep(2, "do", "do", "AUX", "aux", 4),
        dep(3, "not", "not", "PART", "neg", 4),
        dep(4, "rise", "rise", "VERB", "advcl", 6),
        dep(5, "dogs", "dog", "NOUN", "nsubj", 6),
        dep(6, "bark", "bark", "VERB", "ROOT", None),
    ], 1, Polarity.DOWN),
    "antecedent_negation_does_not_scope_consequent": ([
        dep(0, "if", "if", "SCONJ", "mark", 4),
        dep(1, "stocks", "stock", "NOUN", "nsubj", 4),
        dep(2, "do", "do", "AUX", "aux", 4),
        dep(3, "not", "not", "PART", "neg", 4),
        dep(4, "rise", "rise", "VERB", "advcl", 6),
        dep(5, "dogs", "dog", "NOUN", "nsubj", 6),
        dep(6, "bark", "bark", "VERB", "ROOT", None),
    ], 6, Polarity.UP),
    "clause_local_negations_compose_in_antecedent_only": ([
        dep(0, "If", "if", "SCONJ", "mark", 4),
        dep(1, "stocks", "stock", "NOUN", "nsubj", 4),
        dep(2, "do", "do", "AUX", "aux", 4),
        dep(3, "not", "not", "PART", "neg", 4),
        dep(4, "rise", "rise", "VERB", "advcl", 10),
        dep(5, ",", ",", "PUNCT", "punct", 4),
        dep(6, "a", "a", "DET", "det", 7),
        dep(7, "dog", "dog", "NOUN", "nsubj", 10),
        dep(8, "does", "do", "AUX", "aux", 10),
        dep(9, "not", "not", "PART", "neg", 10),
        dep(10, "bark", "bark", "VERB", "ROOT", None),
    ], 4, Polarity.UP),
    "clause_local_negations_compose_in_consequent_only": ([
        dep(0, "If", "if", "SCONJ", "mark", 4),
        dep(1, "stocks", "stock", "NOUN", "nsubj", 4),
        dep(2, "do", "do", "AUX", "aux", 4),
        dep(3, "not", "not", "PART", "neg", 4),
        dep(4, "rise", "rise", "VERB", "advcl", 10),
        dep(5, ",", ",", "PUNCT", "punct", 4),
        dep(6, "a", "a", "DET", "det", 7),
        dep(7, "dog", "dog", "NOUN", "nsubj", 10),
        dep(8, "does", "do", "AUX", "aux", 10),
        dep(9, "not", "not", "PART", "neg", 10),
        dep(10, "bark", "bark", "VERB", "ROOT", None),
    ], 10, Polarity.DOWN),
    "when_clause_rejected": ([
        dep(0, "when", "when", "SCONJ", "mark", 3),
        dep(1, "stocks", "stock", "NOUN", "nsubj", 3),
        dep(2, "rise", "rise", "VERB", "ROOT", None),
        dep(3, "fall", "fall", "VERB", "advcl", 2),
    ], 1, Polarity.UNSUPPORTED),
    "coordination_rejected": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 1),
        dep(1, "bark", "bark", "VERB", "ROOT", None),
        dep(2, "and", "and", "CCONJ", "cc", 1),
        dep(3, "cats", "cat", "NOUN", "nsubj", 4),
        dep(4, "sleep", "sleep", "VERB", "conj", 1),
    ], 3, Polarity.UNSUPPORTED),
    "misattached_negation_rejected": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 2),
        dep(1, "not", "not", "PART", "advmod", 2),
        dep(2, "bark", "bark", "VERB", "ROOT", None),
    ], 0, Polarity.UNSUPPORTED),
    "never_operator_rejected": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 2),
        dep(1, "never", "never", "ADV", "advmod", 2),
        dep(2, "bark", "bark", "VERB", "ROOT", None),
    ], 0, Polarity.UNSUPPORTED),
    "only_operator_rejected": ([
        dep(0, "only", "only", "ADV", "advmod", 2),
        dep(1, "dogs", "dog", "NOUN", "nsubj", 2),
        dep(2, "bark", "bark", "VERB", "ROOT", None),
    ], 1, Polarity.UNSUPPORTED),
    "misattached_if_rejected": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 1),
        dep(1, "bark", "bark", "VERB", "ROOT", None),
        dep(2, "if", "if", "SCONJ", "advmod", 1),
    ], 1, Polarity.UNSUPPORTED),
    "embedded_clause_rejected": ([
        dep(0, "dogs", "dog", "NOUN", "nsubj", 1),
        dep(1, "know", "know", "VERB", "ROOT", None),
        dep(2, "cats", "cat", "NOUN", "nsubj", 3),
        dep(3, "sleep", "sleep", "VERB", "ccomp", 1),
    ], 2, Polarity.UNSUPPORTED),
    "unknown_subject_determiner_rejected": ([
        dep(0, "the", "the", "DET", "det", 1),
        dep(1, "dog", "dog", "NOUN", "nsubj", 2),
        dep(2, "barks", "bark", "VERB", "ROOT", None),
    ], 1, Polarity.UNSUPPORTED),
    "superlative_rejected_as_nonmonotone": ([
        dep(0, "prettiest", "pretty", "JJS", "amod", 1),
        dep(1, "butterfly", "butterfly", "NOUN", "nsubj", 2),
        dep(2, "flies", "fly", "VERB", "ROOT", None),
    ], 1, Polarity.NONMONOTONE),
    "unimplemented_without_rejected": ([
        dep(0, "birds", "bird", "NOUN", "nsubj", 2),
        dep(1, "without", "without", "ADP", "prep", 2),
        dep(2, "wings", "wing", "VERB", "ROOT", None),
    ], 0, Polarity.UNSUPPORTED),
}


def audit():
    composition = audit_polarity_composition()
    dependency_labels = audit_dependency_label_normalization()
    scope_rows = []
    for name, (tokens, target_i, expected) in FIXTURES.items():
        actual = target_polarity(tokens, target_i)
        assert actual.polarity == expected, (name, actual, expected)
        scope_rows.append({"fixture": name, "expected": expected.value, "actual": actual.polarity.value,
                           "operators": list(actual.operators), "reason": actual.reason})

    alignment_cases = [
        ("every dog barks".split(), "every animal barks".split(), ["KEEP", "SUB", "KEEP"]),
        ("dog barks".split(), "dog often barks".split(), ["KEEP", "INSERT", "KEEP"]),
        ("the dog barks".split(), "dog barks".split(), ["DELETE", "KEEP", "KEEP"]),
        (["a", "a"], ["a"], None),
    ]
    align_rows = []
    for premise, hypothesis, expected_ops in alignment_cases:
        distance, path = align(premise, hypothesis)
        ops = [e.op for e in path]
        if expected_ops is not None:
            assert ops == expected_ops, (premise, hypothesis, ops, expected_ops)
        distance2, path2 = align(premise, hypothesis)
        assert (distance, path) == (distance2, path2)
        align_rows.append({"premise": premise, "hypothesis": hypothesis, "cost": distance,
                           "operations": [asdict(e) for e in path]})
    return {
        "status": "PASS_FAIL_CLOSED_SCOPE_FIXTURES_WITH_PROJECT_FEW_SIGNATURE",
        "scope_fixtures": len(scope_rows),
        "alignment_fixtures": len(align_rows),
        "polarity_composition": composition,
        "dependency_label_normalization": dependency_labels,
        "scope": scope_rows,
        "alignment": align_rows,
        "limitations": [
            "dependency structures are hand-authored and are not outputs of the pinned spaCy model",
            "only subject determiners, one root clause, at most one local negation on each of the root and recognized if-antecedent predicates, and if-antecedent scope are implemented; duplicate negations on one clause and other nested scopes fail closed",
            "object-quantified targets, unknown determiners, unless, without/except, restrictive verbs, and other unsupported constructions fail closed; unrelated object quantifiers are ignored only for a target inside the subject NP",
            "token-level Levenshtein alignment omits NatLog's parse-constituent span costs and has no semantic alignment oracle",
            "no FraCaS/WHiC rows, parser weights or model outputs accessed",
            "an independent audit found that the earlier version could default an orphan target to UP; root connectivity is now validated and orphan/multiple-root fixtures reject",
            "the adapter accepts only content-word targets and rejects unknown determiners, malformed negation, malformed or non-if clause markers, coordination and embedded clauses",
            "few's subject-restrictor polarity depends on its project formalization; its existing fixtures exercise only the fixed-count rule and are not evidence about contextual English FEW",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
