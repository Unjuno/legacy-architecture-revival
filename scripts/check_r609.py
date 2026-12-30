"""Check answers by forward ancestor sets and estimate paired savings."""
from functools import lru_cache
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t
from r609 import seeds, controls, load_db, plan


def audit(root,archive):
    lemmas,graph,_ = load_db(archive)
    keys = sorted(lemmas)
    @lru_cache(None)
    def closure(u):
        return {u}.union(*(closure(v) for v in graph[u]))

    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    mapping = {(r['seed'],r['n']):r for r in rows}
    assert len(rows)==len(mapping)==24
    report = {}
    intervals = []
    for n,control in controls.items():
        stats = report[str(n)] = {}
        subset = [mapping[s,n] for s in seeds]
        for r in subset:
            assert r['mode']=='online'
            for (targets,words),out in zip(plan(keys,r['seed'],n,'online'),r['output'],strict=True):
                ids = [lemmas[w][0] for w in targets]
                for word,b in zip(words,bytes.fromhex(out),strict=True):
                    reached = set().union(*(closure(u) for u in lemmas[word]))
                    assert b==sum(16>>i for i,v in enumerate(ids) if v in reached)
        totals = {}
        for arm in [control,'memo']:
            raw = np.array([r[arm][0] for r in subset])/1e6
            assert raw.shape==(12,3,4) and raw.min()>0
            assert (raw[:,:,0]+raw[:,:,1]<raw[:,:,2]).all()
            totals[arm] = np.median(raw[:,:,2],axis=1)
            stats[arm] = dict(mean_ms=np.median(raw,axis=1).mean(0).tolist(),
                              range_ms=np.quantile(raw,[0,.5,1],axis=(0,1)).tolist(),
                              median_kib=np.median([r[arm][2] for r in subset],axis=0).tolist())
            print(n,arm,stats[arm]['mean_ms'],stats[arm]['median_kib'])
        savings = 1-totals['memo']/totals[control]
        rad = t.ppf(.9875,11)*savings.std(ddof=1)/np.sqrt(12)
        ci = [savings.mean()-rad,savings.mean(),savings.mean()+rad]
        intervals.append(ci)
        stats['saving'] = ci
        print(ci)
    report['status'] = ('PASS' if min(v[0] for v in intervals)>=.1 else
                        'FAIL' if min(v[2] for v in intervals)<.1 else 'UNCERTAIN')
    print(report['status'])
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
