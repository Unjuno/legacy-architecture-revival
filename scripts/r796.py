"""Transfer record sharing to the existing v2 boolean relation test."""
from r794 import random,now,Path,sys,json,gc,acquire,compile_table
from experiments.faustus_minimal.collision_stream import compile_records
from experiments.faustus_minimal import relation_task_v2 as task
from experiments.faustus_minimal.marker_states import TRANSITIONS,ACCEPT,START
from experiments.faustus_minimal.bfs_baseline_v2 import regex_bfs

LABEL = 'Double Elaboration'
arms = ('stock','dictionary','nested','regex','compiled')


def query_plan(table,label):
    pairs = [(a,b) for a,b,labels in table if label in labels]
    if len(pairs)!=1 or pairs[0][0]!=pairs[0][1]:
        raise ValueError('requires one self-pair rule')
    accepting = {s for s,shapes in ACCEPT.items() if pairs[0][0] in shapes}
    live = set(accepting)
    while True:
        larger = live | {s for (s,_),t in TRANSITIONS.items() if t in live}
        if larger==live:
            break
        live = larger
    edges = {(s,*link):t for (s,link),t in TRANSITIONS.items() if t in live}

    return edges,accepting


def compile_query(table,label):
    return traversal(*query_plan(table,label))


def traversal(edges,accepting):
    def reaches(graph,origin,target):
        todo = [(origin,START)]
        visited = set()
        while todo:
            item = todo.pop()
            if item in visited:
                continue
            visited.add(item)
            node,state = item
            if node==target and state in accepting:
                return True
            for link,inverse,dest in graph.get(node,()):
                nxt = edges.get((state,link,inverse))
                if nxt is not None:
                    todo.append((dest,nxt))
        return False

    def query(graph,origins,target):
        found = False
        for origin in origins.values():
            if reaches(graph,origin,target):
                if found:
                    return True
                found = True
        return False
    return query


def engine(arm):
    if arm=='stock':
        return task.engine_label
    if arm=='regex':
        return lambda g,o,t: sum(t in regex_bfs(g,x)[0] for x in o.values())>=2
    table = acquire()
    if arm=='compiled':
        return compile_query(table,LABEL)
    if arm=='nested':
        fn = compile_records(table)
        return lambda g,o,t: any(r[3]==LABEL and r[0]==t for r in fn(task.propagate(g,o)))
    if arm=='dictionary':
        fn = compile_table(table)
        return lambda g,o,t: any(r['suggestion_class']==LABEL and r['concept']==t
                                 for r in fn(task.propagate(g,o)))
    raise ValueError(arm)


def cases(seed):
    gold,clean,degraded = [],[],[]
    for cls in ('positive','N1_near_miss','N2_disjoint'):
        for p in range(3):
            for s in range(3):
                for _ in range(10):
                    i = len(gold)
                    base = task.generate_base(seed,i,cls,p,s)
                    g,o,t = base['graph'],base['origins'],base['target']
                    assert task.independent_label(g,o,t)==(cls=='positive')
                    gold.append(cls=='positive')
                    clean.append((g,o,t))
                    degraded.append((task.corrupt(g,seed,i),o,t))
    return gold,clean,degraded


def run(root):
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(79601,79617):
            rng = random.Random(seed)
            gold,clean,degraded = cases(seed)
            for channel,batch in rng.sample([('clean',clean),('degraded',degraded)],2):
                expected = [task.engine_label(*args) for args in batch]
                if channel=='clean':
                    assert expected==gold
                row = dict(seed=seed,channel=channel,gold=gold,expected=expected,orders=[])
                gc.collect()
                for _ in range(5):
                    order = rng.sample(arms,len(arms))
                    row['orders'].append(order)
                    for arm in order:
                        gc.disable()
                        try:
                            start = now()
                            fn = engine(arm)
                            ready = now()
                            pred = [fn(*args) for args in batch]
                            end = now()
                        finally:
                            gc.enable()
                        assert pred==expected
                        row.setdefault(arm,[]).append([ready-start,end-ready])
                        del fn,pred
                print(json.dumps(row),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
