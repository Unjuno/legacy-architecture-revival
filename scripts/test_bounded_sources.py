"""Exercise empty payloads, duplicate starts, eviction and one-slot sessions."""
from itertools import product
from r824 import acquire,compile_sources,compile_bounded
from r798 import cases,truth,label_map


def test_cache():
    table = acquire()
    decisions = {key:key[1] for key in product(range(4),(False,True),(False,True))}
    for (_,j,d,n),g,_,q in cases([82500]):
        if j or n!=2:
            continue
        queries = [(t,label) for t in g for label in label_map(table)]
        for policy in ('immediate','second','label','learned','fifo'):
            events = []
            if policy=='fifo':
                run = compile_sources(g,table,lazy=True,capacity=1,audit=events)
            else:
                run = compile_bounded(g,table,1,policy,decisions,events)
            for origins in ({},{7:3},{2:3,5:3},{1:0,4:0,8:2},{}):
                requests = queries+queries[::-1]+q
                assert run(origins,requests)==truth(g,origins,requests)
            assert max(r[2] for r in events)==1 and any(r[1] for r in events)


if __name__=='__main__':
    test_cache()
