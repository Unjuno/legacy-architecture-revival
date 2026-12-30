"""Recompute fault traces with independent five-slot oracle."""
import json
from pathlib import Path
import sys
from itertools import combinations
from r681 import complement,repeat,FULL
from r665 import save


def audit(root):
    records = json.loads((root/'run.json').read_text())
    masks = {sum(1<<i for i in c):c for c in combinations(range(16),5)}
    assert [r['mask'] for r in records]==sorted(masks)
    stats = {k:dict(exposed=0,failures=0,max_calls=0) for k in ['repeat','complement','paired']}
    for r in records:
        mask = r['mask']
        slots = masks[mask]
        def verify(policy,bad,row,key):
            trace = []
            def raw(x):
                assert 0<=x<=FULL
                trace.append(x)
                return bool((sum((x>>i)&1 for i in slots)>2)^(x in bad))
            pred = policy(raw)
            hit = bool(set(trace)&bad)
            assert [pred,len(trace),int(hit)]==row
            assert pred==mask or hit
            s = stats[key]
            s['exposed'] += int(hit)
            s['failures'] += int(pred!=mask)
            s['max_calls'] = max(s['max_calls'],len(trace))
            return set(trace)
        def both(bad,rows):
            return verify(repeat,bad,rows[0],'repeat')|verify(complement,bad,rows[1],'complement')
        ids = both(set(),r['clean'])
        assert [x for x,*_ in r['single']]==sorted(ids)
        assert [x for x,_ in r['paired']]==sorted({min(i,FULL^i) for i in ids})
        for x,a,b in r['single']:
            both({x},[a,b])
        for x,row in r['paired']:
            verify(complement,{x,FULL^x},row,'paired')
    for k,s in stats.items():
        s['uniform_error'] = s['failures']/(len(masks)*(32768 if k=='paired' else 65536))
    c = stats['complement']
    stats['status'] = 'PASS' if stats['repeat']['failures'] and not c['failures'] and c['max_calls']<=32 else 'FAIL'
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    save(root/'report.json',report)
    print(report)
