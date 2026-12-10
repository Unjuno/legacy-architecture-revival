"""Preregistered mechanics-only test for conservative lexical fallback."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import json


class Polarity(str, Enum):
    UP = "up"
    DOWN = "down"
    NONMONOTONE = "nonmonotone"


class Result(str, Enum):
    EQUIVALENT = "EQUIVALENT"
    LEFT_ENTAILS_RIGHT = "LEFT_ENTAILS_RIGHT"
    RIGHT_ENTAILS_LEFT = "RIGHT_ENTAILS_LEFT"
    NO_RELATION = "NO_RELATION"
    OOV = "OOV"
    AMBIGUOUS_MULTISENSE = "AMBIGUOUS_MULTISENSE"
    FALLBACK_REQUIRED = "FALLBACK_REQUIRED"
    UNSUPPORTED_NONMONOTONE = "UNSUPPORTED_NONMONOTONE"


RELATIONS = {"EQUIVALENT", "LEFT_ENTAILS_RIGHT", "RIGHT_ENTAILS_LEFT"}


@dataclass(frozen=True)
class Case:
    case_id: str
    evidence: tuple[str, ...]
    polarity: str
    expected: str


# Frozen before executing this audit. Evidence is authored; no lexical resource is queried.
CASES = (
    Case("unique_equivalent_up", ("EQUIVALENT",), "up", "EQUIVALENT"),
    Case("unique_equivalent_down", ("EQUIVALENT",), "down", "EQUIVALENT"),
    Case("left_subset_up", ("LEFT_ENTAILS_RIGHT",), "up", "LEFT_ENTAILS_RIGHT"),
    Case("left_subset_down", ("LEFT_ENTAILS_RIGHT",), "down", "RIGHT_ENTAILS_LEFT"),
    Case("right_subset_up", ("RIGHT_ENTAILS_LEFT",), "up", "RIGHT_ENTAILS_LEFT"),
    Case("right_subset_down", ("RIGHT_ENTAILS_LEFT",), "down", "LEFT_ENTAILS_RIGHT"),
    Case("empty_valid_pair", (), "up", "NO_RELATION"),
    Case("oov", ("OOV",), "up", "OOV"),
    Case("opposing_senses", ("LEFT_ENTAILS_RIGHT", "RIGHT_ENTAILS_LEFT"), "up", "AMBIGUOUS_MULTISENSE"),
    Case("equivalence_and_direction", ("EQUIVALENT", "LEFT_ENTAILS_RIGHT"), "down", "AMBIGUOUS_MULTISENSE"),
    Case("nonmonotone", ("LEFT_ENTAILS_RIGHT",), "nonmonotone", "UNSUPPORTED_NONMONOTONE"),
)


def resolve(evidence, polarity):
    polarity = Polarity(polarity)
    values = tuple(evidence)
    if polarity is Polarity.NONMONOTONE:
        return Result.UNSUPPORTED_NONMONOTONE.value
    if values == ("OOV",):
        return Result.OOV.value
    if any(value not in RELATIONS for value in values):
        raise ValueError("invalid lexical evidence")
    unique = set(values)
    if not unique:
        return Result.NO_RELATION.value
    if len(unique) != 1:
        return Result.AMBIGUOUS_MULTISENSE.value
    relation = next(iter(unique))
    if relation == "EQUIVALENT":
        return Result.EQUIVALENT.value
    if polarity is Polarity.DOWN:
        relation = ("RIGHT_ENTAILS_LEFT" if relation == "LEFT_ENTAILS_RIGHT"
                    else "LEFT_ENTAILS_RIGHT")
    return relation


def main():
    outputs = []
    for case in CASES:
        observed = resolve(case.evidence, case.polarity)
        outputs.append({"case_id": case.case_id, "observed": observed,
                        "expected": case.expected, "pass": observed == case.expected})
    invalid_rejected = False
    try:
        resolve(("FABRICATED_FIVE_LABEL",), "up")
    except ValueError:
        invalid_rejected = True
    status = "PASS_MECHANICS_ONLY" if all(x["pass"] for x in outputs) and invalid_rejected else "FAIL"
    print(json.dumps({"status": status, "case_count": len(outputs),
                      "passed": sum(x["pass"] for x in outputs),
                      "invalid_evidence_rejected": invalid_rejected,
                      "cases": outputs,
                      "scope": "authored evidence contract only; no WordNet reads, data, model, accuracy, or speed claim"},
                     indent=2, sort_keys=True))
    if status != "PASS_MECHANICS_ONLY":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
