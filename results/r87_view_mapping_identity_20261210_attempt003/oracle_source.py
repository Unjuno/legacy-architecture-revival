def oracle_constraint_slots(facts, event):
    """Independently evaluate I D* S to recover the constrained role nodes."""
    adj = {}
    for src, label, dst in facts:
        adj.setdefault(src, []).append((label, False, dst))
        adj.setdefault(dst, []).append((label, True, src))
    start_types = [dst for label, inv, dst in adj.get(event, ())
                   if label == "I" and not inv]
    slots = set()
    for start in start_types:
        reached, todo = {start}, [start]
        while todo:
            node = todo.pop()
            for label, inverse, target in adj.get(node, ()):
                if label == "D" and not inverse and target not in reached:
                    reached.add(target)
                    todo.append(target)
        for node in reached:
            slots.update(target for label, inverse, target in adj.get(node, ())
                         if label == "S" and not inverse)
    return slots


def oracle_is_subtype(candidate, required, parents):
    """Independent recursive ancestor-set semantics for the finite D lattice."""
    def collect(node, active):
        if node in active:
            return set()
        active = active | {node}
        result = {node}
        for parent in parents.get(node, ()):
            result |= collect(parent, active)
        return result
    return required in collect(candidate, set())


