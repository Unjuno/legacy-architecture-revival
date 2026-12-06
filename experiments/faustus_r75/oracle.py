"""Declarative R75 oracle for Norvig Table 2 / Table 3 Concretion paths.

This implementation intentionally uses relational joins and transitive
closure, not the nine-state marker automaton in ``faustus_minimal``.
Input edges are triples ``(source, primitive, target)`` in Table 1 direction.
It covers only Elaboration + Filler -> Concretion/Relation Concretion.
"""
from __future__ import annotations

from collections.abc import Iterable
import re

Edge = tuple[str, str, str]
QUERY_RE = re.compile(
    r"^Do markers from ([A-Za-z0-9_-]+) by Elaboration and from "
    r"([A-Za-z0-9_-]+) by Filler collide at ([A-Za-z0-9_-]+) as Concretion\?$"
)


def parse_query(text: str) -> tuple[str, str, str] | None:
    """Parse the fixed query form into Elaboration origin, Filler origin, target."""
    match = QUERY_RE.fullmatch(text.strip())
    return match.groups() if match else None


def relation(edges: Iterable[Edge], primitive: str) -> set[tuple[str, str]]:
    """Extract one forward primitive relation as source/target pairs."""
    return {(source, target) for source, label, target in edges if label == primitive}


def image(nodes: Iterable[str], pairs: set[tuple[str, str]]) -> set[str]:
    """Relational image of a node set under a binary relation."""
    sources = set(nodes)
    return {target for source, target in pairs if source in sources}


def preimage(nodes: Iterable[str], pairs: set[tuple[str, str]]) -> set[str]:
    """Relational preimage; used for the inverse F and inverse S traversals."""
    targets = set(nodes)
    return {source for source, target in pairs if target in targets}


def d_star(starts: Iterable[str], dominate: set[tuple[str, str]]) -> set[str]:
    """Reflexive transitive closure of D, computed by repeated set expansion."""
    reached = set(starts)
    frontier = set(reached)
    while frontier:
        following = image(frontier, dominate) - reached
        reached.update(following)
        frontier = following
    return reached


def elaboration_targets(edges: Iterable[Edge], origin: str) -> set[str]:
    """Match I-D*-S-C-D* from one marker origin, following Table 2."""
    edges = tuple(edges)
    inst = relation(edges, "I")
    dominate = relation(edges, "D")
    slot = relation(edges, "S")
    constraint = relation(edges, "C")

    after_i = image({origin}, inst)
    after_d1 = d_star(after_i, dominate)
    after_s = image(after_d1, slot)
    after_c = image(after_s, constraint)
    return d_star(after_c, dominate)


def filler_targets(edges: Iterable[Edge], origin: str) -> set[str]:
    """Match F^- - S^- - I - D* from one marker origin, following Table 2."""
    edges = tuple(edges)
    fill = relation(edges, "F")
    slot = relation(edges, "S")
    inst = relation(edges, "I")
    dominate = relation(edges, "D")

    after_inverse_f = preimage({origin}, fill)
    after_inverse_s = preimage(after_inverse_f, slot)
    after_i = image(after_inverse_s, inst)
    return d_star(after_i, dominate)


def concretion_targets(
    edges: Iterable[Edge], elaboration_origin: str, filler_origin: str
) -> set[str]:
    """Return nodes where distinct Elaboration/Filler origins collide."""
    if elaboration_origin == filler_origin:
        return set()
    edges = tuple(edges)
    return elaboration_targets(edges, elaboration_origin) & filler_targets(
        edges, filler_origin
    )


def answer_concretion(
    edges: Iterable[Edge],
    elaboration_origin: str,
    filler_origin: str,
    target: str,
) -> bool:
    """Answer an explicitly selected target query; no labels enter the path."""
    return target in concretion_targets(edges, elaboration_origin, filler_origin)
