"""Independent lexical closure and paired R610 cost audit."""
from functools import lru_cache
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from r610 import load_db, streams, seeds, methods


def audit(root,archive):
    lemmas,graph,_ = load_db(archive)
    keys = sorted(lemmas)

    @lru_cache(None)
    def closure(u):
        return {u}.union(*(closure(p) for p in graph[u]))

    @lru_cache(None)
    def gold(word,targets):
        reached = set().union(*(closure(u) for u in lemmas[word]))
        return sum(16>>i for i,w in enumerate(targets) if lemmas[w][0] in reached)

    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    for seed,row in zip(seeds,rows,strict=True):
        assert seed==row['seed']
        for batches,out in zip(streams(keys,seed),row['output'],strict=True):
            assert len(batches)==17
            for (targets,words),encoded in zip(batches,out,strict=True):
                assert len(set(words))==4096
                assert bytes(gold(w,targets) for w in words).hex()==encoded

    report = {}
    totals = {}
    for arm in methods:
        setup = np.array([r[arm]['setup'] for r in rows])/1e6
        times = np.array([r[arm]['times'] for r in rows])/1e6
        memory = np.array([r[arm]['kib'] for r in rows])
        assert setup.shape==(12,2) and times.shape==(12,4,3) and memory.shape==(12,6,3)
        assert setup.min()>0 and times.min()>0 and (times[:,:,0]<times[:,:,1]).all()
        charged = times[:,:,1].cumsum(axis=1)+setup[:,0,None]
        totals[arm] = dict(resident=times[:,:,1].sum(1),charged=charged[:,-1])
        report[arm] = dict(setup_ms=setup.mean(0).tolist(),stream_ms=times.mean(0).tolist(),
                           total_ms=charged.mean(0).tolist(),median_kib=np.median(memory,axis=0).tolist(),
                           range_ms=np.quantile(charged,[0,.5,1],axis=0).tolist())
        print(arm,setup.mean(0),times.sum(1).mean(0),charged.mean(0),np.median(memory[:,-1],0))
    for k in ('resident','charged'):
        delta = 1-totals['sets'][k]/totals['memo'][k]
        rad = t.ppf(.9875,11)*delta.std(ddof=1)/np.sqrt(12)
        lo,hi = delta.mean()-rad,delta.mean()+rad
        report[k] = dict(interval=[lo,delta.mean(),hi],wins=int(sum(delta>0)),
                         status='PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN')
        print(k,report[k])
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
