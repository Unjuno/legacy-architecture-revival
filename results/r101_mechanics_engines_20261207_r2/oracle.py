"""Bottom-up all-round relational-join oracle for R101 mechanics semantics."""
from __future__ import annotations

from typing import Iterable

Fact = tuple[str, str, str]
Rule = tuple[str, str, str]


def closure(entities: Iterable[str], facts: Iterable[Fact], rules: Iterable[Rule]):
    entity_set = set(entities)
    relation_rows: dict[str, set[tuple[str, str]]] = {}
    for relation, source, target in facts:
        if source not in entity_set or target not in entity_set:
            raise ValueError(f"fact contains undeclared entity: {(relation, source, target)}")
        relation_rows.setdefault(relation, set()).add((source, target))

    rule_list = tuple(sorted(set(rules)))
    rounds = 0
    joins_examined = 0
    candidate_facts = 0
    duplicates_suppressed = 0
    while True:
        rounds += 1
        additions: dict[str, set[tuple[str, str]]] = {}
        for left_rel, right_rel, head_rel in rule_list:
            left_rows = tuple(relation_rows.get(left_rel, ()))
            right_rows = tuple(relation_rows.get(right_rel, ()))
            for source, left_middle in left_rows:
                for right_middle, target in right_rows:
                    if left_middle != right_middle:
                        continue
                    joins_examined += 1
                    additions.setdefault(head_rel, set()).add((source, target))
                    candidate_facts += 1

        inserted = 0
        for relation, rows in additions.items():
            current = relation_rows.setdefault(relation, set())
            fresh = rows - current
            duplicates_suppressed += len(rows) - len(fresh)
            inserted += len(fresh)
            current.update(fresh)
        if inserted == 0:
            break

    closure_facts = {
        (relation, source, target)
        for relation, rows in relation_rows.items()
        for source, target in rows
    }
    return closure_facts, {
        "rounds_including_final_empty_round": rounds,
        "rule_pair_joins_examined": joins_examined,
        "candidate_facts": candidate_facts,
        "duplicates_suppressed": duplicates_suppressed,
    }
