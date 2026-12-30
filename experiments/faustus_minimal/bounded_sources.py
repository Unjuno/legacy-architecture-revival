"""Online LRU admission for dense, static, Boolean Table 3 sessions."""
from collections import OrderedDict
from .column_queries import compile_columns, START, ACCEPT, label_map


def observe(seen, hot, t, label):
    old = seen.get(label,0)
    bit = 1<<t
    repeated = bool(old & bit)
    if repeated:
        hot.add(label)
    seen[label] = old | bit
    return repeated, label in hot


def compile_bounded(graph, table, capacity, policy, decisions=None, audit=None):
    if capacity<1 or policy not in ('immediate','second','label','learned'):
        raise ValueError('invalid admission settings')
    if policy=='learned' and (not decisions or len(decisions)!=16):
        raise ValueError('expected 16 admission decisions')
    rules = label_map(table)
    states = {name:s for s,names in ACCEPT.items() for name in names}
    _,previous = compile_columns(graph,True,lazy=True)
    cache = OrderedDict()
    seen,hot = {},set()
    batch = 0

    def sources(t,state,stop):
        todo = [(t,state)]
        visited = set(todo)
        mask = 0
        while todo:
            v,s = todo.pop()
            for column,src in previous[s]:
                for u in column[v]:
                    if src==START:
                        mask |= 1<<u
                        if stop and (mask & stop).bit_count()>=2:
                            return mask
                    elif (u,src) not in visited:
                        visited.add((u,src))
                        todo.append((u,src))
        return mask

    def run(origins,queries):
        nonlocal batch
        active = duplicates = 0
        for u in origins.values():
            bit = 1<<u
            duplicates |= active & bit
            active |= bit
        result = []
        for t,label in queries:
            a,b = rules[label]
            key = t,label
            if policy!='immediate':
                repeated,warm = observe(seen,hot,t,label)
            entry = cache.get(key)
            hit = entry is not None
            evicted = False
            if hit:
                cache.move_to_end(key)
            else:
                if policy=='learned':
                    admit = decisions[min(batch//4,3),repeated,warm]
                elif policy=='immediate':
                    admit = True
                else:
                    admit = repeated if policy=='second' else warm
                if admit:
                    if len(cache)==capacity:
                        cache.popitem(last=False)
                        evicted = True
                    entry = [sources(t,states[a],0),None]
                    cache[key] = entry
            left = active & (entry[0] if entry is not None else sources(t,states[a],active))
            right = 0
            if left:
                if a==b:
                    right = left
                elif entry is None:
                    right = active & sources(t,states[b],active)
                else:
                    if entry[1] is None:
                        entry[1] = sources(t,states[b],0)
                    right = active & entry[1]
            union = left | right
            result.append(bool(left and right and (union.bit_count()>1 or union & duplicates)))
            if audit is not None:
                audit.append((hit,evicted,len(cache),entry is not None))
        batch += 1
        return result
    return run
