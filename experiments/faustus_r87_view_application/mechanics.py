"""Candidate-provenance-preserving R87 marker runner.

Project-defined finite type semantics only; this is not a KODIAK model.
Compared with the repository's historical DFA helper, the visited state keeps
the traversed V edge so competing views converging on one role remain distinct.
"""
from __future__ import annotations

from collections import defaultdict, deque

from experiments.faustus_minimal.marker_states import ACCEPT, START, TRANSITIONS
from experiments.faustus_minimal.marker_states import propose_collisions
from experiments.faustus_minimal.agenda import evaluate_agenda


def is_subtype(child: str, parent: str, parents: dict[str, tuple[str, ...]]) -> bool:
    todo, seen = [child], set()
    while todo:
        node = todo.pop()
        if node == parent:
            return True
        if node not in seen:
            seen.add(node)
            todo.extend(parents.get(node, ()))
    return False


def is_disjoint_type_pair(left: str, right: str, disjoint, parents) -> bool:
    """Disjointness declared for supertypes is inherited by their subtypes."""
    for a, b in disjoint:
        if ((is_subtype(left, a, parents) and is_subtype(right, b, parents)) or
                (is_subtype(left, b, parents) and is_subtype(right, a, parents))):
            return True
    return False


def _graph(facts):
    graph = defaultdict(list)
    for src, label, dst in facts:
        graph[src].append((label, False, dst))
        graph[dst].append((label, True, src))
    return graph


def propagate_preserving_view_edges(graph, origins):
    """Nine-state DFA; preserve one witness per marker/state/V-edge.

    Cycles terminate because V provenance has finite edge identity and each
    (marker, concept, DFA state, V edge) state is visited at most once.
    """
    accepted = defaultdict(list)
    # marker, concept, automaton state, path, candidate V edge or None
    queue = deque((marker, concept, START, (concept,), None)
                  for marker, concept in origins.items())
    visited = set()
    while queue:
        marker, concept, state, path, candidate_v = queue.popleft()
        key = (marker, concept, state, candidate_v)
        if key in visited:
            continue
        visited.add(key)
        for shape in ACCEPT.get(state, ()):
            accepted[concept].append((marker, shape, path))
        for label, inverse, target in graph.get(concept, ()):
            nxt = TRANSITIONS.get((state, (label, inverse)))
            if nxt is None:
                continue
            v_edge = candidate_v
            if state == 1 and (label, inverse) == ("V", False):
                v_edge = (concept, target)
            queue.append((marker, target, nxt, path + (target,), v_edge))
    return accepted


def run_marker_engine(case):
    # Semantic-network facts are set-valued: a repeated extracted triple does
    # not create a second edge or a second agenda candidate.
    facts = list(dict.fromkeys(tuple(fact) for fact in case["facts"]))
    parents = defaultdict(list)
    for src, label, dst in facts:
        if label == "D":
            parents[src].append(dst)
    accepted = propagate_preserving_view_edges(
        _graph(facts), {"constraint": case["event"], "view": case["filler"]})
    pairs = [row for row in propose_collisions(accepted)
             if row["suggestion_class"] == "View Application"]
    disjoint = list(case["disjoint"])
    constraint_slots = {concept for concept, entries in accepted.items()
                        for marker, shape, _ in entries
                        if marker == "constraint" and shape == "Constraint"}
    filler = case["filler"]
    relevant_slots = {slot for slot in constraint_slots
                      if (slot, "F", filler) in facts}
    expected_by_slot = {slot: [dst for src, label, dst in facts
                               if src == slot and label == "C"]
                        for slot in relevant_slots}
    actual_types = [dst for src, label, dst in facts
                    if src == filler and label == "I"]
    if (not relevant_slots or not actual_types or
            any(not expected_by_slot[slot] for slot in relevant_slots)):
        return {"path_pairs": pairs, "proposals": [], "agenda": [],
                "trigger_violation": None,
                "decision": {"status": "INDETERMINATE", "views": []}}
    violating_slots = {slot for slot, expected_types in expected_by_slot.items()
                       if any(is_disjoint_type_pair(actual, expected, disjoint, parents)
                              for actual in actual_types for expected in expected_types)}
    violating = bool(violating_slots)
    eligible = []
    seen_candidates = set()
    for pair in pairs:
        slot = pair["concept"]
        if slot not in relevant_slots:
            continue
        expected_set = expected_by_slot[slot]
        v_edges = [(src, dst) for src, label, dst in facts
                   if label == "V" and (src, dst) in
                   set(zip(pair["path_b"], pair["path_b"][1:]))]
        if len(v_edges) != 1:
            continue
        source, target = v_edges[0]
        repairs = slot in violating_slots and all(is_subtype(target, required, parents)
                                    for required in expected_set)
        # A V fact is a stored source-to-view mapping. Different V triples may
        # reach the same target but remain distinct applications. Duplicate
        # identical triples were normalized at the graph boundary above.
        candidate_key = (slot, source, target)
        if candidate_key in seen_candidates:
            continue
        seen_candidates.add(candidate_key)
        mapping_id = f"{source}->{target}@{slot}"
        eligible.append({"id": f"view:{mapping_id}",
                          "class": "View Application", "decision_key": slot,
                          "candidate": mapping_id, "candidate_type": target,
                          "valid": True,
                          "rectifies_violation": repairs})
    # Reduce a partial type order to its maximal set before handing the
    # candidates to the repository's scalar-specificity agenda adapter.
    for slot in {row["decision_key"] for row in eligible}:
        group = [row for row in eligible if row["decision_key"] == slot and
                 row["rectifies_violation"]]
        maximal = {row["candidate"] for row in group if not any(
            other["candidate"] != row["candidate"] and
            is_subtype(other["candidate_type"], row["candidate_type"], parents)
            and not is_subtype(row["candidate_type"], other["candidate_type"], parents)
            for other in group)}
        for row in [r for r in eligible if r["decision_key"] == slot]:
            row["specificity"] = (1 if row["candidate"] in maximal else 0)
    proposals = eligible
    agenda = evaluate_agenda(proposals)
    accepted_views = [row["candidate"] for row in agenda if row["status"] == "ACCEPTED"]
    deferred = [row["candidate"] for row in agenda if row["status"] == "DEFERRED"]
    if not violating:
        decision = {"status": "NO_VIOLATION", "views": []}
    elif accepted_views:
        decision = {"status": "ACCEPT", "views": sorted(accepted_views)}
    elif deferred:
        decision = {"status": "DEFER", "views": sorted(deferred)}
    else:
        decision = {"status": "NO_REPAIR", "views": []}
    return {"path_pairs": pairs, "proposals": proposals, "agenda": agenda,
            "trigger_violation": violating, "decision": decision}


