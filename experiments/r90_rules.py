"""Small FAUSTUS-style marker executor and independent join oracle for R90."""
from __future__ import annotations

from collections import defaultdict
from typing import Iterable

Fact = tuple[str, str, str]
Query = tuple[str, str, str]


def marker_execute(facts: Iterable[Fact], query: Query) -> bool:
    """Propagate a source marker along typed two-edge paths."""
    outgoing: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    parent: set[tuple[str, str]] = set()
    for relation, subject, obj in facts:
        if relation == "parent":
            parent.add((subject, obj))
            outgoing["parent"][subject].add(obj)
        elif relation in {"sibling", "spouse"}:
            outgoing[relation][subject].add(obj)
            outgoing[relation][obj].add(subject)
        else:
            raise ValueError(f"unsupported fact relation: {relation}")

    relation, source, target = query
    if relation == "grandparent":
        first_hop = outgoing["parent"].get(source, set())
        return any(target in outgoing["parent"].get(middle, set()) for middle in first_hop)
    if relation == "aunt_uncle":
        first_hop = outgoing["sibling"].get(source, set())
        return any(target in outgoing["parent"].get(middle, set()) for middle in first_hop)
    if relation == "step_parent":
        first_hop = outgoing["spouse"].get(source, set())
        has_path = any(target in outgoing["parent"].get(middle, set()) for middle in first_hop)
        return has_path and (source, target) not in parent
    raise ValueError(f"unsupported query relation: {relation}")


def oracle_execute(facts: Iterable[Fact], query: Query) -> bool:
    """Decide queries using relational joins, independently of marker traversal."""
    parent_pairs: set[tuple[str, str]] = set()
    sibling_pairs: set[tuple[str, str]] = set()
    spouse_pairs: set[tuple[str, str]] = set()
    for relation, subject, obj in facts:
        if relation == "parent":
            parent_pairs.add((subject, obj))
        elif relation == "sibling":
            sibling_pairs.add((subject, obj))
            sibling_pairs.add((obj, subject))
        elif relation == "spouse":
            spouse_pairs.add((subject, obj))
            spouse_pairs.add((obj, subject))
        else:
            raise ValueError(f"unsupported fact relation: {relation}")

    query_relation, source, target = query
    if query_relation == "grandparent":
        source_children = {child for person, child in parent_pairs if person == source}
        target_parents = {person for person, child in parent_pairs if child == target}
        return bool(source_children.intersection(target_parents))
    if query_relation == "aunt_uncle":
        source_siblings = {right for left, right in sibling_pairs if left == source}
        target_parents = {person for person, child in parent_pairs if child == target}
        return bool(source_siblings.intersection(target_parents))
    if query_relation == "step_parent":
        spouse_candidates = {right for left, right in spouse_pairs if left == source}
        target_parents = {person for person, child in parent_pairs if child == target}
        return bool(spouse_candidates.intersection(target_parents)) and (source, target) not in parent_pairs
    raise ValueError(f"unsupported query relation: {query_relation}")
