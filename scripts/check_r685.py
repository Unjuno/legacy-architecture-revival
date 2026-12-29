"""Independent scalar oracle over every clean trace and first possible error."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from struct import Struct
import sys
from r665 import save


def read_tree(meta,cache):
    m = json.loads(meta.read_text())
    data = (cache/meta.stem/f"{m['seed']}.bin").read_bytes()
    assert sha256(data).hexdigest()==m['sha256']
    node = Struct('<HII' if m['d']<=16 else '<III')
    return m,list(node.iter_unpack(data))


def check(m,nodes):
    d = m['d']
    pool = set(m['pool'])
    assert len(pool)==128 and all(x.bit_count()==d//2 and 0<=x<1<<(d-1) for x in pool)
    missing = 2**32-1
    seen = bytearray(len(nodes))
    def visit(i,path):
        if i==missing:
            return
        assert not seen[i] and len(path)<=m['budget']
        seen[i] = 1
        x,l,r = nodes[i]
        if x in pool:
            assert x not in path
            visit(l,path|{x})
            visit(r,path|{x})
        else:
            assert x.bit_count()==5 and x<1<<d and l==r==missing
    visit(m['entry'],set())
    assert all(seen)
    seen = bytearray(len(nodes))
    distribution = Counter()
    errors = []
    for target in range(1<<d):
        if target.bit_count()!=5:
            continue
        def walk(fault):
            i = m['entry']
            trace = []
            while i!=missing:
                seen[i] = 1
                x,l,r = nodes[i]
                if x not in pool:
                    assert x==target
                    break
                trace.append(x)
                i = r if ((x&target).bit_count()>=3)!=(x==fault) else l
            if i==missing:
                errors.append([target,fault])
            distribution[('clean' if fault is None else 'fault')+str(len(trace))] += 1
            return trace
        for x in walk(None):
            walk(x)
    assert all(seen) and bool(errors)==bool(m['failures'])
    return dict(nodes=len(nodes),distribution=dict(distribution),errors=errors)


if __name__=='__main__':
    meta,cache,root = map(Path,sys.argv[1:])
    result = check(*read_tree(meta,cache))
    save(root/meta.name,result)
    print(meta.stem,len(result['errors']))
