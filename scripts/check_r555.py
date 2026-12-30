"""Check winner certificates independently of policy replay."""
import json
import sys
from pathlib import Path
from r551 import draw
from r555 import names,solve,report
from check_r553 import guaranteed


def audit(root,run=555,arms=names,policy=solve,summarize=report,skip=('cached_skip',)):
    data = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for idx,r in enumerate(data):
        assert (r['seed'],r['trial'])==(100*run+1+idx//256,idx%256)
        rows,d,g,qs,ranks = draw(r['seed'],r['trial'],1)
        rows,d,g,rank = rows.tolist(),d.tolist(),g.tolist(),ranks[0].tolist()
        order = sorted(range(24),key=rank.__getitem__)
        gold = max(range(64),key=lambda k:tuple((g[k]>>i&1)*d[i] for i in order))
        assert gold==r['gold'] and set(r['jobs'])==set(arms)
        for method,job in r['jobs'].items():
            stream = iter(job['calls'])
            def answer(a,b):
                code = next(stream)
                assert tuple(sorted((a,b))) in qs
                assert code==2*(24*a+b)+int(rank[a]<rank[b])
                return code%2
            assert policy(rows,d,g,answer,method)==job['winner']==gold
            assert next(stream,None) is None and guaranteed(rows,job['calls'],d,g,gold)
            if method not in skip and job['calls']:
                assert not guaranteed(rows,job['calls'][:-1],d,g,gold)
    assert summarize(data,arms)==json.loads((root/'report.json').read_text())
    print(len(data)*len(arms),'verified')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