def build_case(*, views=(), violation=True, pre_depth=0,
               wrong_direction=False, add_d_cycle=False, add_deadend=False):
    """Build typed facts.

    A view tuple is (name, target, target-parent-chain[, terminal-C-type
    [, additional-parent-types]]).
    The optional C type permits a path-valid view that fails the active
    constraint repair check, so candidate filtering is independently tested.
    """
    event, frame, slot, filler = "event", "Frame", "patient", "filler"
    expected = "Good"
    actual = "Bad" if violation else expected
    parents = {expected: (), actual: ()}
    slot_expected = [expected]
    facts = [(event, "I", frame), (frame, "S", slot), (slot, "C", expected),
             (slot, "F", filler)]
    if pre_depth:
        for level in range(1, pre_depth + 1):
            child = "BadLeaf" if level == pre_depth else f"BadDepth{level}"
            parent = actual if level == 1 else f"BadDepth{level-1}"
            parents[child] = (parent,)
        actual = "BadLeaf"
    facts.append((filler, "I", actual))
    if violation:
        cursor = actual
        while cursor != "Bad":
            parent = parents[cursor][0]
            facts.append((cursor, "D", parent))
            cursor = parent
    if violation and add_d_cycle:
        facts.extend([("Bad", "D", "BadLoop"), ("BadLoop", "D", "Bad")])
    if add_deadend:
        facts.append(("Bad", "F", "DeadEnd"))
    for view in views:
        name, target, chain = view[:3]
        view_expected = view[3] if len(view) > 3 else expected
        extra_parents = tuple(view[4]) if len(view) > 4 else ()
        parents.setdefault(view_expected, ())
        if (slot, "C", view_expected) not in facts:
            facts.append((slot, "C", view_expected))
        if view_expected not in slot_expected:
            slot_expected.append(view_expected)
        chain = tuple(chain)
        if chain and chain[-1] != view_expected:
            raise ValueError("target parent chain must end at the selected C type")
        if not chain and target not in parents:
            parents[target] = ()
        prior = target
        for parent in chain:
            parents[prior] = (parent,)
            facts.append((prior, "D", parent))
            prior = parent
        if extra_parents:
            parents[target] = tuple(dict.fromkeys(parents.get(target, ()) + extra_parents))
            facts.extend((target, "D", parent) for parent in extra_parents)
        parents.setdefault(target, () if not chain else parents[target])
        facts.append((target, "V", actual) if wrong_direction
                     else (actual, "V", target))
    disjoint = [("Bad", required) for required in slot_expected] if violation else []
    return {"facts": facts, "event": event, "filler": filler,
            "actual_type": actual, "expected_types": list(slot_expected),
            "expected_types_by_slot": {slot: list(slot_expected)},
            "parents": parents, "disjoint": disjoint}

