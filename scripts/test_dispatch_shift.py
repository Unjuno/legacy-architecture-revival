"""Independent fixture conservation and dispatch checks."""
from collections import Counter
from r804 import workloads,cases,degrees
from r805 import fit,fixed
from r806 import stream,choose


def test_shift():
    original = {(s,d):g for (s,j,d,n),g,_,_ in cases(range(80401,80417),degrees) if j==0 and n==2}
    for (seed,d,n,h,t),g,o,q in workloads(80401):
        def payload(graph):
            return Counter(e for edges in graph.values() for e in edges)
        assert payload(g)==payload(original[seed,d])
        assert Counter(map(len,g.values()))=={d//2:24,5*d//2:8}
        assert len(set(o.values()))==n
        assert all((len(g[x])>16)==h for x in o.values())
        assert all((len(g[x])>16)==t for x,_ in q)
        assert len(set(q))==24
    assert set(fit().values())<=set(fixed)


def test_orders():
    pairs = iter(stream())
    for (_,g,o,q),(_,g2,p,r) in zip(pairs,pairs,strict=True):
        assert (g,o,q)==(g2,p,r)
        assert set(o)==set(range(len(o)))
        for m in ('hand','sum','single'):
            assert (choose(m,g,o,q,{})==choose(m,g,p,r,{}))==(m!='single')


if __name__=='__main__':
    test_shift()
    test_orders()
