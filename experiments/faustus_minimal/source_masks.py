"""Inverse relations for immutable graphs with dense nonnegative node IDs."""
from .column_queries import compile_columns, immutable_columns, START, ACCEPT, label_map


def compile_sources(graph, table, persistent=True, *, lazy=False, capacity=None, audit=None, layout=None):
    if capacity is not None and (type(capacity) is not int or capacity<1):
        raise ValueError("positive integer mask capacity required")
    rules = label_map(table)
    states = {name:s for s,names in ACCEPT.items() for name in names}
    if layout is None:
        _,previous = compile_columns(graph,True,lazy)
    else:
        _,previous = immutable_columns(graph,layout)
    return bind_sources(previous,rules,states,persistent,capacity,audit)


def bind_sources(previous,rules,states,persistent=True,capacity=None,audit=None):
    """Create a fresh answer cache for exactly one version."""
    cache = {}

    def sources(node,state):
        key = node,state
        if key in cache:
            if audit is not None:
                audit.append((True,False,len(cache)))
            return cache[key]
        todo = [key]
        seen = {key}
        mask = 0
        while todo:
            v,s = todo.pop()
            for column,src in previous[s]:
                for u in column[v]:
                    if src==START:
                        mask |= 1<<u
                    elif (u,src) not in seen:
                        seen.add((u,src))
                        todo.append((u,src))
        evict = capacity is not None and len(cache)==capacity
        if evict:
            cache.pop(next(iter(cache)))
        cache[key] = mask
        if audit is not None:
            audit.append((False,evict,len(cache)))
        return mask

    def run(origins,queries):
        if not persistent:
            cache.clear()
        active = repeated = 0
        for u in origins.values():
            bit = 1<<u
            repeated |= active & bit
            active |= bit
        result = []
        for t,label in queries:
            a,b = rules[label]
            left = active & sources(t,states[a])
            right = left and active & sources(t,states[b])
            union = left | right
            result.append(bool(left and right and
                               (union.bit_count()>1 or union & repeated)))
        return result

    return run
