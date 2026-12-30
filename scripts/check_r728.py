"""Check probe decoding and graph evidence by direct incidence."""
from itertools import combinations
import numpy as np
from r728 import tasks, PAIRS, DESIGN, Path, save, sys, json


def bits(bags):
    active = [set(combinations(bag,2)) for bag in bags]
    return [[pair in row for row in active] for pair in PAIRS]


def check(root):
    hits = []
    design = bits(DESIGN)
    assert len(set(map(tuple,design)))==15
    for seed in range(72801,72806):
        data = json.loads((root/f'{seed}.json').read_text())
        for task,(key,valid,results) in zip(tasks(seed),data,strict=True):
            rates,target,arms,order,draws,shapes,dest = task
            assert key==target
            active = {tuple(sorted((shapes[i],shapes[j]))) for i,j in combinations(range(32),2)
                      if dest[i]==dest[j]}
            assert valid==(PAIRS[key] in active)
            for bags,(clean,noisy,ideal,pick,exact) in zip(arms,results,strict=True):
                assert len(set(bags))==4
                labels = bits(bags)
                obs = [y^(u<rates[int(not y)]) for y,u in zip(labels[key],draws)]
                for code,row in ((clean,labels[key]),(noisy,obs)):
                    assert row==[bool(code&(1<<i)) for i in range(4)]
                assert ideal==next(k for k in order if labels[k]==labels[key])
                assert pick==max(order,key=lambda k:sum(a==b for a,b in zip(labels[k],obs)))
                assert exact==(pick==key or (not valid and PAIRS[pick] not in active))
                hits.append([int(ideal==key),int(pick==key),valid,valid*exact,exact])
    h = np.array(hits).reshape(25,100,15,3,5)
    d = (h[:,:,:,2:3,1]-h[:,:,:,:2,1]).mean(2)
    rng = np.random.default_rng(72899)
    draws = []
    for _ in range(100):
        draws.extend(d[np.arange(25)[:,None],rng.integers(100,size=(100,25,100))].mean((1,2)))
    lo,hi = np.quantile(draws,[.0125,.9875],axis=0)
    status = ('UNCERTAIN' if (lo==hi).any() else 'PASS' if min(lo)>=.10
              else 'FAIL' if min(hi)<.10 else 'UNCERTAIN')
    report = dict(hits=h.sum((0,1,2)).tolist(),delta=d.mean((0,1)).tolist(),
                  flips=[(d0==i).sum((0,1,2)).tolist() for d0 in [h[:,:,:,2:3,1]-h[:,:,:,:2,1]]
                         for i in (1,-1,0)],interval=[lo.tolist(),hi.tolist()],status=status)
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
