"""Reconstruct ordinal maps from frozen weights and replay every proof."""
import json
import sys
from pathlib import Path
import numpy as np
from check_r555 import audit
from r556 import pairs,draw,training,arms,executor,summary,fits


def inputs(run):
    return {tuple(x.tobytes() for x in draw(seed,j,1)[:3])
            for seed in range(run*100+1,run*100+5) for j in range(256)}


def check(root):
    log = json.loads((root/'training.json').read_text())
    assert np.array_equal(training(),log['counts_sums'])
    assert len(inputs(555)|inputs(556))==2048
    assert list(log['fits'])==fits
    for fit in log['fits'].values():
        a,b,c,d = map(np.array,fit['weights'])
        scores = np.maximum(np.array(pairs)/23@a+c,0)@b+d
        assert np.isfinite(scores).all()
        table = fit['table']
        def projected(pair):
            p,s = pair
            return max(v.item() for (i,j),v in zip(pairs,scores) if i<=p and j>=s),p,-s
        for idx,(p,s) in enumerate(sorted(pairs,key=projected)):
            assert table[p][s]==idx
            assert all(table[i][j]<idx for i,j in pairs if i<p and j>s)
    audit(root,556,arms,executor(log),summary)


if __name__=='__main__':
    check(Path(sys.argv[1]))
