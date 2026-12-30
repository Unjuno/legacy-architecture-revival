"""Run the predeclared two-case synthetic NatLog end-to-end wiring check."""

from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
import time

import en_core_web_sm
import spacy

from experiments.natlog_h1.dependency_label_mapping import canonicalize_spacy_dependency_label
from experiments.natlog_h1.dependency_scope import DepToken, target_polarity
from experiments.natlog_h1.five_relation_audit import Relation
from experiments.natlog_h1.hypernym_mapping import LexicalRelation, lexical_relation, natlog_edit_relation
from experiments.natlog_h1.token_alignment import align


CASES = (
    {
        "case_id": "U1",
        "premise": "Some dog barks.",
        "hypothesis": "Some animal barks.",
        "premise_target": "dog",
        "hypothesis_target": "animal",
        "premise_extension": ["d1"],
        "hypothesis_extension": ["d1", "d2"],
        "expected": {"polarity": "up", "relation": "@", "answer": "YES"},
    },
    {
        "case_id": "D1",
        "premise": "Every dog barks.",
        "hypothesis": "Every animal barks.",
        "premise_target": "dog",
        "hypothesis_target": "animal",
        "premise_extension": ["d1"],
        "hypothesis_extension": ["d1", "d2"],
        "expected": {"polarity": "down", "relation": "A", "answer": "NO"},
    },
)

ANSWER_BY_RELATION = {
    "@": "YES",
    "=": "YES",
    "A": "NO",
    "|": "NO",
    "#": "UNKNOWN",
}


def _convert_doc(doc):
    adapter_tokens = []
    raw_tokens = []
    for token in doc:
        raw_dep = token.dep_
        internal_dep = canonicalize_spacy_dependency_label(raw_dep)
        adapter_tokens.append(DepToken(
            i=token.i,
            text=token.text,
            lemma=token.lemma_.lower(),
            pos=token.pos_,
            dep=internal_dep,
            head=None if raw_dep == "ROOT" else token.head.i,
        ))
        raw_tokens.append({
            "i": token.i,
            "text": token.text,
            "lemma": token.lemma_.lower(),
            "pos": token.pos_,
            "raw_dep": raw_dep,
            "adapter_dep": internal_dep,
            "head": None if raw_dep == "ROOT" else token.head.i,
        })
    return tuple(adapter_tokens), raw_tokens


def _target_index(doc, surface):
    matches = [token.i for token in doc if token.text == surface]
    return matches[0] if len(matches) == 1 else None


def _compose(labels, table):
    if not labels:
        return Relation.EQUIVALENT.value
    result = labels[0]
    for label in labels[1:]:
        result = table[f"{result}|{label}"]
    return result


