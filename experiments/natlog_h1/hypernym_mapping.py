"""Map directional lexical-subset evidence through NatLog monotonicity.

This is a data-free semantic interface fixture. It does not parse text or infer
WHiC labels; it checks only the mathematical relation direction required when
one content word is substituted in a registered upward/downward context.
"""

from enum import Enum
from itertools import combinations
import json

from .five_relation_audit import Relation


class Polarity(str, Enum):
    UP = "up"
    DOWN = "down"
    NONMONOTONE = "nonmonotone"


class LexicalRelation(str, Enum):
    PREMISE_ENTAILS_HYPOTHESIS = "premise_concept_subset_hypothesis_concept"
    HYPOTHESIS_ENTAILS_PREMISE = "hypothesis_concept_subset_premise_concept"
    EQUIVALENT = "equivalent"
    NO_HYPERNYM_RELATION = "no_hypernym_relation"


def lexical_relation(premise_extension, hypothesis_extension):
    p, h = frozenset(premise_extension), frozenset(hypothesis_extension)
    if not p or not h:
        raise ValueError("fixture requires nonempty lexical extensions")
    if p == h:
        return LexicalRelation.EQUIVALENT
    if p < h:
        return LexicalRelation.PREMISE_ENTAILS_HYPOTHESIS
    if h < p:
        return LexicalRelation.HYPOTHESIS_ENTAILS_PREMISE
    return LexicalRelation.NO_HYPERNYM_RELATION


def natlog_edit_relation(lexical, polarity):
    """Return a supported NatLog sentence relation or require fallback.

    A narrower premise concept entails a broader hypothesis concept in an
    upward context (`@`) and reverses in a downward context (`A`). Equality is
    invariant. A nonmonotone context or non-hypernym pair is not guessed.
    """
    lexical, polarity = LexicalRelation(lexical), Polarity(polarity)
    if polarity == Polarity.NONMONOTONE:
        return "UNSUPPORTED_NONMONOTONE_REQUIRES_STATIC_ROUTE"
    if lexical == LexicalRelation.EQUIVALENT:
        return Relation.EQUIVALENT.value
    if lexical == LexicalRelation.NO_HYPERNYM_RELATION:
        return "STATIC_FALLBACK_REQUIRED"
    premise_subset = lexical == LexicalRelation.PREMISE_ENTAILS_HYPOTHESIS
    if polarity == Polarity.DOWN:
        premise_subset = not premise_subset
    return Relation.FORWARD.value if premise_subset else Relation.REVERSE.value


def audit():
    universe = frozenset(range(3))
    subsets = [frozenset(c) for n in range(1, 3) for c in combinations(universe, n)]
    checked = 0
    cases = []
    for p in subsets:
        for h in subsets:
            lr = lexical_relation(p, h)
            for polarity in (Polarity.UP, Polarity.DOWN):
                actual = natlog_edit_relation(lr, polarity)
                up_p, up_h = p, h
                down_p, down_h = universe - p, universe - h
                if lr == LexicalRelation.EQUIVALENT:
                    expected_up = expected_down = Relation.EQUIVALENT.value
                elif lr == LexicalRelation.NO_HYPERNYM_RELATION:
                    expected_up = expected_down = "STATIC_FALLBACK_REQUIRED"
                elif polarity == Polarity.UP:
                    expected_up = Relation.FORWARD.value if up_p < up_h else Relation.REVERSE.value
                    expected_down = Relation.FORWARD.value if down_p < down_h else Relation.REVERSE.value
                    expected = expected_up
                else:
                    expected = Relation.FORWARD.value if down_p < down_h else Relation.REVERSE.value
                if lr == LexicalRelation.EQUIVALENT:
                    expected = expected_up if polarity == Polarity.UP else expected_down
                elif lr == LexicalRelation.NO_HYPERNYM_RELATION:
                    expected = "STATIC_FALLBACK_REQUIRED"
                assert actual == expected, (p, h, polarity, actual, expected)
                cases.append({"lexical_relation": lr.value, "polarity": polarity.value, "natlog": actual})
                checked += 1
    assert natlog_edit_relation(LexicalRelation.PREMISE_ENTAILS_HYPOTHESIS, Polarity.UP) == "@"
    assert natlog_edit_relation(LexicalRelation.PREMISE_ENTAILS_HYPOTHESIS, Polarity.DOWN) == "A"
    assert natlog_edit_relation(LexicalRelation.HYPOTHESIS_ENTAILS_PREMISE, Polarity.UP) == "A"
    assert natlog_edit_relation(LexicalRelation.HYPOTHESIS_ENTAILS_PREMISE, Polarity.DOWN) == "@"
    assert natlog_edit_relation(LexicalRelation.EQUIVALENT, Polarity.UP) == "="
    assert natlog_edit_relation(LexicalRelation.NO_HYPERNYM_RELATION, Polarity.UP) == "STATIC_FALLBACK_REQUIRED"
    assert natlog_edit_relation(LexicalRelation.EQUIVALENT, Polarity.NONMONOTONE).startswith("UNSUPPORTED")
    return {
        "status": "PASS_DATA_FREE_HYPERNYM_POLARITY_MAPPING",
        "method": "exhaustive nonempty proper predicate extension pairs over a three-element universe",
        "cases_checked": checked,
        "positive_direction_map": {
            "premise_concept_subset_hypothesis_concept": {"up": "@", "down": "A"},
            "hypothesis_concept_subset_premise_concept": {"up": "A", "down": "@"},
            "equivalent": {"up": "=", "down": "="},
        },
        "no_hypernym_prediction": "STATIC_FALLBACK_REQUIRED",
        "nonmonotone_context": "UNSUPPORTED",
        "cases": cases,
        "limitations": [
            "validates the set-inclusion and polarity mapping only; it does not validate WHiC classifier calibration or transfer",
            "does not implement parser/alignment, edit search, composition, or FraCaS answer mapping",
            "all non-hypernym and nonmonotone edits require a separately frozen static route or must be rejected",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
