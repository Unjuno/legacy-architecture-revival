"""Session measurements with common index lifetimes and nested requests."""
from itertools import groupby
from r817 import Path,sys,json,mixed,acquire,compile_columns,filtered_incoming,verify_index
from r798 import now,random,gc,truth
from experiments.faustus_minimal.reverse_queries import (
    TRANSITIONS,ACCEPT,label_map,read_reverse)
from experiments.faustus_minimal.column_queries import read_columns

arms = ('tuple','sparse','eager','lazy')
densities = ('thin','native','rich')
counts = (1,4,16)
channels = sorted({edge for _,edge in TRANSITIONS})


def relabel(g,seed):
    rng = random.Random(seed)
    thin,rich = {},{}
    for u,edges in g.items():
        thin[u],rich[u] = [],[]
        for link,inv,v in edges:
            edge = link,inv
            a = b = edge
            if edge in channels:
                if rng.randrange(2)==0:
                    a = ('X',False)
            elif rng.randrange(3)==0:
                b = rng.choice(channels)
            thin[u].append((*a,v))
            rich[u].append((*b,v))
    return thin,g,rich


def stream(first=82001,vertices=96):
    groups = groupby(mixed(first,vertices),key=lambda x:x[0][:2])
    for (seed,d),items in groups:
        rows = list(items)
        g = rows[0][1]
        assert len(rows)==8 and all(row[1]==g for row in rows)
        jobs = [(o,q[i:i+6]) for _,_,o,q in rows for i in (0,6)]
        random.Random(seed).shuffle(jobs)
        for density,graph in zip(densities,relabel(g,seed+3000000),strict=True):
            yield (seed,d,density),graph,jobs


def build(g,m):
    rules = label_map(acquire())
    states = {name:s for s,names in ACCEPT.items() for name in names}
    if m=='tuple':
        index = filtered_incoming(g)
        prev = {}
        for (src,(link,inv)),dst in TRANSITIONS.items():
            prev.setdefault(dst,[]).append((link,inv,src))
        return lambda o,q:read_reverse(index,o,q,rules,states,prev)
    dense = m!='sparse'
    _,prev = compile_columns(g,dense,m=='lazy')
    return lambda o,q:read_columns(o,q,rules,states,prev,dense)


def timed(g,jobs,m,builder=build):
    gc.disable()
    try:
        start = now()
        run = builder(g,m)
        ready = now()
        out = [run(o,q) for o,q in jobs]
        done = now()
        del run
        end = now()
    finally:
        gc.enable()
    return out,[end-start,ready-start,done-ready,end-done]


def measure(root,source=stream,methods=arms,builder=build,seed=820,lengths=counts):
    rng = random.Random(seed)
    with (root/'runs.jsonl').open('x') as f:
        for key,g,jobs in source():
            expected = [truth(g,o,q) for o,q in jobs]
            row = dict(key=key,jobs=jobs,expected=expected)
            gc.collect()
            for n in rng.sample(lengths,len(lengths)):
                row[n] = {m:[] for m in methods}
                for _ in range(5):
                    for m in rng.sample(methods,len(methods)):
                        out,t = timed(g,jobs[:n],m,builder)
                        assert out==expected[:n]
                        row[n][m].append(t)
            print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    measure(Path(sys.argv[1]))
