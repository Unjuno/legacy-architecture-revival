"""Verify exact edge multiplicity, restoration and alternate-parent behavior."""
from collections import Counter
from pathlib import Path
import sys

from r612 import cuts, intervention, seeds, load_db
from r607 import Sets


def verify(graph,schedule):
    original = graph.copy()
    engine = Sets({},graph)
    update = intervention(schedule,True)
    for j,removed in enumerate(schedule):
        update(j,engine,graph)
        expected = Counter((u,p) for u,parents in original.items() for p in parents)
        for u,parents,i in removed:
            expected[u,parents[i]] -= 1
        assert all(v>=0 for v in expected.values())
        assert Counter((u,p) for u,parents in graph.items() for p in parents)==expected
        assert Counter((u,p) for p,children in engine.children.items() for u in children)==expected
    assert graph==original


def diamond():
    graph = {'a':(), 'b':('a',), 'c':('a',), 'd':('b','c'), 'e':('d','d')}
    lemmas = {u:(u,) for u in graph}
    schedule = [[],[('d',graph['d'],0)],[('e',graph['e'],1)],[]]
    verify(graph,schedule)
    engine = Sets(lemmas,graph)
    apply = intervention(schedule,True)
    for j,answer in enumerate([31,23,31,31]):
        apply(j,engine,graph)
        engine.previous = []
        engine.update(list(lemmas),False)
        assert engine.query('e')==answer


if __name__=='__main__':
    diamond()
    _,graph,_ = load_db(Path(sys.argv[1]))
    for seed in seeds:
        verify(graph,cuts(graph,seed))
    print('48 forward and reverse edge multisets, all rollbacks and diamond paths verified')
