"""Verify transcripts, actual gold and sufficiency of the disclosed facts."""
from pathlib import Path
import json
import sys
import numpy as np
from r553 import describe,execute
from r551 import draw


def guaranteed(rows,calls,d,g,w):
    # A rival can win a pairwise comparison if its preferred field
    # can be placed first in the induced order of differing fields.
    pred = [0]*24
    for row in rows:
        for a,b in zip(row,row[1:]):
            pred[b] |= 1<<a
    for v in calls:
        i,j = divmod(v//2,24)
        a,b = (i,j) if v%2 else (j,i)
        pred[b] |= 1<<a
    for i in range(24):
        for j in range(24):
            if pred[j]>>i&1:
                pred[j] |= pred[i]
    assert all(not (p>>i&1) for i,p in enumerate(pred))
    mask = sum(1<<i for i in range(24) if d[i]>0)
    for rival in g:
        diff = rival^g[w]
        bad = diff&(mask^g[w])
        while bad:
            bit = bad&-bad
            if not pred[bit.bit_length()-1]&diff:
                return False
            bad ^= bit
    return True


def audit(root):
    data = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(data)==4096
    for i,r in enumerate(data):
        assert (r['seed'],r['trial'])==(55301+i//1024,i%1024)
        rows,d,g,qs,ranks = draw(r['seed'],r['trial'],1)
        assert r['gold']==(((g[:,None]>>np.arange(24))&1)*d@(1<<(23-ranks[0]))).argmax()
        rows,d,g = rows.tolist(),d.tolist(),g.tolist()
        for name,job in r['jobs'].items():
            calls = iter(job['calls'])
            def ask(a,b):
                code = next(calls)
                assert divmod(code//2,24)==(a,b) and tuple(sorted((a,b))) in qs
                assert code%2==int(ranks[0,a]<ranks[0,b])
                return code%2
            winner,used = execute(rows,d,g,ask,name)
            assert next(calls,None) is None
            assert used==job['used'] and winner==job['winner']==r['gold']
            assert guaranteed(rows,job['calls'],d,g,winner)
    assert describe(data)==json.loads((root/'report.json').read_text())
    print('16384 transcripts verified, including sufficiency for every compatible order')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
