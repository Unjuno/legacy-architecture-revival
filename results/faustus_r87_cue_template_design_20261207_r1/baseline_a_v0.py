"""Archived preliminary R87 relation cue rules used for audit r1."""
from __future__ import annotations
CUES = {
    "I": ("instance class", "contains member", "classification", "individual", "instantiates", "class membership", "instance record", "concrete member", "instances", "individual belonging", "exemplar"),
    "D": ("narrower than", "parent category", "generalizing", "subsumes", "supertype", "inherits", "broader node", "more general", "below", "ancestor category", "descends", "above", "taxonomy"),
    "S": ("frame", "role", "field called", "property", "schema", "slot", "position in frame", "attribute", "role inventory", "argument position", "structure", "argument"),
    "C": ("requires a value", "mandatory for the filler", "fillers assigned", "only members", "admissible range", "filters its values", "valid only", "constraint", "acceptable fillers", "defines what may", "fall under type", "bounds the admissible values"),
    "F": ("current content", "fills the position", "holds the assigned entity", "value recorded", "present filler", "occupied by", "stores", "active argument", "sits in slot", "attached to role"),
    "V": ("view", "mapping", "alternate", "substitute", "represents", "interpreted as", "replacement", "context-specific", "counterpart", "stands in for", "alternate reading", "redirect", "transforms"),
}
REVERSE = {
    "I": ("contains member", "individual of category", "within class", "includes the concrete member", "has {a} as one of its instances", "concrete exemplar of"),
    "D": ("parent category of", "subsumes", "more general than", "ancestor category for", "is above"),
    "S": ("belongs to frame", "declared by frame", "one position in frame", "position {b} is part of frame"),
    "C": ("mandatory for the filler of role", "only members of type", "constraint {b} applies to role", "defines what may be entered in role", "bounds the admissible values"),
    "F": ("entity {b} fills the position", "object {b} is the present filler of role", "entity {b} currently sits in slot", "entity {b} attached to role"),
    "V": ("type {b} stands in for type", "alternate reading of type", "counterpart of type"),
}
def predict(text: str) -> tuple[str, bool]:
    low = text.lower()
    scores = {r: max((len(c) for c in cues if c in low), default=0)
              for r, cues in CUES.items()}
    priority = ("V", "C", "F", "D", "S", "I")
    relation = max(priority, key=lambda r: (scores[r], -priority.index(r)))
    if scores[relation] == 0:
        return relation, True
    return relation, not any(cue in low for cue in REVERSE[relation])
