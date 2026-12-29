"""Independent set recursion with direct R561 histogram construction."""
import math,json,sys
from collections import Counter
from functools import cache
from pathlib import Path
from check_r560 import worlds,yes,all_ids,pairs
from r560 import orders
from r562 import report,tasks


@cache
def options(s):
    return [(q,s&m,s-m) for q,m in enumerate(yes) if s&m and s-m]


def check(r):
    y = [max(r['group'],key=lambda x:tuple(x>>i&1 for i in o)) for o in worlds]
    collision = False

    @cache
    def feat(s):
        c = Counter(y[i] for i in s)
        n = len(s)
        h = n*math.log2(n)-sum(k*math.log2(k) for k in sorted(c.values()))
        return (n,len(c),h,max(c.values())),set(c)

    @cache
    def dp(s):
        nonlocal collision
        if len(feat(s)[1])==1:
            return 0,0,{}
        scores = {}
        costs = {}
        for q,a,b in options(s):
            x,u = feat(a)
            z,v = feat(b)
            key = (sum(i%2 for i in pairs[q]),len(u&v),min(x,z),max(x,z))
            l,h = dp(a),dp(b)
            scores[q] = key,l[0]+h[0]
            costs.setdefault(key,[]).append((l[0]+h[0],l[1]+h[1]))
        collision |= any(len({t[0] for t in group})>1 for group in costs.values())
        return (len(s)+min(v for _,v in scores.values()),
                len(s)+min(group[0][1] for group in costs.values()),scores)

    assert dp(all_ids)[:2]==(r['opt'],r['bound'])
    assert collision==bool(r['witness'])
    if collision:
        mask,i,a,j,b = r['witness'][0]
        s = frozenset(worlds.index(o) for k,o in enumerate(orders) if mask>>k&1)
        scores = dp(s)[2]
        assert scores[i][0]==scores[j][0] and scores[i][1]==a and scores[j][1]==b and a!=b
    dp.cache_clear()
    feat.cache_clear()


if __name__=='__main__':
    root = Path(sys.argv[1])
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for r,t in zip(rows,tasks(),strict=True):
        assert all(r[k]==t[k] for k in ('seed','j','group'))
        check(r)
    assert dict(replay=report(rows[:512]),fresh=report(rows[512:]))==json.loads((root/'report.json').read_text())
    print(len(rows),'verified')
