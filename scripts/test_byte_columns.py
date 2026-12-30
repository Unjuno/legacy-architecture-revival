"""Exact order, repeated edges, endpoints at the one-byte limit and cycles."""
from check_r828 import projection
from r828 import arms,builder,truth,acquire
from r798 import label_map
from experiments.faustus_minimal.column_queries import immutable_columns


def test_layouts(methods=arms):
    graph = {i:[] for i in range(256)}
    graph[255] = [('I',False,0)]*130+[('X',True,0)]
    graph[0] = [('D',False,0),('I',False,0),('S',False,255)]
    graph[128] = [('I',False,0),('F',True,255)]
    projection(graph,methods)
    q = [(v,label) for label in label_map(acquire()) for v in (0,128,255)]
    runs = [builder(graph,m) for m in methods]
    for o in ({},{0:255},{0:255,1:255},{0:128,1:255},{0:0,1:255,2:128}):
        expected = truth(graph,o,q)
        assert all(run(o,q)==expected for run in runs)
    graph[256] = []
    try:
        immutable_columns(graph,'bytes')
    except ValueError:
        return
    raise AssertionError('byte domain not enforced')


if __name__=='__main__':
    test_layouts()
