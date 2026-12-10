"""Run attempt003 under the preregistered single-label normalization."""

from __future__ import annotations

from dataclasses import asdict
import json

import en_core_web_sm
import spacy

from experiments.natlog_h1.dependency_label_mapping import canonicalize_spacy_dependency_label
from experiments.natlog_h1.dependency_scope import DepToken, target_polarity


# Cases are frozen in the plan and amendments committed before this run.
CASES = (
    ("S1", "A dog barks loudly.", "loudly", "ADV", "advmod", "advmod", "up"),
    ("S2", "A dog does not bark loudly.", "loudly", "ADV", "advmod", "advmod", "down"),
    ("S3", "If stocks rise, a dog barks.", "rise", "VERB", "advcl", "advcl", "down"),
    ("S4", "If stocks do not rise, a dog barks.", "rise", "VERB", "advcl", "advcl", "up"),
    ("S5", "If stocks rise, a dog does not bark.", "rise", "VERB", "advcl", "advcl", "down"),
    ("S6", "If stocks do not rise, a dog barks.", "stocks", "NOUN", "nsubj", "nsubj", "down"),
    ("S7", "If stocks do not rise, a dog barks.", "barks", "VERB", "ROOT", "ROOT", "up"),
    ("S8", "If stocks do not rise, a dog does not bark.", "rise", "VERB", "advcl", "advcl", "up"),
    ("S9", "If stocks do not rise, a dog does not bark.", "bark", "VERB", "ROOT", "ROOT", "down"),
    ("S10", "If every stock rises, a dog barks.", "stock", "NOUN", "nsubj", "nsubj", "up"),
    # Attempt003 amendment: retain raw spaCy `dobj`, normalize internal label to `obj`.
    ("S11", "Dogs chase some cats.", "cats", "NOUN", "dobj", "obj", "unsupported"),
)


def convert(doc):
    raw_tokens = []
    adapter_tokens = []
    for token in doc:
        raw_dep = token.dep_
        adapter_dep = canonicalize_spacy_dependency_label(raw_dep)
        raw_tokens.append({"i": token.i, "text": token.text, "lemma": token.lemma_.lower(),
                           "pos": token.pos_, "raw_dep": raw_dep, "adapter_dep": adapter_dep,
                           "head": None if raw_dep == "ROOT" else token.head.i})
        adapter_tokens.append(DepToken(
            i=token.i,
            text=token.text,
            lemma=token.lemma_.lower(),
            pos=token.pos_,
            dep=adapter_dep,
            head=None if raw_dep == "ROOT" else token.head.i,
        ))
    return tuple(adapter_tokens), raw_tokens


def run():
    nlp = spacy.load("en_core_web_sm")
    rows = []
    for (case_id, sentence, target, expected_pos, expected_raw_dep,
         expected_adapter_dep, expected_polarity) in CASES:
        doc = nlp(sentence)
        tokens, raw_tree = convert(doc)
        matches = [token for token in doc if token.text == target]
        if len(matches) != 1:
            observed = {"pos": None, "raw_dep": None, "adapter_dep": None,
                        "polarity": "unsupported", "operators": [], "reason": "target_not_unique"}
        else:
            target_token = matches[0]
            adapter_result = target_polarity(tokens, target_token.i)
            observed = {
                "pos": target_token.pos_,
                "raw_dep": target_token.dep_,
                "adapter_dep": canonicalize_spacy_dependency_label(target_token.dep_),
                "polarity": adapter_result.polarity.value,
                "operators": list(adapter_result.operators),
                "reason": adapter_result.reason,
            }
        expected = {"pos": expected_pos, "raw_dep": expected_raw_dep,
                    "adapter_dep": expected_adapter_dep, "polarity": expected_polarity}
        field_matches = {key: observed.get(key) == value for key, value in expected.items()}
        rows.append({
            "case_id": case_id,
            "sentence": sentence,
            "target_surface": target,
            "target_count": len(matches),
            "expected": expected,
            "observed": observed,
            "field_matches": field_matches,
            "matches_all_registered_fields": len(matches) == 1 and all(field_matches.values()),
            "dependency_tree": raw_tree,
        })
    matched = sum(row["matches_all_registered_fields"] for row in rows)
    return {
        "status": "PASS_SYNTHETIC_INTERFACE_ONLY" if matched == len(rows) else "FAIL",
        "experiment_type": "predeclared_exploratory_synthetic_parser_adapter_compatibility",
        "plan": "research/NATLOG_PARSER_SYNTHETIC_VALIDATION_PLAN_20261210.md",
        "plan_amendments": [
            "research/NATLOG_PARSER_SYNTHETIC_VALIDATION_AMENDMENT_001_20261210.md",
            "research/NATLOG_PARSER_LABEL_NORMALIZATION_AMENDMENT_001_20261210.md",
        ],
        "parser": "spaCy en_core_web_sm",
        "spacy_version": spacy.__version__,
        "model_version": en_core_web_sm.__version__,
        "case_count": len(rows),
        "matched_count": matched,
        "cases": rows,
        "limitations": [
            "all cases are authored synthetic sentences and are not sampled from a corpus",
            "only exact raw dependency label dobj is mapped to internal obj; raw labels remain recorded",
            "no independent linguistic annotator or phrase-structure parser was used",
            "no FraCaS, WHiC, WordNet database, external model API, or paid resource was accessed",
            "this is not a full NatLog route, corpus accuracy, H1, H2, H3, or historical-cause result",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
