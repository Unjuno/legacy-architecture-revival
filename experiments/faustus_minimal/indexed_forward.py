"""Outgoing relation buckets for query-selected forward propagation."""
from collections import deque
from .boolean_queries import ACCEPT, START, label_map, restrict, collision


def outgoing(graph):
    index = {}
    for u,edges in graph.items():
        for link,inv,v in edges:
            index.setdefault((u,link,inv),[]).append(v)
    return index


def forward(index,origins,queries,table):
    rules = label_map(table)
    states = {name:s for s,names in ACCEPT.items() for name in names}
    work = [(target,*rules[label]) for target,label in queries]
    shapes = {x for _,a,b in work for x in (a,b)}
    steps = {}
    for (s,link,inv),dst in restrict(shapes).items():
        steps.setdefault(s,[]).append((link,inv,dst))
    reached = {}
    for i,node in enumerate(origins.values()):
        key = (node,START)
        reached[key] = reached.get(key,0) | (1<<i)
    queue = deque(reached)
    pending = set(queue)
    while queue:
        key = queue.popleft()
        pending.remove(key)
        node,state = key
        bits = reached[key]
        for link,inv,dst in steps.get(state,()):
            for v in index.get((node,link,inv),()):
                item = (v,dst)
                old = reached.get(item,0)
                if bits & ~old:
                    reached[item] = old | bits
                    if item not in pending:
                        queue.append(item)
                        pending.add(item)
    return [collision(reached.get((t,states[a]),0),reached.get((t,states[b]),0))
            for t,a,b in work]
