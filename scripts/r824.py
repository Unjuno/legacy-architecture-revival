"""Learn admission from past query schedules, then time disjoint sessions."""
from collections import Counter
from time import perf_counter_ns
from itertools import product
from r822 import Path,sys,random,stream,measure,profile,build,acquire,compile_sources
from r820 import json
from experiments.faustus_minimal.bounded_sources import observe,compile_bounded

arms = ('early','unlimited','immediate','second','label','learned')
base = Path(__file__).resolve().parents[1]/'results'


def fit():
    cells = {key:[0,0] for key in product(range(4),(False,True),(False,True))}
    for study in (821,822,823):
        for row in map(json.loads,(base/f'r{study}/runs.jsonl').read_text().splitlines()):
            seen,hot = {},set()
            remaining = Counter((t,l) for _,q in row['jobs'] for t,l in q)
            for i,(_,q) in enumerate(row['jobs']):
                for t,l in q:
                    remaining[t,l] -= 1
                    key = (i//4,*observe(seen,hot,t,l))
                    cells[key][int(remaining[t,l]>0)] += 1
    return {k:(yes+1)*2>=no+yes+2 for k,(no,yes) in cells.items()},cells


def cases(first=82401,vertices=96):
    for key,g,jobs in stream(first,vertices):
        if key[-1]!='native':
            continue
        rng = random.Random(key[0])
        nodes = rng.sample(range(vertices),96)
        labels = sorted(l for _,l in jobs[0][1])
        rng.shuffle(labels)
        for hot in (0,2,4,6):
            seen = Counter()
            requests = []
            for i,(o,q) in enumerate(jobs):
                origins = tuple(sorted(o.values()))
                block = seen[origins]
                seen[origins] += 1
                targets = {l:nodes[16*j+(block if j<hot else i)] for j,l in enumerate(labels)}
                requests.append((o,[(targets[l],l) for _,l in q]))
            yield (*key,hot),g,requests


def factory(decisions,capacity=12):
    def builder(g,m):
        if m=='early':
            return build(g,'lazy')
        if m=='unlimited':
            return compile_sources(g,acquire(),lazy=True)
        return compile_bounded(g,acquire(),capacity,m,decisions)
    return builder


def train(root):
    times = []
    for _ in range(5):
        start = perf_counter_ns()
        decisions,cells = fit()
        times.append(perf_counter_ns()-start)
    with (root/'training.json').open('x') as f:
        print(json.dumps(dict(fit_ns=times,rows=[[*k,*cells[k],v] for k,v in decisions.items()])),file=f)
    return decisions


if __name__=='__main__':
    root = Path(sys.argv[1])
    builder = factory(train(root))
    measure(root,cases,arms,builder,824,(16,))
    profile(root,cases,arms,builder)
