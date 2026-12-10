"""Probe a pinned spaCy dependency parser on pre-authored synthetic sentences.

This is an exploratory parser/adapter interface audit. It never reads corpora.
Run with the isolated, hash-verified spaCy/model environment used in the report.
"""

from __future__ import annotations

from dataclasses import asdict
import json

import en_core_web_sm
import spacy

from experiments.natlog_h1.dependency_scope import DepToken, target_polarity


CASES = (
    ("simple_positive", "Dogs bark loudly.", "loudly", "up"),
    ("simple_negation", "Dogs do not bark loudly.", "loudly", "down"),
    ("if_antecedent", "If stocks rise, dogs bark.", "rise", "down"),
    ("if_antecedent_local_negation", "If stocks do not rise, dogs bark.", "rise", "up"),
    ("matrix_negation_not_in_antecedent", "If stocks rise, dogs do not bark.", "rise", "down"),
    ("antecedent_negation_not_on_subject", "If stocks do not rise, dogs bark.", "stock", "down"),
    ("antecedent_negation_not_on_consequent", "If stocks do not rise, dogs bark.", "bark", "up"),
    ("matrix_and_antecedent_negation", "If stocks do not rise, dogs do not bark.", "rise", "up"),
)


def convert(doc):
    rows = []
    for token in doc:
        rows.append(DepToken(
            i=token.i,
            text=token.text,
            lemma=token.lemma_.lower(),
            pos=token.pos_,
            dep="ROOT" if token.dep_ == "ROOT" else token.dep_,
            head=None if token.dep_ == "ROOT" else token.head.i,
        ))
    return tuple(rows)


def run():
    nlp = spacy.load("en_core_web_sm")
    outputs = []
    for name, sentence, target_text, expected in CASES:
        doc = nlp(sentence)
        tokens = convert(doc)
        targets = [t.i for t in doc if t.text.lower() == target_text.lower()]
        if len(targets) != 1:
            actual = {"polarity": "unsupported", "operators": [], "reason": "target_not_unique"}
            tree = [asdict(t) for t in tokens]
        else:
            result = target_polarity(tokens, targets[0])
            actual = {"polarity": result.polarity.value, "operators": list(result.operators),
                      "reason": result.reason}
            tree = [asdict(t) for t in tokens]
        outputs.append({"case": name, "sentence": sentence, "target": target_text,
                        "expected": expected, "actual": actual,
                        "matches_expected": actual["polarity"] == expected,
                        "dependency_tree": tree})
    return {
        "status": "PASS" if all(row["matches_expected"] for row in outputs) else "FAIL",
        "experiment_type": "exploratory_synthetic_parser_adapter_compatibility",
        "parser": "spaCy en_core_web_sm",
        "spacy_version": spacy.__version__,
        "model_version": en_core_web_sm.__version__,
        "case_count": len(outputs),
        "matched_count": sum(row["matches_expected"] for row in outputs),
        "cases": outputs,
        "limitations": [
            "all sentences and expected polarities are hand-authored synthetic fixtures",
            "this does not validate linguistic accuracy, corpus coverage, benchmark quality, or NatLog historical fidelity",
            "no FraCaS, WHiC, WordNet database, external model API, or paid resource was accessed",
            "runtime values are not measured by this command",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
