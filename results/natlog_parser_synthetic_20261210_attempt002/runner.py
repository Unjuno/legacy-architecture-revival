"""Run the preregistered attempt002 synthetic parser/adapter compatibility probe."""

from __future__ import annotations

from dataclasses import asdict
import json

import en_core_web_sm
import spacy

from experiments.natlog_h1.dependency_scope import DepToken, target_polarity


# Frozen by research/NATLOG_PARSER_SYNTHETIC_VALIDATION_PLAN_20261210.md and
# amendment001, committed before this runner was written and before execution.
CASES = (
    ("S1", "A dog barks loudly.", "loudly", "ADV", "advmod", "up"),
    ("S2", "A dog does not bark loudly.", "loudly", "ADV", "advmod", "down"),
    ("S3", "If stocks rise, a dog barks.", "rise", "VERB", "advcl", "down"),
    ("S4", "If stocks do not rise, a dog barks.", "rise", "VERB", "advcl", "up"),
    ("S5", "If stocks rise, a dog does not bark.", "rise", "VERB", "advcl", "down"),
    ("S6", "If stocks do not rise, a dog barks.", "stocks", "NOUN", "nsubj", "down"),
    ("S7", "If stocks do not rise, a dog barks.", "barks", "VERB", "ROOT", "up"),
    ("S8", "If stocks do not rise, a dog does not bark.", "rise", "VERB", "advcl", "up"),
    ("S9", "If stocks do not rise, a dog does not bark.", "bark", "VERB", "ROOT", "down"),
    ("S10", "If every stock rises, a dog barks.", "stock", "NOUN", "nsubj", "up"),
    ("S11", "Dogs chase some cats.", "cats", "NOUN", "obj", "unsupported"),
)


def convert(doc):
    return tuple(
        DepToken(
            i=token.i,
            text=token.text,
            lemma=token.lemma_.lower(),
            pos=token.pos_,
            dep=token.dep_,
            head=None if token.dep_ == "ROOT" else token.head.i,
        )
        for token in doc
    )


def run():
    nlp = spacy.load("en_core_web_sm")
    rows = []
    for case_id, sentence, target, expected_pos, expected_dep, expected_polarity in CASES:
        doc = nlp(sentence)
        tokens = convert(doc)
        matches = [token for token in doc if token.text == target]
        if len(matches) != 1:
            observed_pos, observed_dep = None, None
            result = {"polarity": "unsupported", "operators": [], "reason": "target_not_unique"}
        else:
            target_token = matches[0]
            observed_pos, observed_dep = target_token.pos_, target_token.dep_
            polarity = target_polarity(tokens, target_token.i)
            result = {"polarity": polarity.polarity.value, "operators": list(polarity.operators),
                      "reason": polarity.reason}
        pos_match = observed_pos == expected_pos
        dep_match = observed_dep == expected_dep
        polarity_match = result["polarity"] == expected_polarity
        rows.append({
            "case_id": case_id,
            "sentence": sentence,
            "target_surface": target,
            "expected": {"pos": expected_pos, "dep": expected_dep, "polarity": expected_polarity},
            "observed": {"pos": observed_pos, "dep": observed_dep, **result},
            "target_count": len(matches),
            "pos_match": pos_match,
            "dep_match": dep_match,
            "polarity_match": polarity_match,
            "matches_all_registered_fields": len(matches) == 1 and pos_match and dep_match and polarity_match,
            "dependency_tree": [asdict(token) for token in tokens],
        })
    matched = sum(row["matches_all_registered_fields"] for row in rows)
    return {
        "status": "PASS_SYNTHETIC_INTERFACE_ONLY" if matched == len(rows) else "FAIL",
        "experiment_type": "predeclared_exploratory_synthetic_parser_adapter_compatibility",
        "plan": "research/NATLOG_PARSER_SYNTHETIC_VALIDATION_PLAN_20261210.md",
        "amendment": "research/NATLOG_PARSER_SYNTHETIC_VALIDATION_AMENDMENT_001_20261210.md",
        "parser": "spaCy en_core_web_sm",
        "spacy_version": spacy.__version__,
        "model_version": en_core_web_sm.__version__,
        "case_count": len(rows),
        "matched_count": matched,
        "cases": rows,
        "limitations": [
            "all cases are authored synthetic sentences and are not sampled from a corpus",
            "no independent linguistic annotator or phrase-structure parser was used",
            "this checks only parser output compatibility with a narrow hand-built polarity adapter",
            "no FraCaS, WHiC, WordNet database, external model API, or paid resource was accessed",
            "this is not a full NatLog route, corpus accuracy, H1, H2, H3, or historical-cause result",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
