"""Prove stopping sufficiency by recomputing closure from each transcript."""
import json
from pathlib import Path
import sys
from check_r553 import guaranteed
from r551 import draw
from r554 import cached,report

root = Path(sys.argv[1])
data = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
for idx,r in enumerate(data):
    assert (r['seed'],r['trial'])==(55401+idx//256,idx%256)
    rows,d,g,qs,ranks = draw(r['seed'],r['trial'],1)
    rows,d,g,rank = rows.tolist(),d.tolist(),g.tolist(),ranks[0].tolist()
    order = sorted(range(24),key=rank.__getitem__)
    gold = max(range(64),key=lambda k:tuple((g[k]>>i&1)*d[i] for i in order))
    assert gold==r['gold']
    for method,job in r['jobs'].items():
        stream = iter(job['calls'])
        def answer(a,b):
            code = next(stream)
            assert tuple(sorted((a,b))) in qs
            assert code==2*(24*a+b)+int(rank[a]<rank[b])
            return code%2
        assert cached(rows,d,g,answer,method)==job['winner']==gold
        assert next(stream,None) is None and guaranteed(rows,job['calls'],d,g,gold)
    calls = r['jobs']['proof']['calls']
    assert r['jobs']['cached_balanced']['calls'][:len(calls)]==calls
    if calls:
        assert not guaranteed(rows,calls[:-1],d,g,gold)
assert report(data)==json.loads((root/'report.json').read_text())
print('6144 sufficient transcripts, 1024 earliest stops verified')
