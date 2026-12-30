"""Audit reachability and paired savings at two cost boundaries."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from r616 import load_db,pools,schedule,sequence,streams,seeds,arms
from check_r612 import oracle


def verify_answers(root,archive,seeds):
    lemmas,graph,_ = load_db(archive)
    bins = pools(graph)[1]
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
    for s,row in zip(seeds,rows,strict=True):
        k,edits = schedule(bins,s)
        assert s==row['seed'] and k==row['hub']
        assert len({u for batch in edits for u,_,_ in batch})==1024
        for batch,out,removed in zip(streams(keys,s),row['output'],edits,strict=True):
            current = oracle(lemmas,graph,removed) if removed else original
            for (v,words),encoded in zip(batch,out,strict=True):
                table = tables[v]
                expected = bytes(table[current[w]] for w in words)
                assert len(words)==4096 and expected.hex()==encoded
    return rows


def audit(root,archive):
    rows = verify_answers(root,archive,seeds)
    report = {}
    total,maintenance = {},{}
    for arm in arms:
        setup = np.array([r[arm]['setup'] for r in rows])/1e6
        times = np.array([r[arm]['times'] for r in rows])/1e6
        edits = np.array([r[arm]['edit_ns'] for r in rows])/1e6
        assert times.shape==(12,4,3) and edits.shape==(12,4,2)
        assert times.min()>0 and edits.min()>=0 and np.all(times[:,:,1]>times[:,:,0]+edits.sum(2))
        total[arm] = setup[:,0]+times[:,:,1].sum(1)
        maintenance[arm] = edits[:,:,1].sum(1)
        report[arm] = dict(mean_ms=total[arm].mean(),maintenance_ms=maintenance[arm].mean(),
                           range_ms=np.quantile(total[arm],[0,.5,1]).tolist(),
                           cpu_ms=(setup[:,1]+times[:,:,2].sum(1)).mean(),
                           peak_kib=np.median([r[arm]['kib'][-1][-1] for r in rows]))
    for key,values,target in [('total',total,.01),('maintenance',maintenance,.10)]:
        d = 1-values['local']/values['stump']
        rad = t.ppf(.9875,11)*d.std(ddof=1)/np.sqrt(12)
        lo,hi = d.mean()-rad,d.mean()+rad
        report[key] = dict(ci=[lo,d.mean(),hi],
                           status='PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN')
    print(report)
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
