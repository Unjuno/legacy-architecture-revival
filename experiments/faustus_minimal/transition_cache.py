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


def _traversal(successors,queue_type=deque):
    def search(origins):
        accepted = defaultdict(list)
        queue = queue_type((m,u,START,(u,)) for m,u in origins.items())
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


def bind_replacements(graph,patch=True,*,reservation="late",queue_type=deque):
    """Own fixed-slot changes through search.replace(source, position, edge).

    Do not mutate graph externally during this binding's lifetime. Rebind
    after any change to the number or ordering of source adjacency slots.
    """
    from bisect import bisect_left
    import sys
    reverse = defaultdict(list)
    for (s,edge),t in TRANSITIONS.items():
        reverse[edge].append((s,t))
    cache = {}

    def successors(u,s):
        if not patch:
            key = (u,s)
            if key not in cache:
                cache[key] = [(v,t) for a,b,v in graph.get(u,())
                              if (t:=TRANSITIONS.get((s,(a,b)))) is not None]
            return cache[key]
        rows = cache.get(u)
        if rows is None:
            rows = [([],[]) for _ in range(9)]
            for i,(a,b,v) in enumerate(graph.get(u,())):
                for state,t in reverse.get((a,b),()):
                    slots,edges = rows[state]
                    slots.append(i)
                    edges.append((v,t))
            cache[u] = rows
        return rows[s][1]

    def replace(u,i,edge):
        if type(i) is not int or i<0 or u not in graph:
            raise IndexError('invalid source or edge slot')
        links = graph[u]
        a,b,_ = links[i]
        label,inverse,v = edge
        old = reverse.get((a,b),())
        new = reverse.get((label,inverse),())
        links[i] = edge
        if not patch:
            for s,_ in old:
                cache.pop((u,s),None)
            for s,_ in new:
                cache.pop((u,s),None)
            return
        rows = cache.get(u)
        if rows is None:
            return
        for s,_ in old:
            slots,edges = rows[s]
            pos = bisect_left(slots,i)
            assert slots[pos]==i
            slots.pop(pos)
            edges.pop(pos)
        for s,t in new:
            slots,edges = rows[s]
            pos = bisect_left(slots,i)
            slots.insert(pos,i)
            edges.insert(pos,(v,t))

    def storage():
        size = sys.getsizeof
        total = size(reverse)+sum(size(v)+sum(map(size,v)) for v in reverse.values())+size(cache)
        if not patch:
            return total+sum(size(k)+size(v)+sum(map(size,v)) for k,v in cache.items())
        return total+sum(size(rows)+sum(size(pair)+size(pair[0])+size(pair[1])
                         +sum(map(size,pair[1])) for pair in rows) for rows in cache.values())

    if reservation=='late':
        search = _traversal(successors,queue_type)
    elif reservation in ('early','split'):
        search = _reserve(successors,reservation=='split',queue_type)
    else:
        raise ValueError(reservation)
    search.replace = replace
    search.storage = storage
    return search


def bind_rank_masks(graph):
    """Fixed-slot replacement contract as in bind_replacements, using bit ranks."""
    import sys
    reverse = defaultdict(list)
    for (s,edge),t in TRANSITIONS.items():
        reverse[edge].append((s,t))
    cache = {}

    def successors(u,s):
        item = cache.get(u)
        if item is None:
            masks = [0]*9
            rows = [[] for _ in range(9)]
            for i,(a,b,v) in enumerate(graph.get(u,())):
                for state,t in reverse.get((a,b),()):
                    rows[state].append((v,t))
                    masks[state] |= 1<<i
            item = cache[u] = masks,rows
        return item[1][s]

    def replace(u,i,edge):
        if type(i) is not int or i<0 or u not in graph:
            raise IndexError('invalid source or edge slot')
        links = graph[u]
        a,b,_ = links[i]
        label,inverse,v = edge
        old = reverse.get((a,b),())
        new = reverse.get((label,inverse),())
        links[i] = edge
        item = cache.get(u)
        if item is None:
            return
        masks,rows = item
        bit = 1<<i
        lower = bit-1
        for s,_ in old:
            assert masks[s]&bit
            rows[s].pop((masks[s]&lower).bit_count())
            masks[s] ^= bit
        for s,t in new:
            rows[s].insert((masks[s]&lower).bit_count(),(v,t))
            masks[s] |= bit

    def storage():
        size = sys.getsizeof
        total = size(reverse)+sum(size(v)+sum(map(size,v)) for v in reverse.values())+size(cache)
        for item in cache.values():
            masks,rows = item
            total += size(item)+size(masks)+sum(map(size,masks))+size(rows)
            total += sum(size(row)+sum(map(size,row)) for row in rows)
        return total

    search = _traversal(successors)
    search.replace = replace
    search.storage = storage
    return search


def _reserve(successors,split,queue_type):
    """Only the first FIFO discovery can supply the retained path."""
    def search(origins):
        accepted = defaultdict(list)
        queue = queue_type((m,u,START,(u,)) for m,u in origins.items())
        if split:
            markers = {m:{(u,START)} for m,u in origins.items()}
        else:
            seen = {(m,u,START) for m,u in origins.items()}
        while queue:
            m,u,s,path = queue.popleft()
            for shape in ACCEPT.get(s,()):
                accepted[u].append((m,shape,path))
            if split:
                seen = markers[m]
            for v,t in successors(u,s):
                key = (v,t) if split else (m,v,t)
                if key not in seen:
                    seen.add(key)
                    queue.append((m,v,t,path+(v,)))
        return accepted
    return search
