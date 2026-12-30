"""Paired scale shift using archived R810 outputs, no fitting."""
from itertools import groupby
from r810 import Path,sys,json,measure,stream as mixed,choose,execute,fixed,tasks
from r809 import validate

arms = (*fixed,'sum','assisted','direct','linear')


def frozen():
    path = Path(__file__).resolve().parents[1]/'results/r810/policy.json'
    table = {(d,n,b):rows for d,n,b,rows in json.loads(path.read_text())['entries']}
    validate(table,tasks)
    return table


def stream(aligned=True,first=81101,vertices=(32,96)):
    def grouped(v):
        for seed,rows in groupby(mixed(first,v),key=lambda x:x[0][0]):
            yield seed,[(key+(v,),g,o,q) for key,g,o,q in rows]

    for (seed,a),(other,b) in zip(grouped(vertices[0]),grouped(vertices[1]),strict=True):
        assert seed==other
        for small,large in zip(a,b,strict=True):
            assert small[0][:-1]==large[0][:-1]
            if aligned:
                targets = {}
                for node,label in large[3]:
                    targets.setdefault(label,[]).append(node)
                large[3][:] = [(targets[label][i//6],label)
                               for i,(_,label) in enumerate(small[3])]
                assert [x[1] for x in small[3]]==[x[1] for x in large[3]]
        yield from (a+b if seed%2 else b+a)


if __name__=='__main__':
    measure(Path(sys.argv[1]),frozen,stream,execute,arms,811)
