"""Frozen lexical-cue and argument-order baseline A for R87.

This deliberately small symbolic baseline uses manually specified relation
cues and reverse-order construction cues. It does not parse the template
manifest, train on data, or inspect gold labels at inference.
"""
from __future__ import annotations

import re


def _matches(text: str, cue: str) -> bool:
    return re.search(r"(?<![\w])" + re.escape(cue) + r"(?![\w])", text) is not None

CUES = {
    "I": ("instance class", "contains member", "classification", "individual",
          "instantiates class", "class membership", "instance record", "concrete member",
          "instances", "individual belonging", "exemplar", "listed as an instance",
          "class has"),
    "D": ("narrower than", "parent category", "generalizing", "subsumes",
          "supertype", "inherits", "broader node", "more general", "below",
          "ancestor category", "descends", "above", "taxonomy"),
    "S": ("frame", "role", "field called", "property", "schema", "slot",
          "position in frame", "attribute", "role inventory", "argument position",
          "structure", "argument"),
    "C": ("requires a value", "mandatory for the filler", "fillers assigned",
          "only members", "admissible range", "filters its values", "valid only",
          "constraint", "acceptable fillers", "defines what may be entered",
          "fall under type", "bounds the admissible values", "valid only if it instantiates"),
    "F": ("current content", "fills the position", "holds the assigned entity",
          "value recorded", "present filler", "occupied by", "stores", "active argument",
          "sits in slot", "attached to role", "supplied value", "currently assigned entity"),
    "V": ("view", "mapping", "alternate", "substitute", "represents", "interpreted as",
          "replacement", "context-specific", "counterpart", "stands in for",
          "alternate reading", "redirect", "transforms", "reframed as",
          "contextual mapping", "takes the guise", "corresponds to", "map type",
          "mapping for type", "contextual interpretation"),
}

REVERSE = {
    "I": ("contains member", "individual of category", "within class", "includes the concrete member",
          "has {a} as one of its instances", "concrete exemplar of"),
    "D": ("parent category of", "subsumes", "more general than", "ancestor category for", "is above"),
    "S": ("belongs to frame", "declared by frame", "one position in frame", "position {b} is part of frame"),
    "C": ("mandatory for the filler of role", "only members of type", "constraint {b} applies to role",
          "defines what may be entered in role", "bounds the admissible values of role"),
    "F": ("entity {b} fills the position", "object {b} is the present filler of role",
          "entity {b} currently sits in slot", "entity {b} attached to role"),
    "V": ("type {b} stands in for type", "alternate reading of type", "counterpart of type"),
}


def predict(text: str) -> tuple[str, bool]:
    low = text.lower()
    scores = {relation: max((len(cue) for cue in cues if _matches(low, cue)), default=0)
              for relation, cues in CUES.items()}
    # Stable tie-break makes the baseline fully deterministic.
    priority = ("V", "C", "F", "D", "S", "I")
    relation = max(priority, key=lambda item: (scores[item], -priority.index(item)))
    if scores[relation] == 0:
        return relation, True
    source_first = not any(_matches(low, cue) for cue in REVERSE[relation])
    return relation, source_first
