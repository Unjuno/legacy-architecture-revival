"""Independent beta-integral and pair-set replay, then paired bootstrap."""
from itertools import combinations
import json
from pathlib import Path
import sys
import numpy as np
from check_r709 import replay, PAIRS, save
from r710 import panels


def check(root):
    hits, timings = [], []
    for seed in range(71001,71006):
        data = json.loads((root/f'{seed}.json').read_text())
        for (batch,rates,bags),(out,times) in zip(panels(seed),data,strict=True):
            w,rows = replay(batch,0,rates)
            assert len(out)==3
            for m,(k,keys,fired) in enumerate(out):
                assert k==(0 if m==0 else w.argmax())
                assert len(keys)==len(fired)==20
                for i,(target,seen,order) in enumerate(batch[32:]):
                    assert all(bags[i]!=r[0] for r in seen)
                    key = max(order,key=rows[[1,3,2][m],i].__getitem__)
                    pairs = set(combinations(bags[i],2))
                    assert key==keys[i] and fired[i]==(PAIRS[key] in pairs)
                    hits.append([int(key==target),int(fired[i]==(PAIRS[target] in pairs))])
            timings.append(times)
    h = np.array(hits).reshape(750,3,20,2)
    t = np.array(timings)
    assert t.shape==(750,3,3,3) and t.min()>0
    ns = np.median(t.sum(3),axis=2)
    diff = h[:,1]-h[:,2]
    stats = np.column_stack([diff[:,:,0].mean(1),ns[:,1:]]).reshape(125,6,3)
    rng = np.random.default_rng(71099)
    samples = []
    for _ in range(100):
        a,b,c = stats[np.arange(125)[:,None],rng.integers(6,size=(100,125,6))].mean((1,2)).T
        samples.extend(zip(a,b/c))
    lo,hi = np.quantile(samples,[.0125,.9875],axis=0)
    status = ('UNCERTAIN' if (lo==hi).any() else
              'PASS' if lo[0]>=-.01 and hi[1]<=.90 else
              'FAIL' if hi[0]<-.01 or lo[1]>.90 else 'UNCERTAIN')
    report = dict(hits=h.sum((0,2)).tolist(),flips=[(diff==i).sum((0,1)).tolist() for i in (1,-1,0)],
                  mean_ns=ns.mean(0).tolist(),stage_medians_ns=np.median(t,axis=(0,2)).tolist(),
                  range_ns=[ns.min(0).tolist(),ns.max(0).tolist()],median_ns=np.median(ns,0).tolist(),
                  delta=diff[:,:,0].mean(),ratio=ns[:,1].mean()/ns[:,2].mean(),
                  interval=[lo.tolist(),hi.tolist()],status=status)
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
