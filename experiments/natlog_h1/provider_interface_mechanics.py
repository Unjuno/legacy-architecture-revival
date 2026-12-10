"""Shared natural-logic executor boundary for static and contextual lexical providers."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Callable

from .dependency_label_mapping import canonicalize_spacy_dependency_label
from .dependency_scope import DepToken, Polarity, target_polarity
from .five_relation_audit import Relation
from .hypernym_mapping import LexicalRelation, natlog_edit_relation
from .token_alignment import align


class Evidence(str, Enum):
    LEFT_ENTAILS_RIGHT = "LEFT_ENTAILS_RIGHT"
    RIGHT_ENTAILS_LEFT = "RIGHT_ENTAILS_LEFT"
    EQUIVALENT = "EQUIVALENT"
    FALLBACK_REQUIRED = "FALLBACK_REQUIRED"
    AMBIGUOUS = "AMBIGUOUS"
    OOV = "OOV"
    NO_RELATION = "NO_RELATION"


@dataclass(frozen=True)
class Query:
    left_word: str
    left_context: str
    right_word: str
    right_context: str


@dataclass(frozen=True)
class EditOutcome:
    status: str
    evidence: Evidence | None = None
    fallback_used: bool = False
    relation: str | None = None
    answer: str | None = None
    detail: str | None = None


def from_bidirectional_predictions(left_to_right: bool, right_to_left: bool) -> Evidence:
    """Convert two binary entailment decisions without interpreting absence as independence."""
    if left_to_right and right_to_left:
        return Evidence.AMBIGUOUS
    if left_to_right:
        return Evidence.LEFT_ENTAILS_RIGHT
    if right_to_left:
        return Evidence.RIGHT_ENTAILS_LEFT
    return Evidence.FALLBACK_REQUIRED


def from_static_sense_evidence(sense_results) -> Evidence:
    """Collapse per-sense categories only when they agree exactly."""
    allowed = {Evidence.LEFT_ENTAILS_RIGHT, Evidence.RIGHT_ENTAILS_LEFT, Evidence.EQUIVALENT}
    values = set()
    for item in sense_results:
        value = Evidence(item)
        if value not in allowed:
            raise ValueError("static sense evidence must be one lexical relation per sense")
        values.add(value)
    if not values:
        return Evidence.NO_RELATION
    if len(values) != 1:
        return Evidence.AMBIGUOUS
    return next(iter(values))


def _to_lexical_relation(evidence: Evidence):
    if evidence == Evidence.LEFT_ENTAILS_RIGHT:
        return LexicalRelation.PREMISE_ENTAILS_HYPOTHESIS
    if evidence == Evidence.RIGHT_ENTAILS_LEFT:
        return LexicalRelation.HYPOTHESIS_ENTAILS_PREMISE
    if evidence == Evidence.EQUIVALENT:
        return LexicalRelation.EQUIVALENT
    return None


def _convert_doc(doc):
    out = []
    for token in doc:
        dep = canonicalize_spacy_dependency_label(token.dep_)
        out.append(DepToken(token.i, token.text, token.lemma_.lower(), token.pos_, dep,
                            None if token.dep_ == "ROOT" else token.head.i,
                            tag=token.tag_))
    return tuple(out)


def _target(doc, surface):
    found = [t.i for t in doc if t.text.casefold() == surface.casefold()]
    return found[0] if len(found) == 1 else None


def _compose(labels, table):
    result = labels[0] if labels else Relation.EQUIVALENT.value
    for label in labels[1:]:
        result = table[f"{result}|{label}"]
    return result


def execute_pair(nlp, table, premise: str, hypothesis: str, premise_target: str,
                 hypothesis_target: str, primary_provider: Callable[[Query], Evidence],
                 fallback_provider: Callable[[Query], Evidence] | None = None):
    """Run one supported target substitution through the shared parser-to-answer path."""
    trace = ["tokenize_parse_and_label_normalization", "premise_scope", "token_alignment",
             "lexical_provider_and_polarity_map", "five_relation_composition", "answer_decoding"]
    pdoc, hdoc = nlp(premise), nlp(hypothesis)
    pi, hi = _target(pdoc, premise_target), _target(hdoc, hypothesis_target)
    if pi is None or hi is None:
        return {"status": "UNSUPPORTED_TARGET_NOT_UNIQUE", "engine_trace": trace}
    ptoks, htoks = _convert_doc(pdoc), _convert_doc(hdoc)
    polarity = target_polarity(ptoks, pi)
    if polarity.polarity not in {Polarity.UP, Polarity.DOWN}:
        return {"status": "UNSUPPORTED_SCOPE", "polarity": polarity.polarity.value,
                "operators": list(polarity.operators), "engine_trace": trace}
    distance, edits = align([t.lemma_ for t in pdoc], [t.lemma_ for t in hdoc])
    substitutions = [e for e in edits if e.op != "KEEP"]
    if (len(substitutions) != 1 or substitutions[0].op != "SUB"
            or substitutions[0].premise_i != pi or substitutions[0].hypothesis_i != hi):
        return {"status": "UNSUPPORTED_ALIGNMENT_SHAPE", "alignment_distance": distance,
                "edit_ops": [e.op for e in edits], "engine_trace": trace}
    query = Query(premise_target, premise, hypothesis_target, hypothesis)
    evidence = Evidence(primary_provider(query))
    fallback_used = False
    if evidence == Evidence.FALLBACK_REQUIRED:
        if fallback_provider is None:
            return {"status": "UNSUPPORTED_NO_STATIC_FALLBACK", "evidence": evidence.value,
                    "engine_trace": trace}
        evidence = Evidence(fallback_provider(query))
        fallback_used = True
    if evidence in {Evidence.AMBIGUOUS, Evidence.OOV, Evidence.NO_RELATION, Evidence.FALLBACK_REQUIRED}:
        return {"status": f"UNSUPPORTED_{evidence.value}", "evidence": evidence.value,
                "fallback_used": fallback_used, "engine_trace": trace}
    lexical = _to_lexical_relation(evidence)
    edit_relation = natlog_edit_relation(lexical, polarity.polarity.value)
    if edit_relation not in {r.value for r in Relation}:
        return {"status": "UNSUPPORTED_LEXICAL_MAPPING", "evidence": evidence.value,
                "fallback_used": fallback_used, "mapped_relation": edit_relation,
                "engine_trace": trace}
    relation = _compose(["=" if e.op == "KEEP" else edit_relation for e in edits], table)
    answer = {"@": "YES", "=": "YES", "A": "NO", "|": "NO", "#": "UNKNOWN"}[relation]
    return {"status": "PASS", "polarity": polarity.polarity.value,
            "lexical_evidence": evidence.value, "fallback_used": fallback_used,
            "relation": relation, "answer": answer, "alignment_distance": distance,
            "edit_ops": [e.op for e in edits], "engine_trace": trace}
