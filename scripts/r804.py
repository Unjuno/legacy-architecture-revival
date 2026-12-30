"""Cross origin and target outdegree without changing the payload multiset."""
from r803 import Path,sys,cases,measure,fit,choose,execute,fixed,degrees
import random

arms = (*fixed,'learned','hand')


def workloads(first,vertices=32):
    for seed in range(first,first+16):
        order = random.Random(seed).sample(range(vertices),vertices)
        hubs = vertices//4
        groups = (order[hubs:],order[:hubs])
        for (_,j,d,n),g,_,queries in cases([seed],degrees,vertices):
            if j or n!=2:
                continue
            for i,u in enumerate(groups[0]):
                g[groups[1][i%hubs]].extend(g[u][d//2:])
                del g[u][d//2:]
            assert sum(map(len,g.values()))==vertices*d
            for h,pool in enumerate(groups):
                starts = random.Random(seed+1_000_000).sample(pool,8)
                for t,targets in enumerate(groups):
                    rng = random.Random(seed+2_000_000)
                    by_label = {label:rng.sample(targets,4) for _,label in queries[:6]}
                    q = [(by_label[label][i//6],label) for i,(_,label) in enumerate(queries)]
                    for count in (2,8):
                        yield (seed,d,count,h,t),g,dict(enumerate(starts[:count])),q


def stream():
    return workloads(80401)


if __name__=='__main__':
    measure(Path(sys.argv[1]),fit,stream,execute,arms,804)