def execute_case(nlp, table, case):
    stages = {}
    case_start = time.perf_counter()

    start = time.perf_counter()
    premise_doc = nlp(case["premise"])
    hypothesis_doc = nlp(case["hypothesis"])
    premise_tokens, premise_tree = _convert_doc(premise_doc)
    hypothesis_tokens, hypothesis_tree = _convert_doc(hypothesis_doc)
    stages["tokenize_parse_and_label_normalization_seconds"] = time.perf_counter() - start

    premise_target = _target_index(premise_doc, case["premise_target"])
    hypothesis_target = _target_index(hypothesis_doc, case["hypothesis_target"])
    if premise_target is None or hypothesis_target is None:
        return {"case_id": case["case_id"], "status": "UNSUPPORTED_TARGET_NOT_UNIQUE",
                "expected": case["expected"], "stages": stages,
                "premise_tree": premise_tree, "hypothesis_tree": hypothesis_tree}

    start = time.perf_counter()
    polarity_result = target_polarity(premise_tokens, premise_target)
    stages["premise_scope_seconds"] = time.perf_counter() - start

    start = time.perf_counter()
    distance, path = align(
        [token.lemma_ for token in premise_doc],
        [token.lemma_ for token in hypothesis_doc],
    )
    path_rows = [asdict(edit) for edit in path]
    substitutions = [edit for edit in path if edit.op != "KEEP"]
    start_i = _target_index(premise_doc, case["premise_target"])
    stop_i = _target_index(hypothesis_doc, case["hypothesis_target"])
    aligned_one_target = (
        len(substitutions) == 1
        and substitutions[0].op == "SUB"
        and substitutions[0].premise_i == start_i
        and substitutions[0].hypothesis_i == stop_i
    )
    stages["token_alignment_seconds"] = time.perf_counter() - start

    if polarity_result.polarity.value not in {"up", "down"}:
        return {"case_id": case["case_id"], "status": "UNSUPPORTED_POLARITY",
                "polarity": polarity_result.polarity.value, "expected": case["expected"],
                "stages": stages, "alignment_distance": distance, "alignment": path_rows,
                "premise_tree": premise_tree, "hypothesis_tree": hypothesis_tree}
    if not aligned_one_target:
        return {"case_id": case["case_id"], "status": "UNSUPPORTED_ALIGNMENT_SHAPE",
                "polarity": polarity_result.polarity.value, "expected": case["expected"],
                "stages": stages, "alignment_distance": distance, "alignment": path_rows,
                "premise_tree": premise_tree, "hypothesis_tree": hypothesis_tree}

    start = time.perf_counter()
    lexical = lexical_relation(case["premise_extension"], case["hypothesis_extension"])
    edit_relation = natlog_edit_relation(lexical, polarity_result.polarity.value)
    stages["synthetic_lexical_relation_and_polarity_map_seconds"] = time.perf_counter() - start
    if edit_relation not in {relation.value for relation in Relation}:
        return {"case_id": case["case_id"], "status": "UNSUPPORTED_LEXICAL_RELATION",
                "polarity": polarity_result.polarity.value, "lexical_relation": lexical.value,
                "edit_relation": edit_relation, "expected": case["expected"], "stages": stages,
                "alignment_distance": distance, "alignment": path_rows,
                "premise_tree": premise_tree, "hypothesis_tree": hypothesis_tree}

    start = time.perf_counter()
    relation_labels = [
        "=" if edit.op == "KEEP" else edit_relation
        for edit in path
    ]
    composed_relation = _compose(relation_labels, table)
    stages["five_relation_composition_seconds"] = time.perf_counter() - start

    start = time.perf_counter()
    answer = ANSWER_BY_RELATION[composed_relation]
    stages["answer_decoding_seconds"] = time.perf_counter() - start
    stages["full_case_seconds"] = time.perf_counter() - case_start
    observed = {
        "polarity": polarity_result.polarity.value,
        "polarity_operators": list(polarity_result.operators),
        "alignment_distance": distance,
        "alignment": path_rows,
        "lexical_relation": lexical.value,
        "edit_relation": edit_relation,
        "composed_relation": composed_relation,
        "answer": answer,
    }
    expected = case["expected"]
    observed_key = {"polarity": "polarity", "relation": "composed_relation", "answer": "answer"}
    matches = {key: observed[observed_key[key]] == value for key, value in expected.items()}
    return {
        "case_id": case["case_id"],
        "status": "PASS" if all(matches.values()) else "FAIL",
        "premise": case["premise"],
        "hypothesis": case["hypothesis"],
        "synthetic_extensions": {"premise": case["premise_extension"],
                                 "hypothesis": case["hypothesis_extension"]},
        "expected": expected,
        "observed": observed,
        "matches": matches,
        "stages": stages,
        "premise_tree": premise_tree,
        "hypothesis_tree": hypothesis_tree,
    }


def run():
    repo_root = Path(__file__).resolve().parents[2]
    audit_path = repo_root / "results/natlog_five_relation_mechanics_20261210_attempt001/audit.json"
    table = json.loads(audit_path.read_text())["conservative_composition_table"]
    startup_start = time.perf_counter()
    nlp = spacy.load("en_core_web_sm")
    model_load_seconds = time.perf_counter() - startup_start
    rows = [execute_case(nlp, table, case) for case in CASES]
    passed = sum(row["status"] == "PASS" for row in rows)
    return {
        "status": "PASS_ROUTE_WIRING_ONLY" if passed == len(rows) else "FAIL",
        "experiment_type": "predeclared_data_free_synthetic_complete_path_mechanics",
        "plan": "research/NATLOG_FULL_PATH_SYNTHETIC_PREFLIGHT_20261210.md",
        "plan_amendment": "research/NATLOG_FULL_PATH_SYNTHETIC_PREFLIGHT_AMENDMENT_001_20261210.md",
        "parser": "spaCy en_core_web_sm",
        "spacy_version": spacy.__version__,
        "model_version": en_core_web_sm.__version__,
        "composition_source": "results/natlog_five_relation_mechanics_20261210_attempt001/audit.json; project-derived completion for unreported cells",
        "model_load_seconds": model_load_seconds,
        "case_count": len(rows),
        "passed_cases": passed,
        "cases": rows,
        "answer_decoder_project_convention": ANSWER_BY_RELATION,
        "limitations": [
            "the lexical relation provider receives artificial finite extensions directly; no learned lexical model or WordNet resource",
            "only one content-word substitution plus identity edits is supported",
            "only two synthetic sentence pairs are evaluated",
            "answer mapping and unreported composition cells are project conventions",
            "no corpus accuracy, H1, H2, H3, historical equivalence, or comparative efficiency claim",
            "timing excludes external resource retrieval and full model-training costs",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
