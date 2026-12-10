"""Source-aligned finite audit of NatLog 2007's five edit labels.

The audited paper defines the five labels but states only selected composition
laws/examples. This enumerates all realizable triples of nontrivial Boolean
propositions over their eight Venn regions. It is an explicit project semantic
reconstruction, not a recovered NatLog implementation or a claim that the
paper published this full table.
"""

from collections import defaultdict
from enum import Enum
from itertools import product
import json


class Relation(str, Enum):
    EQUIVALENT = "="
    FORWARD = "@"
    REVERSE = "A"
    INDEPENDENT = "#"
    EXCLUSIVE = "|"


REGION_BITS = (0b100, 0b010, 0b001)


def classify(p, h):
    """Classify two nontrivial propositions by NatLog Table 1 criteria.

    Inputs are sets of occupied worlds; the extension is intentionally
    restricted to propositions that are neither contradictory nor tautological.
    Exclusive is checked before independent because exclusivity is the
    specific p entails not-h relation; independent is the residual overlap
    case where neither direction entails the other.
    """
    p, h = frozenset(p), frozenset(h)
    if not p or not h:
        raise ValueError("empty propositions are outside this finite audit")
    if p == h:
        return Relation.EQUIVALENT
    if p < h:
        return Relation.FORWARD
    if h < p:
        return Relation.REVERSE
    if not p & h:
        return Relation.EXCLUSIVE
    return Relation.INDEPENDENT


def enumerate_compositions():
    """Exhaust all 255 nonempty occupancies of P/H/Q Venn atoms."""
    cells = defaultdict(set)
    triple_count = 0
    for occupancy in range(1, 1 << 8):
        worlds = [i for i in range(8) if occupancy & (1 << i)]
        p, h, q = ({i for i in worlds if i & bit} for bit in REGION_BITS)
        # Exclude contradictory/tautological propositions to make the five-way
        # algebra single-valued and avoid vacuous entailments.
        if any(not x or len(x) == len(worlds) for x in (p, h, q)):
            continue
        left = classify(p, h)
        right = classify(h, q)
        result = classify(p, q)
        cells[(left, right)].add(result)
        triple_count += 1
    return cells, triple_count


def independent_bitmask_audit():
    """Second oracle: enumerate all nonconstant truth tables directly.

    Each proposition is an 8-bit truth table over the three proposition truth
    variables. This does not use the first oracle's Venn-occupancy construction
    or set-difference classifier.
    """
    full = (1 << 8) - 1
    props = range(1, full)
    cells = defaultdict(set)

    def rel(x, y):
        if x == y:
            return Relation.EQUIVALENT
        if x & (~y & full) == 0:
            return Relation.FORWARD
        if y & (~x & full) == 0:
            return Relation.REVERSE
        if x & y == 0:
            return Relation.EXCLUSIVE
        return Relation.INDEPENDENT

    for p in props:
        for h in props:
            left = rel(p, h)
            for q in props:
                cells[(left, rel(h, q))].add(rel(p, q))
    return cells


def audit():
    cells, triple_count = enumerate_compositions()
    independent = independent_bitmask_audit()
    labels = list(Relation)
    assert len(cells) == 25
    assert cells == independent
    # NatLog's # is a conservative unresolved relation: when the set
    # semantics permits multiple outcomes, collapse to #. The primary paper
    # explicitly gives identity, # absorption, @/A transitivity, and @◦A=#.
    table = {}
    possible_table = {}
    for a, b in product(labels, repeat=2):
        possible = cells.get((a, b), set())
        possible_table[f"{a.value}|{b.value}"] = sorted(r.value for r in possible)
        collapsed = next(iter(possible)) if len(possible) == 1 else Relation.INDEPENDENT
        table[f"{a.value}|{b.value}"] = collapsed.value
    assert all(table[f"=|{r.value}"] == r.value for r in labels)
    assert all(table[f"{r.value}|="] == r.value for r in labels)
    assert all(table[f"#|{r.value}"] == "#" for r in labels)
    assert all(table[f"{r.value}|#"] == "#" for r in labels)
    assert table["@|@"] == "@"
    assert table["A|A"] == "A"
    assert table["@|A"] == "#"
    return {
        "status": "PASS_FINITE_FIVE_RELATION_COARSE_COMPOSITION_RECONSTRUCTION",
        "source_scope": "NatLog 2007 Table 1 labels; p.197 selected conservative composition laws",
        "relation_labels": [r.value for r in labels],
        "composition_cells": len(table),
        "realizable_nontrivial_proposition_triples_enumerated": triple_count,
        "independent_truth_table_oracle": "PASS_16_387_064_triples",
        "conservative_composition_table": table,
        "set_semantics_possible_composition_outcomes": possible_table,
        "ambiguous_outcome_rule": "collapse to independent (#)",
        "limitations": [
            "unreported composition cells are project-derived by collapsing multiple possible outcomes to independent (#); they are not transcribed from the paper",
            "does not implement parser, monotonicity projection, edit search, classifier or answer decoder",
            "nontrivial proposition restriction excludes contradictory and tautological sentence meanings",
            "not a reproduction of historical NatLog and not benchmark evidence",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
