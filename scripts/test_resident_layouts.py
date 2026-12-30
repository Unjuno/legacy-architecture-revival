"""Exercise graph lifetime separately from retained RSS and the Python allocator."""
import gc
import weakref
from r833 import arms,fixture
from r829 import labels,acquire,compile_sources
from r798 import truth


class Graph(dict):
    pass


class Edges(list):
    pass


def test_lifetime():
    table = acquire()
    for level in (0,25,75):
        data,o,q = fixture(83300,0,labels(table),level=level)
        graph = Graph((u,Edges(edges)) for u,edges in data.items())
        del data
        refs = [weakref.ref(graph),*(weakref.ref(edges) for edges in graph.values())]
        runs = [compile_sources(graph,table,lazy=True,layout=layout)
                for layout in (None,*arms[1:])]
        # Check a second, previously unqueried target set after releasing inputs.
        other = [((target+1)%384,label) for target,label in q]
        answers = truth(graph,o,other)
        first = truth(graph,o,q)
        assert all(run(o,q)==first for run in runs)
        del graph
        gc.collect()
        assert all(ref() is None for ref in refs)
        assert all(run(o,other)==answers for run in runs)


if __name__=='__main__':
    test_lifetime()
