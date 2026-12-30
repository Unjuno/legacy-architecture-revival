"""Replay both exact channel laws using the fixed R476 interpreter."""
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS,compile_policy,acquire

root = Path(sys.argv[1])
out = {}
for price in (1,2,3,4,5,6,8):
    policy = json.loads((root/f'p{price}.json').read_text())
    packed = compile_policy(policy)
    counts = [[0,0,0],[0,0,0]]
    with gzip.open(root/f'out{price}.gz','xb') as f:
        for i,(p,d) in enumerate(ORDERS):
            for m in range(1024):
                j = 0
                def ask(x):
                    global j
                    v = tuple(x[k]*s for k,s in zip(p,d))
                    y = int(v>(0,0,0))+int(v>=(0,0,0))
                    j += 1
                    return 2-y if m>>(j-1)&1 else y
                o = acquire(packed,ask)
                assert j==10
                a = ORDERS.index(o) if o else -1
                f.write(bytes([a+1]))
                for law,w in enumerate([19**(10-m.bit_count()),135*int(m==0)+int(m.bit_count()==2)]):
                    counts[law][2 if a<0 else int(a!=i)] += w
    assert list(map(sum,counts))==[48*20**10,48*180]
    (c,e,_),(b,w,_) = [[F(x,sum(row)) for x in row] for row in counts]
    upper = 2*c-99*e+F(price,20)*(1-99*w)
    assert upper==F(policy['upper'])
    out[price] = dict(upper=float(upper),counts=counts,iid=[float(c),float(e/(c+e))],
                      pairs=[float(b),float(w/(b+w))],feasible=min(c,b)>=F(3,5) and 99*e<=c and 99*w<=b)
    print(price,out[price]['iid'],out[price]['pairs'])
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
