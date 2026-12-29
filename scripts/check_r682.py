"""Independent binary interpreter and exhaustive persistent fault checks."""
from collections import Counter
import json
from pathlib import Path
import struct
import sys
from r665 import save


def audit(root,seed,width=128,budget=32):
    meta = json.loads((root/f'{seed}.json').read_text())
    data = (root/f'{seed}.bin').read_bytes()
    assert len(data)==meta['size'] and len(data)%10==0 and meta['entry']==0
    nodes = list(struct.iter_unpack('<HII',data))
    pool = set(meta['pool'])
    assert len(pool)==width and all(0<=x<32768 and x.bit_count()==8 for x in pool)
    visited = set()
    missing = 4294967295

    def check(i,path):
        if i==missing:
            return
        assert i not in visited and i<len(nodes) and len(path)<=budget
        visited.add(i)
        value,no,yes = nodes[i]
        if value.bit_count()==5:
            assert no==yes==missing
            return
        assert value in pool and value not in path
        for child in (no,yes):
            check(child,path|{value})
    check(0,set())
    assert len(visited)==len(nodes)
    reached = set()
    clean,bad = Counter(),Counter()
    errors = []
    for m in range(65536):
        if m.bit_count()!=5:
            continue
        relevant = [1<<i for i in range(16) if m>>i&1]
        def walk(fault):
            i = 0
            trace = []
            while i!=missing:
                reached.add(i)
                v,no,yes = nodes[i]
                if v not in pool:
                    if v!=m:
                        errors.append([m,fault,v])
                    return trace
                trace.append(v)
                answer = sum(bool(v&bit) for bit in relevant)>=3
                i = yes if answer!=(v==fault) else no
            errors.append([m,fault,None])
            return trace
        normal = walk(None)
        clean[len(normal)] += 1
        for x in normal:
            bad[len(walk(x))] += 1
    assert len(reached)==len(nodes)
    return dict(clean={str(k):v for k,v in clean.items()},flips={str(k):v for k,v in bad.items()},
                faults=sum(bad.values()),worst=max(max(clean),max(bad)),errors=errors,
                passed=not errors and not meta['failures'])


if __name__=='__main__':
    root = Path(sys.argv[1])
    runs = [audit(root,s,*map(int,sys.argv[2:])) for s in range(68201,68204)]
    flags = [r['passed'] for r in runs]
    status = 'PASS' if all(flags) else 'FAIL' if not any(flags) else 'UNCERTAIN'
    save(root/'report.json',dict(runs=runs,status=status))
    print(status,[(r['worst'],r['faults'],len(r['errors'])) for r in runs])
