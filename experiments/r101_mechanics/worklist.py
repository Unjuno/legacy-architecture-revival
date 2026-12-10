"""Forward-chaining worklist evaluator for the R101 binary-rule mechanics task."""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Iterable

Fact = tuple[str, str, str]
Rule = tuple[str, str, str]


def closure(entities: Iterable[str], facts: Iterable[Fact], rules: Iterable[Rule]):
    entity_set = set(entities)
    rule_list = tuple(sorted(set(rules)))
    outputs_by_pair: dict[tuple[str, str], set[str]] = defaultdict(set)
    for left_rel, right_rel, head_rel in rule_list:
        outputs_by_pair[(left_rel, right_rel)].add(head_rel)

    known: set[Fact] = set()
    outgoing: dict[tuple[str, str], set[str]] = defaultdict(set)
    incoming: dict[tuple[str, str], set[str]] = defaultdict(set)
    queue = deque()
    duplicate_input_rows = 0
    max_worklist_size = 0
    unique_input_facts = 0

    def add_fact(fact: Fact) -> bool:
        nonlocal duplicate_input_rows, max_worklist_size
        relation, source, target = fact
        if source not in entity_set or target not in entity_set:
            raise ValueError(f"fact contains undeclared entity: {fact}")
        if relation not in {r for rule in rule_list for r in rule}:
            # Input-only relation symbols are permitted when no rule mentions them.
            if not relation:
                raise ValueError("empty relation name")
        if fact in known:
            duplicate_input_rows += 1
            return False
        known.add(fact)
        outgoing[(relation, source)].add(target)
        incoming[(relation, target)].add(source)
        queue.append(fact)
        max_worklist_size = max(max_worklist_size, len(queue))
        return True

    for fact in facts:
        add_fact(fact)
    unique_input_facts = len(known)

    joins_examined = 0
    candidate_facts = 0
    new_facts = 0
    duplicates_suppressed = 0

    while queue:
        relation, source, target = queue.popleft()
        for (left_rel, right_rel), heads in outputs_by_pair.items():
            if relation == left_rel:
                for final_target in tuple(outgoing.get((right_rel, target), ())):
                    joins_examined += 1
                    for head_rel in heads:
                        candidate_facts += 1
                        fact = (head_rel, source, final_target)
                        if fact in known:
                            duplicates_suppressed += 1
                            continue
                        if add_fact(fact):
                            new_facts += 1
            if relation == right_rel:
                for first_source in tuple(incoming.get((left_rel, source), ())):
                    joins_examined += 1
                    for head_rel in heads:
                        candidate_facts += 1
                        fact = (head_rel, first_source, target)
                        if fact in known:
                            duplicates_suppressed += 1
                            continue
                        if add_fact(fact):
                            new_facts += 1

    return known, {
        "unique_input_facts": unique_input_facts,
        "duplicate_input_rows": duplicate_input_rows,
        "rule_pair_joins_examined": joins_examined,
        "candidate_facts": candidate_facts,
        "new_facts": new_facts,
        "duplicates_suppressed": duplicates_suppressed,
        "max_worklist_size": max_worklist_size,
    }
