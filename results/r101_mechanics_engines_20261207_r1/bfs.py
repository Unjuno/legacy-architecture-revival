"""Query-directed breadth-first proof search for R101 mechanics semantics."""
from __future__ import annotations

from collections import deque
from typing import Iterable

Fact = tuple[str, str, str]
Rule = tuple[str, str, str]
Goal = tuple[str, str, str]


def query(entities: Iterable[str], input_facts: Iterable[Fact], rules: Iterable[Rule], goal: Goal):
    entity_set = tuple(sorted(set(entities)))
    base = set(input_facts)
    rules_by_head: dict[str, tuple[Rule, ...]] = {}
    mutable: dict[str, list[Rule]] = {}
    for rule in set(rules):
        mutable.setdefault(rule[2], []).append(rule)
    rules_by_head = {head: tuple(sorted(rows)) for head, rows in mutable.items()}

    frontier = deque([frozenset((goal,))])
    visited = {frozenset((goal,))}
    states_expanded = 0
    branches_created = 0
    max_frontier = 1

    while frontier:
        pending = frontier.popleft()
        states_expanded += 1
        if not pending:
            return True, {
                "states_expanded": states_expanded,
                "branches_created": branches_created,
                "max_frontier": max_frontier,
            }

        current_goal = min(pending)
        remaining = set(pending)
        remaining.remove(current_goal)

        if current_goal in base:
            successor = frozenset(remaining)
            if successor not in visited:
                visited.add(successor)
                frontier.append(successor)
                branches_created += 1
            max_frontier = max(max_frontier, len(frontier))
            continue

        relation, source, target = current_goal
        for left_rel, right_rel, _head_rel in rules_by_head.get(relation, ()):
            for middle in entity_set:
                successor_goals = set(remaining)
                successor_goals.add((left_rel, source, middle))
                successor_goals.add((right_rel, middle, target))
                successor = frozenset(successor_goals)
                if successor in visited:
                    continue
                visited.add(successor)
                frontier.append(successor)
                branches_created += 1
        max_frontier = max(max_frontier, len(frontier))

    return False, {
        "states_expanded": states_expanded,
        "branches_created": branches_created,
        "max_frontier": max_frontier,
    }
