"""Audit tree data without using generated actions as a truth source."""
import sys,json,random
from pathlib import Path
from check_r560 import worlds,check,pairs
from r561 import summary


def inspect(tree,orders,g):
    assert orders
    if type(tree) is int:
        assert tree in g
        for o in orders:
            assert tree==max(g,key=lambda x:tuple(x>>i&1 for i in o))
        return 0,0
    assert type(tree) is list and len(tree)==3
    q,left,right = tree
    assert type(q) is int and 0<=q<len(pairs)
    i,j = pairs[q]
    a,b = inspect(left,[o for o in orders if o.index(i)<o.index(j)],g)
    c,d = inspect(right,[o for o in orders if o.index(i)>o.index(j)],g)
    return a+c+1,b+d+len(orders)


if __name__=="__main__":
    root = Path(sys.argv[1])
    seen = {tuple(sorted(json.loads(line)['group'])) for line in
            Path('results/r560/runs.jsonl').read_text().splitlines()}
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for k,r in enumerate(rows):
        if k%128==0:
            rng = random.Random(56101+k//128)
        g = rng.sample(range(64),8)
        while tuple(sorted(g)) in seen:
            g = rng.sample(range(64),8)
        seen.add(tuple(sorted(g)))
        assert (r['seed'],r['j'],r['group'])==(56101+k//128,k%128,g)
        check(r)
        assert set(r['jobs'])=={'entropy','fit0','fit1','fit2'}
        for job in r['jobs'].values():
            assert inspect(job['tree'],worlds,g)==(job['nodes'],job['calls'])
            assert job['calls']>=r['opt']
    assert summary(rows)==json.loads((root/'report.json').read_text())
    print(len(rows)*4,'trees verified')
