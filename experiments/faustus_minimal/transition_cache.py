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
