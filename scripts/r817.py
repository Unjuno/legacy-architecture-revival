"""R817 full cold latency and separate Python allocation passes."""
import tracemalloc
from r814 import Path,sys,json,np,base,measure,execute as old,fixed,choose as route,replay
from r810 import stream as mixed
from r812 import acquire,filtered_incoming
from experiments.faustus_minimal.column_queries import answer_columns,compile_columns

arms = (*fixed,'pooled','sparse','dense')


def stream():
    return mixed(81701,96)


def frozen():
    data = json.loads((base/'r814/policy.json').read_text())
    return {(d,n,b,s):row for d,n,b,s,row in data['entries'] if s==1}


def choose(m,g,o,q,table):
    return route(m,g,o,q,table) if m=='pooled' else m


def execute(m,g,o,q,table):
    if m in ('dense','sparse'):
        return answer_columns(g,o,q,acquire(),m=='dense')
    return old(m,g,o,q,table)


def verify_index(g):
    assert set(g)==set(range(len(g)))
    assert all(type(inv) is bool and v in g for edges in g.values() for _,inv,v in edges)
    expected = filtered_incoming(g)
    for dense,lazy in ((True,False),(False,False),(True,True)):
        channels,_ = compile_columns(g,dense,lazy)
        actual = {}
        for inv,group in zip((False,True),channels):
            for link,column in group.items():
                for v,neighbors in (enumerate(column) if dense else column.items()):
                    if neighbors:
                        actual[v,link,inv] = neighbors
        assert actual==expected


def allocation(root,source,methods,table,runner):
    with (root/'allocation.jsonl').open('x') as f:
        for key,g,o,q in source():
            verify_index(g)
            row = dict(key=key)
            inputs = q[:6]
            expected = runner('filtered',g,o,inputs,table)
            for m in methods:
                tracemalloc.start()
                try:
                    result = runner(m,g,o,inputs,table)
                    row[m] = tracemalloc.get_traced_memory()[1]
                finally:
                    tracemalloc.stop()
                assert result==expected
            print(json.dumps(row),file=f)


if __name__=='__main__':
    root = Path(sys.argv[1])
    measure(root,frozen,stream,execute,arms,817)
    allocation(root,stream,arms,frozen(),execute)
