"""Exercise duplicate markers, cycles, empty graphs and repeated queries."""
from r798 import answer,acquire,truth,modes,cases,label_map
from r799 import build,arms
from check_r798 import independent_accepts,independent_collisions
from experiments.faustus_minimal.boolean_queries import collision
from experiments.faustus_minimal.reverse_queries import incoming,reverse
from experiments.faustus_minimal.indexed_forward import outgoing,forward
from experiments.faustus_minimal.column_queries import answer_columns
from experiments.faustus_minimal.source_masks import compile_sources

def test_bits():
    for x in range(16):
        for y in range(16):
            assert collision(x,y)==any(i!=j and x>>i&1 and y>>j&1
                                       for i in range(4) for j in range(4))


def test_reuse():
    runners = [build(m) for m in arms]
    table = acquire()
    for _,g,_,_ in list(cases([80000]))[:4:2]:
        q = [(t,l) for t in g for l in label_map(table)]*2
        for origins in ({},{3:0},{3:0,7:0},{3:0,7:0,12:1}):
            for graph in (g,{t:[] for t in g}):
                hits = {(t,l) for t,_,_,l in independent_collisions(independent_accepts(graph,origins))}
                expected = [x in hits for x in q]
                assert truth(graph,origins,q)==expected
                for persistent in (False,True):
                    run = compile_sources(graph,table,persistent)
                    assert run(origins,q)==expected
                    assert not any(run({},q))
                    assert run(origins,q)==expected
                assert reverse(incoming(graph),origins,q,table)==expected
                assert forward(outgoing(graph),origins,q,table)==expected
                for dense,lazy in ((False,False),(True,False),(True,True)):
                    assert answer_columns(graph,origins,q,table,dense,lazy)==expected
                for run in runners:
                    assert run(graph,origins,q)==expected
                for mode in modes:
                    assert answer(graph,origins,q,table,mode)==expected


if __name__=='__main__':
    test_bits()
    test_reuse()
