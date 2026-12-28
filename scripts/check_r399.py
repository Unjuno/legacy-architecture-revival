"""Independent permutation and signed support audit on R395 logs."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r397 import verify,report
from check_r398 import training_scale


def auxiliary(a,r,blocks,i):
    raw = blocks[i][0]
    if a=='M':
        return np.zeros_like(raw)
    if a=='E':
        return raw
    if a in 'PZ':
        return np.abs(blocks[i-int(a=='Z')][0])
    assert a=='T'
    trace = next(z for z in r['runs'] if z['arm']=='H')['trace']
    ids = np.array(trace)[:,0]
    rng = random.Random(r['key']+399000000)
    result = np.zeros_like(raw)
    for group in np.split(ids,[24,36,42]):
        perm = rng.sample(range(len(group)),len(group))
        result[group] = raw[group[perm]]
        assert result[group].sum()==raw[group].sum()
    assert np.array_equal(np.abs(result),np.abs(raw))
    return result


def check(root):
    scale = json.loads((root/'meta.json').read_text())['scale']
    assert abs(scale-training_scale())<1e-12
    for seed in range(39701,39704):
        for a in 'ME':
            name = f'{seed}{a}.npz'
            with np.load(root/name) as actual, np.load(Path('results/r398')/name) as old:
                assert all(np.array_equal(old[k],actual[k]) for k in old.files)
    arms = 'MEPTZ'
    records = list(verify(root,arms=arms,scale=scale,auxiliary_fn=auxiliary))
    summary = report(records,arms=arms,seed=399,tests=[
        ('P','M',-.01),('P','E',.01),('E','T',.01)])
    with gzip.open(root/'audit.jsonl.gz','xt') as out:
        for r in records:
            print(json.dumps(r),file=out)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)


if __name__=='__main__':
    check(Path(sys.argv[1]))
