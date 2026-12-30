"""Verify a continuous interval using exact census weights."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
audit = json.loads((root/'audit.json').read_text())
counts = audit['counts']
assert len(counts)==2048 and counts[:1024]==counts[1024:]
assert all(min(row)>=0 and sum(row)==480000000 for row in counts)


def rates(c,e,total):
    return dict(correct=c/total,error=e/(c+e),correct_slack=5*c-3*total,
                risk_slack=c-99*e,passes=5*c>=3*total and c>=99*e)


def independent(p,q):
    c = e = 0
    for i,(right,wrong,_) in enumerate(counts[:1024]):
        k = i.bit_count()
        w = [x**k*(1000-x)**(10-k) for x in (p,q)]
        c += right*min(w)
        e += wrong*max(w)
    return rates(c,e,480000000*1000**10)


def paired(p,name):
    path = audit[name]['assignment']
    assert sorted(path)==list(range(11)) and all(i!=j for i,j in enumerate(path))
    c,e,_ = [(2000-11*p)*col[0]+p*sum(col[(1<<i)+(1<<j)] for i,j in enumerate(path))
             for col in zip(*counts)]
    return rates(c,e,480000000*2000)


grid = {p:dict(iid=independent(p,p),risk=paired(p,'risk'),loss=paired(p,'loss'))
        for p in (50,51)}
for key,row in grid[50].items():
    assert all(row[k]==audit[key][k] for k in ('correct','error','passes'))
bound = independent(50,51)
status = ('FAIL' if not all(v['passes'] for row in grid.values() for v in row.values())
          else 'PASS' if bound['passes'] else 'UNCERTAIN')
out = dict(status=status,independent_bound=bound,endpoints=grid)
print(status,bound)
with (root/'band.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
