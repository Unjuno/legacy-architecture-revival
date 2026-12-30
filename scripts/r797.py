"""Match traversal, termination and state graph to isolate compiler costs."""
from r796 import (Path,sys,json,random,gc,now,task,engine,acquire,LABEL,
                  traversal,query_plan)
from experiments.faustus_minimal.bfs_baseline_v2 import REGEX_TRANSITIONS

arms = ('matched','compiled','unrolled','regex','stock')


def reaches(graph,origin,target):
    stack = [(origin,0)]
    seen = set()
    while stack:
        item = stack.pop()
        if item in seen:
            continue
        seen.add(item)
        node,state = item
        if node==target and state==3:
            return True
        for label,inv,dest in graph.get(node,()):
            if inv:
                continue
            if state==0 and label=='I':
                stack.append((dest,1))
            elif state==1 and label=='S':
                stack.append((dest,2))
            elif state==2 and label=='C':
                stack.append((dest,3))
            elif state in (1,3) and label=='D':
                stack.append((dest,state))
    return False


def unrolled(graph,origins,target):
    found = False
    for origin in origins.values():
        if reaches(graph,origin,target):
            if found:
                return True
            found = True
    return False


def make(arm):
    if arm=='unrolled':
        return unrolled
    if arm=='matched':
        return traversal(REGEX_TRANSITIONS,{3})
    return engine(arm)


def fixtures(seed,kind):
    rng = random.Random(seed)
    for i in range(128):
        if kind=='paths':
            cls = ('positive','N1_near_miss','N2_disjoint')[i%3]
            base = task.generate_base(seed,i,cls,rng.randint(3,7),rng.randint(3,7))
            args = base['graph'],base['origins'],base['target']
            assert task.independent_label(*args)==(cls=='positive')==task.engine_label(*args)
            yield args
        else:
            g = {u:[(*rng.choice(task.DIRECTED_LABELS),rng.randrange(12))
                    for _ in range(8)] for u in range(12)}
            g[0].append(('D',False,0))
            if i%2:
                for start in (0,1):
                    g[start].append(('I',False,2))
                g[2].append(('S',False,3))
                g[3].append(('C',False,4))
            yield g,{'a':0,'b':1},4


def run(root):
    assert query_plan(acquire(),LABEL)==(REGEX_TRANSITIONS,{3})
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(79701,79717):
            rng = random.Random(seed)
            for kind in rng.sample(['paths','cycles'],2):
                batch = list(fixtures(seed,kind))
                ref = [task.engine_label(*x) for x in batch]
                row = dict(seed=seed,kind=kind,expected=ref,orders=[])
                gc.collect()
                for _ in range(5):
                    order = rng.sample(arms,len(arms))
                    row['orders'].append(order)
                    for arm in order:
                        gc.disable()
                        try:
                            start = now()
                            fn = make(arm)
                            ready = now()
                            predicted = [fn(*args) for args in batch]
                            end = now()
                        finally:
                            gc.enable()
                        assert predicted==ref
                        row.setdefault(arm,[]).append([ready-start,end-ready])
                        del fn,predicted
                print(json.dumps(row),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
