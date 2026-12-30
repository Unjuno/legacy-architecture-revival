"""Independent set DP and replay via the original 24-field probe."""
import json,sys,random
from functools import cache
from itertools import product
from pathlib import Path
from r555 import probe,insert
from r560 import pairs,summary

worlds = [tuple(2*x+seq[:i].count(x) for i,x in enumerate(seq))
          for seq in product(range(3),repeat=6) if all(seq.count(x)==2 for x in range(3))]
assert len(set(worlds))==90
all_ids = frozenset(range(90))
yes = [frozenset(k for k,o in enumerate(worlds) if o.index(i)<o.index(j)) for i,j in pairs]


@cache
def splits(s):
    return [(s&m,s-m) for m in yes if not s.isdisjoint(m) and not s<=m]


def check(r):
    g = r['group']
    winners = [max(g,key=lambda x:sum(((x>>i)&1)<<(5-j) for j,i in enumerate(o))) for o in worlds]
    @cache
    def dp(s):
        if len({winners[i] for i in s})==1:
            return 0
        return len(s)+min(dp(a)+dp(b) for a,b in splits(s))
    assert dp(all_ids)==r['opt']
    assert r['costs']==([90+dp(a)+dp(b) for a,b in splits(all_ids)] if r['opt'] else [])
    dp.cache_clear()
    p,s = [0]*24,[0]*24
    for i in (0,2,4):
        insert(p,s,i,i+1)
    pref = [sum(((x>>i)&1)<<j for j,x in enumerate(g*8)) for i in range(24)]
    def question(a):
        return None if isinstance(a,int) else pairs.index(tuple(sorted(a)))
    def replay(ids,p,s):
        a = probe(p,s,pref,'first')
        if isinstance(a,int):
            assert {winners[k] for k in ids}=={g[a%8]}
            return 0
        q = question(a)
        n = len(ids)
        i,j = pairs[q]
        for side,u,v in [(ids&yes[q],i,j),(ids-yes[q],j,i)]:
            assert side
            pp,ss = p.copy(),s.copy()
            insert(pp,ss,u,v)
            n += replay(side,pp,ss)
        return n
    assert replay(all_ids,p,s)==r['repeat']
    q = question(probe(p,s,pref,'first'))
    assert q==r['q']
    allowed = set()
    for o in worlds:
        w = winners[worlds_index[o]]
        for i in o:
            rival = next((x for x in g if (x>>i&1)>(w>>i&1) and not (x^w)&p[i]),None)
            if rival is not None:
                j = next(k for k in o if (w>>k&1)>(rival>>k&1) and not (p[i]|s[i])>>k&1)
                allowed.add(pairs.index(tuple(sorted((i,j)))))
                break
    assert sorted(allowed)==r['allowed']
    assert r['best']==min((r['costs'][i] for i in allowed),default=0)
    assert r['first']==(r['costs'][q] if allowed else 0)
    assert r['repeat']>=r['first']>=r['best']>=r['opt']


worlds_index = {o:k for k,o in enumerate(worlds)}
if __name__=='__main__':
    root = Path(sys.argv[1])
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for k,r in enumerate(rows):
        if k%128==0:
            rng = random.Random(56001+k//128)
        assert (r['seed'],r['j'],r['group'])==(56001+k//128,k%128,rng.sample(range(64),8))
        check(r)
    assert summary(rows)==json.loads((root/'report.json').read_text())
    print(len(rows),'verified')
