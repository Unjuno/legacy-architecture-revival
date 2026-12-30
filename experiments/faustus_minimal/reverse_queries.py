"""Reverse product reachability for Boolean Table 3 membership."""
from .boolean_queries import ACCEPT, TRANSITIONS, START, label_map, collision


def incoming(graph):
    index = {}
    for u,edges in graph.items():
        for link,inv,v in edges:
            index.setdefault((v,link,inv),[]).append(u)
    return index


def reverse(index,origins,queries,table):
    rules = label_map(table)
    states = {name:s for s,names in ACCEPT.items() for name in names}
    previous = {}
    for (s,(link,inv)),dst in TRANSITIONS.items():
        previous.setdefault(dst,[]).append((link,inv,s))
    return read_reverse(index, origins, queries, rules, states, previous)


def read_reverse(index, origins, queries, rules, states, previous):
    """Use precompiled tuple-key plans without retaining batch answers."""
    markers = {}
    for i,node in enumerate(origins.values()):
        markers[node] = markers.get(node,0) | (1<<i)

    def search(t,x):
        todo = [(t,states[x])]
        seen = set(todo)
        bits = 0
        while todo:
            node,state = todo.pop()
            for link,inv,s in previous[state]:
                for u in index.get((node,link,inv),()):
                    if s==START:
                        bits |= markers.get(u,0)
                        # Any two identities suffice against any nonempty partner.
                        if bits.bit_count()>=2:
                            return bits
                    elif (u,s) not in seen:
                        seen.add((u,s))
                        todo.append((u,s))
        return bits

    cache = {}

    def read(t,x):
        if (t,x) not in cache:
            cache[t,x] = search(t,x)
        return cache[t,x]

    result = []
    for target,label in queries:
        a,b = rules[label]
        left = read(target,a)
        result.append(bool(left) and collision(left,read(target,b)))
    return result


# Incoming traversal never requests a channel absent from the fixed DFA.
_CHANNELS = frozenset(edge for _,edge in TRANSITIONS)


def filtered_incoming(graph):
    index = {}
    for u,edges in graph.items():
        for link,inv,v in edges:
            if (link,inv) in _CHANNELS:
                index.setdefault((v,link,inv),[]).append(u)
    return index
