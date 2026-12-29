"""Graph-local ordered successor index for the R1 recognizer."""
from collections import defaultdict,deque
from .marker_states import START,TRANSITIONS,ACCEPT,propagate


def bind(graph,mode):
    if mode=='stock':
        return lambda origins:propagate(graph,origins)
    cache = {}
    def successors(u,s):
        key = (u,s)
        if mode!='plain' and key in cache:
            return cache[key]
        edges = [(v,t) for a,b,v in graph.get(u,())
                 if (t:=TRANSITIONS.get((s,(a,b)))) is not None]
        if mode!='plain':
            cache[key] = edges
        return edges
    if mode=='eager':
        for u in graph:
            for s in range(9):
                successors(u,s)
    search = _traversal(successors)
    def invalidate(sources=None):
        """Call after edits and before the next search. Pass all changed sources."""
        if sources is None:
            cache.clear()
            sources = graph
        for u in sources:
            for s in range(9):
                cache.pop((u,s),None)
                if mode=='eager' and u in graph:
                    successors(u,s)
    def storage():
        # Container bytes only. Vertices and state IDs are borrowed.
        import sys
        size = sys.getsizeof
        return size(cache)+sum(size(k)+size(v)+sum(map(size,v)) for k,v in cache.items())
    search.invalidate = invalidate
    search.storage = storage
    return search


def _traversal(successors):
    def search(origins):
        accepted = defaultdict(list)
        queue = deque((m,u,START,(u,)) for m,u in origins.items())
        seen = set()
        while queue:
            m,u,s,path = queue.popleft()
            if (m,u,s) in seen:
                continue
            seen.add((m,u,s))
            for shape in ACCEPT.get(s,()):
                accepted[u].append((m,shape,path))
            for v,t in successors(u,s):
                queue.append((m,v,t,path+(v,)))
        return accepted
    return search


def bind_by_link(graph,eager=False):
    """Compile each directed adjacency into all source-state rows once."""
    import sys
    reverse = defaultdict(list)
    for (s,edge),t in TRANSITIONS.items():
        reverse[edge].append((s,t))
    cache = {}

    def compile_source(u):
        rows = [[] for _ in range(9)]
        for a,b,v in graph.get(u,()):
            for s,t in reverse.get((a,b),()):
                rows[s].append((v,t))
        cache[u] = rows
        return rows

    def successors(u,s):
        rows = cache.get(u)
        if rows is None:
            rows = compile_source(u)
        return rows[s]

    def invalidate(sources=None):
        if sources is None:
            cache.clear()
            sources = graph
        for u in sources:
            cache.pop(u,None)
            if eager and u in graph:
                compile_source(u)

    def storage():
        # Reverse keys refer to existing DFA tuples. Charge new containers only.
        size = sys.getsizeof
        return (size(reverse)+sum(size(v)+sum(map(size,v)) for v in reverse.values())
                +size(cache)+sum(size(rows)+sum(size(v)+sum(map(size,v)) for v in rows)
                                 for rows in cache.values()))

    if eager:
        invalidate()
    search = _traversal(successors)
    search.invalidate = invalidate
    search.storage = storage
    return search
