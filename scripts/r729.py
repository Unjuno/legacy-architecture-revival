"""Compile one-step Bayes probe policies into binary trees."""
from itertools import combinations_with_replacement
from time import perf_counter_ns as now
import numpy as np
from r709 import RATES
from r728 import DESIGN, RULES, facts, SHIFT, graph, events, random, Path, sys, save

BAGS = list(combinations_with_replacement(range(5),5))
FIRST = [BAGS.index(bag) for bag in DESIGN]


def build(modes=(0,1,2)):
    start = now()
    truth = np.array([[bool(f(facts(bag))) for f in RULES] for bag in BAGS])
    rates = np.rint(20*np.array(RATES)).astype(np.int64)
    pos = np.where(truth[:,:,None],20-rates[:,0],rates[:,1])
    costs = [now()-start]
    policies = []
    for mode in modes:
        start = now()
        weights = np.ones((1,15,5),dtype=np.int64)
        nodes = []
        for depth in range(8):
            n = len(weights)
            if depth<4 or mode==0:
                choice = np.full(n,FIRST[depth%4])
            else:
                # For each key only two possible next observation likelihoods.
                yes = weights@(rates[:,1])
                active = weights@(20-rates[:,0])
                mass = weights.sum(2)*20
                scores = (np.where(truth,active[:,None],yes[:,None]).max(2)
                          +np.where(truth,(mass-active)[:,None],(mass-yes)[:,None]).max(2))
                if isinstance(mode,tuple):
                    observed = sum(mode[:next(i for i in range(len(mode))
                                              if sum(mode[:i+1])>depth)])
                    width = 1<<(depth-observed)
                    grouped = scores.reshape(-1,width,len(BAGS)).sum(1)
                    choice = np.repeat(grouped.argmax(1),width)
                else:
                    choice = np.full(n,scores.sum(0).argmax()) if mode==1 else scores.argmax(1)
            nodes.extend(choice.tolist())
            p = pos[choice]
            weights = np.stack([weights*(20-p),weights*p],axis=1).reshape(-1,15,5)
        totals = weights.sum(2)
        masks = (totals==totals.max(1,keepdims=True))@(1<<np.arange(15))
        policies.append((nodes,masks.tolist()))
        costs.append(now()-start)
    return truth,policies,costs


def tasks(seed):
    rng = random.Random(seed)
    for rates in SHIFT:
        for _ in range(100):
            for key in range(15):
                yield (rates,key,rng.sample(range(15),15),[rng.random() for _ in range(8)],
                       rng.choices(range(5),k=32),[rng.randrange(16) for _ in range(32)])


def run(seed,truth,policies):
    for rates,key,order,draws,shapes,dest in tasks(seed):
        accepted = graph(shapes,dest)
        target = events(key,accepted,shapes,dest)
        results = []
        for nodes,masks in policies:
            node = 0
            for u in draws:
                y = bool(truth[nodes[node],key])
                node = 2*node+1+int(y^(u<rates[int(not y)]))
            mask = masks[node-255]
            pick = next(i for i in order if mask&(1<<i))
            pred = events(pick,accepted,shapes,dest)
            results.append([node-255,pick,int(pred==target)])
        yield [key,int(bool(target)),results]


if __name__=='__main__':
    root = Path(sys.argv[1])
    truth,policies,costs = build()
    save(root/'policies.json',dict(policies=policies,ns=costs))
    for seed in range(72901,72906):
        save(root/f'{seed}.json',list(run(seed,truth,policies)))
