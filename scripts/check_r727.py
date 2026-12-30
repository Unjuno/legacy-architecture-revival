"""Independent occupancy replay and conditional episode bootstrap."""
from collections import Counter
import numpy as np
from r727 import SIZES, PAIRS, Path, json, random, save, sys


def check(root):
    trials,wrong = [],[]
    for seed in range(72701,72706):
        rng = random.Random(seed)
        raw = json.loads((root/f'{seed}.json').read_text())
        prior = json.loads(Path(f'results/r726/{seed-100}.json').read_text())
        assert len(raw)==300
        for (routes,t),(keys,shapes,_) in zip(raw,prior,strict=True):
            assert routes==[rng.randrange(64) for _ in range(32)]
            wrong.append(keys[0]!=keys[-1])
            for size,arms in zip(SIZES,t,strict=True):
                counts = Counter((r%size,s) for r,s in zip(routes,shapes,strict=True))
                occupied = []
                for k,(_,_,_,n) in zip(keys,arms,strict=True):
                    a,b = PAIRS[k]
                    pairs = []
                    for hub in range(size):
                        x,y = counts[hub,a],counts[hub,b]
                        pairs.append(x*y if a!=b else x*(x-1)//2)
                    assert sum(pairs)==n
                    occupied.append({i for i,c in enumerate(pairs) if c})
                for k,p,(flag,local,exact,_) in zip(keys,occupied,arms):
                    assert flag==(bool(p)==bool(occupied[-1]))
                    assert local==(p==occupied[-1])
                    assert exact==(k==keys[-1] or (not p and not occupied[-1]))
            trials.append(t)
    h = np.array(trials)
    assert h.shape==(1500,4,5,4) and sum(wrong)==820
    gap = h[:,:,0,0]-h[:,:,0,2]
    def group(x):
        return np.array(x).reshape(5,2,25,6).transpose(0,2,1,3).reshape(125,12)
    denom = group(wrong)
    num = group(gap[:,0]-gap[:,2])*denom
    rng = np.random.default_rng(72799)
    draws = []
    for _ in range(100):
        idx = (np.arange(125)[:,None],rng.integers(12,size=(100,125,12)))
        assert denom[idx].sum((1,2)).min()>0
        draws.extend(num[idx].sum((1,2))/denom[idx].sum((1,2)))
    lo,hi = np.quantile(draws,[.025,.975])
    status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.30 else 'FAIL' if hi<.30 else 'UNCERTAIN')
    valid = h[:,:,-1,3]>0
    report = dict(totals=h.sum(0).tolist(),nonempty=valid.sum(0).tolist(),
                  conditional=(h*valid[:,:,None,None]).sum(0).tolist(),
                  hidden=gap[wrong].sum(0).tolist(),delta=num.sum()/denom.sum(),
                  interval=[lo,hi],status=status)
    print({**report,'totals':h.sum(0)[:,0].tolist(),'conditional':(h*valid[:,:,None,None]).sum(0)[:,0].tolist()})
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
