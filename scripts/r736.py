"""Run frozen two-round policies against continuous noise and fresh graphs."""
from r729 import random, Path, sys, save, graph, events, RULES, BAGS, facts
import json


def tasks(seed):
    rng = random.Random(seed)
    for _ in range(500):
        m,a = rng.random()/2,rng.random()/2
        for key in range(15):
            yield (key,m,a,[rng.random() for _ in range(8)],rng.sample(range(15),15),
                   rng.choices(range(5),k=32),[rng.randrange(16) for _ in range(32)])


def policies(seed):
    root = Path('results/r735')
    n = json.loads((root/'report.json').read_text())['rows'][seed-73601]['cases']['historical_1_cached']['n']
    assert n==236
    raw = json.loads((root/f'{seed-100}.json').read_text())
    return raw['policy'],raw['arms'][str(n)]['policy']


def run(seed):
    arms = policies(seed)
    for key,m,a,draws,order,shapes,dest in tasks(seed):
        accepted = graph(shapes,dest)
        target = events(key,accepted,shapes,dest)
        out = []
        for rounds,masks in arms:
            leaf = 0
            for j,requests in enumerate(rounds):
                for i,idx in enumerate(requests[leaf]):
                    y = bool(RULES[key](facts(BAGS[idx])))
                    leaf = 2*leaf+int(y^(draws[4*j+i]<(m if y else a)))
            pick = next(k for k in order if masks[leaf]&(1<<k))
            pred = events(pick,accepted,shapes,dest)
            out.append([leaf,pick,int(pred==target)])
        yield [key,int(bool(target)),out]


if __name__=='__main__':
    for seed in range(73601,73606):
        save(Path(sys.argv[1])/f'{seed}.json',list(run(seed)))
