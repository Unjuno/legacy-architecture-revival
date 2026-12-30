"""Bind reverse DFA steps to adjacency columns. Dense requires IDs 0..N-1."""
from .boolean_queries import TRANSITIONS, ACCEPT, START, collision, label_map


def compile_columns(graph, dense, lazy=False):
    """Inputs use Boolean inverse flags and edges entirely inside the node set."""
    if lazy and not dense:
        raise ValueError("lazy columns require dense IDs")
    channels = ({}, {})
    previous = {}
    for (src, (link, inv)), dst in TRANSITIONS.items():
        group = channels[inv]
        if link not in group:
            group[link] = [()] * len(graph) if lazy else ([[] for _ in graph] if dense else {})
        previous.setdefault(dst, []).append((group[link], src))
    if lazy:
        for u, edges in graph.items():
            for link, inv, v in edges:
                column = channels[inv].get(link)
                if column is not None:
                    if column[v]:
                        column[v].append(u)
                    else:
                        column[v] = [u]
    elif dense:
        for u, edges in graph.items():
            for link, inv, v in edges:
                column = channels[inv].get(link)
                if column is not None:
                    column[v].append(u)
    else:
        for u, edges in graph.items():
            for link, inv, v in edges:
                column = channels[inv].get(link)
                if column is not None:
                    column.setdefault(v, []).append(u)
    return channels, previous


def answer_columns(graph, origins, queries, table, dense, lazy=False):
    rules = label_map(table)
    states = {name:s for s,names in ACCEPT.items() for name in names}
    _, previous = compile_columns(graph, dense, lazy)
    return read_columns(origins, queries, rules, states, previous, dense)


def read_columns(origins, queries, rules, states, previous, dense):
    """Read an immutable graph plan. Markers and caches are batch-local."""
    markers = {}
    for i, node in enumerate(origins.values()):
        markers[node] = markers.get(node, 0) | (1 << i)

    def search(target, shape):
        todo = [(target, states[shape])]
        seen = set(todo)
        bits = 0
        while todo:
            node, state = todo.pop()
            for column, src in previous[state]:
                neighbors = column[node] if dense else column.get(node, ())
                for u in neighbors:
                    if src == START:
                        bits |= markers.get(u, 0)
                        if bits.bit_count() >= 2:
                            return bits
                    elif (u, src) not in seen:
                        seen.add((u, src))
                        todo.append((u, src))
        return bits

    cache = {}

    def read(t, x):
        if (t, x) not in cache:
            cache[t, x] = search(t, x)
        return cache[t, x]

    result = []
    for target, label in queries:
        a, b = rules[label]
        left = read(target, a)
        result.append(bool(left) and collision(left, read(target, b)))
    return result


def immutable_columns(graph, layout):
    """Preserve input order. Prefer hybrid or freeze for long buckets."""
    if layout=="freeze":
        channels,previous = compile_columns(graph,True,lazy=True)
        for group in channels:
            for column in group.values():
                for v,neighbors in enumerate(column):
                    if neighbors:
                        column[v] = tuple(neighbors)
        return channels,previous
    if layout not in ('tuple','bytes','hybrid'):
        raise ValueError('unknown immutable layout')
    packed = layout=='bytes'
    if packed and len(graph)>256:
        raise ValueError('byte columns require at most 256 dense node IDs')
    channels = ({}, {})
    previous = {}
    empty = b'' if packed else ()
    for (src,(link,inv)),dst in TRANSITIONS.items():
        group = channels[inv]
        if link not in group:
            group[link] = [empty]*len(graph)
        previous.setdefault(dst,[]).append((group[link],src))
    if layout=='hybrid':
        large = []
        for u,edges in graph.items():
            item = (u,)
            for link,inv,v in edges:
                column = channels[inv].get(link)
                if column is None:
                    continue
                neighbors = column[v]
                if len(neighbors)<8:
                    column[v] = neighbors+item
                else:
                    if len(neighbors)==8:
                        neighbors = column[v] = list(neighbors)
                        large.append((column,v))
                    neighbors.append(u)
        for column,v in large:
            column[v] = tuple(column[v])
        return channels,previous
    for u,edges in graph.items():
        item = bytes((u,)) if packed else (u,)
        for link,inv,v in edges:
            column = channels[inv].get(link)
            if column is not None:
                column[v] += item
    return channels,previous
