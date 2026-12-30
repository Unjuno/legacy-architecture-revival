"""Boolean Table 3 questions only. No path witnesses, order or counts."""
from collections import deque
from .marker_states import ACCEPT, START, TRANSITIONS
from .collision_program import compile_table


def label_map(table):
    compile_table(table)
    rules = {}
    for a,b,labels in table:
        for label in labels:
            if label in rules:
                raise ValueError('expected one rule per label')
            rules[label] = (a,b)
    return rules


def restrict(shapes):
    """Backward closure as in R796, for a set of accepting shapes."""
    live = {state for state,names in ACCEPT.items() if shapes.intersection(names)}
    while True:
        extra = {src for (src,_),dst in TRANSITIONS.items() if dst in live}-live
        if not extra:
            break
        live.update(extra)
    return {(s,*edge):dst for (s,edge),dst in TRANSITIONS.items() if dst in live}


def propagate_bits(graph,origins,edges):
    """Accumulate new origin bits until every (node,state) is stable."""
    reached = {}
    queue = deque()
    for i,node in enumerate(origins.values()):
        key = (node,START)
        if key not in reached:
            queue.append(key)
        reached[key] = reached.get(key,0) | (1<<i)
    pending = set(queue)
    while queue:
        key = queue.popleft()
        pending.remove(key)
        node,state = key
        bits = reached[key]
        for label,inverse,target in graph.get(node,()):
            nxt = edges.get((state,label,inverse))
            if nxt is None:
                continue
            item = (target,nxt)
            old = reached.get(item,0)
            if bits & ~old:
                reached[item] = old | bits
                if item not in pending:
                    queue.append(item)
                    pending.add(item)
    return reached


def collision(left,right):
    return bool(left and right and (left|right).bit_count()>=2)


def answer(graph,origins,queries,table,mode):
    rules = label_map(table)
    states = {name:s for s,names in ACCEPT.items() for name in names}
    work = [(target,*rules[label]) for target,label in queries]
    plans,cache = {},{}

    def run(shapes):
        if shapes not in plans:
            plans[shapes] = restrict(shapes)
        return propagate_bits(graph,origins,plans[shapes])

    def cached(shapes):
        if shapes not in cache:
            cache[shapes] = run(shapes)
        return cache[shapes]

    if mode=='combined':
        shared = run(frozenset(states))
    elif mode=='selected':
        shared = run(frozenset(x for _,a,b in work for x in (a,b)))
    elif mode not in ('repeat','pair','shape'):
        raise ValueError(mode)
    result = []
    for target,a,b in work:
        if mode=='repeat':
            left = right = run(frozenset((a,b)))
        elif mode=='pair':
            left = right = cached(frozenset((a,b)))
        elif mode=='shape':
            left = cached(frozenset((a,)))
            right = cached(frozenset((b,)))
        else:
            left = right = shared
        result.append(collision(left.get((target,states[a]),0),right.get((target,states[b]),0)))
    return result
