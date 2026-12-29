"""Forward reachability audit and stale-index counterfactual for R612."""
from functools import lru_cache
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t
from r612 import seeds, streams, arms, load_db, cuts, sequence


def oracle(lemmas,graph,removed,sequence=sequence):
    # A distinct bit for each target across all versions.
    targets = sorted({w for v in sequence for w in v})
    ids = {lemmas[w][0]:1<<i for i,w in enumerate(targets)}
    assert len(ids)==len(targets)
    skips = {u:i for u,parents,i in removed}
    @lru_cache(None)
    def reach(u):
        flags = ids.get(u,0)
        for i,v in enumerate(graph[u]):
            if skips.get(u)!=i:
                flags |= reach(v)
        return flags
    result = {}
    for word,offsets in lemmas.items():
        value = 0
        for u in offsets:
            value |= reach(u)
        result[word] = value
    reach.cache_clear()
    return result


def audit(root,archive):
    lemmas,graph,_ = load_db(archive)
    keys = sorted(lemmas)
    targets = sorted({w for v in sequence for w in v})
    tables = {}
    for v in sequence:
        positions = [targets.index(w) for w in v]
        tables[tuple(v)] = bytes(sum(16>>i for i,k in enumerate(positions) if flag&(1<<k))
                                 for flag in range(1<<len(targets)))
    original = oracle(lemmas,graph,[])
    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    errors = []
    for s,row in zip(seeds,rows,strict=True):
        assert s==row['seed']
        edits = cuts(graph,s)
        assert len({u for batch in edits for u,_,_ in batch})==1024
        for j,(batch,out,removed) in enumerate(zip(streams(keys,s),row['output'],edits,strict=True)):
            current = oracle(lemmas,graph,removed) if removed else original
            for k,((v,words),encoded) in enumerate(zip(batch,out,strict=True)):
                table = tables[v]
                expected = bytes(table[current[w]] for w in words)
                assert len(words)==4096 and expected.hex()==encoded
                stale = bytes(table[original[w]] for w in words)
                a,b = (np.frombuffer(value,dtype=np.uint8) for value in (expected,stale))
                assert not np.any(a & ~b)
                extra = [int(np.count_nonzero((b & ~a) & (16>>i))) for i in range(5)]
                errors.append(dict(seed=s,stream=j,segment=k,wrong=int(np.count_nonzero(a!=b)),
                                   extra=extra,missing=[0]*5))
    wrong = sum(e['wrong'] for e in errors)
    assert wrong>0 and all(e['wrong']==0 for e in errors if e['stream'] in (0,3))
    report = dict(stale_wrong=wrong,stale_bits=sum(sum(e['extra']) for e in errors))
    print(report)
    totals = {}
    for arm in arms:
        setup = np.array([r[arm]['setup'] for r in rows])/1e6
        times = np.array([r[arm]['times'] for r in rows])/1e6
        edits = np.array([r[arm]['edit_ns'] for r in rows])/1e6
        assert times.shape==(12,4,3) and edits.shape==(12,4,2)
        assert times.min()>0 and edits.min()>=0 and np.all(times[:,:,1]>times[:,:,0]+edits.sum(2))
        totals[arm] = setup[:,0]+times[:,:,1].sum(1)
        report[arm] = dict(setup_ms=setup[:,0].mean(),edit_ms=edits.sum(1).mean(0).tolist(),
                           target_ms=times[:,:,0].sum(1).mean(),mean_ms=totals[arm].mean(),
                           range_ms=np.quantile(totals[arm],[0,.5,1]).tolist(),
                           cpu_ms=(setup[:,1]+times[:,:,2].sum(1)).mean(),
                           peak_kib=np.median([r[arm]['kib'][-1][-1] for r in rows]))
        print(arm,report[arm])
    for ref in ('rebuild','memo'):
        d = 1-totals['repair']/totals[ref]
        rad = t.ppf(.9875,11)*d.std(ddof=1)/np.sqrt(12)
        lo,hi = d.mean()-rad,d.mean()+rad
        report['vs_'+ref] = dict(ci=[lo,d.mean(),hi],
                                 status='PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN')
        print(ref,report['vs_'+ref])
    for name,record in [('report',report),('stale',errors)]:
        path = root/(name+'.json')
        if path.exists():
            assert json.loads(path.read_text())==record
        else:
            path.write_text(json.dumps(record,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
