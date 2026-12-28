"""Replay every cell through the standard-library packed interpreter."""
from pathlib import Path
import gzip
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS, compile_policy, acquire
from r480 import prices

root = Path(sys.argv[1])
out = {}
adj = {(1<<j)|(1<<((j+1)%10)) for j in range(10)}
for price in prices:
    policy = json.loads((root/f'p{price}.json').read_text())
    packed = compile_policy(policy)
    totals = [[[0,0,0] for _ in ORDERS] for _ in range(2)]
    with gzip.open(root/f'out{price}.gz','xb') as f:
        for i,(p,d) in enumerate(ORDERS):
            for mask in range(1024):
                j = 0
                def ask(x):
                    global j
                    v = tuple(x[k]*s for k,s in zip(p,d))
                    y = int(v>(0,0,0))+int(v>=(0,0,0))
                    j += 1
                    return 2-y if (mask>>(j-1))&1 else y
                selected = acquire(packed,ask)
                assert j==10
                a = ORDERS.index(selected) if selected else -1
                f.write(bytes([a+1]))
                for law,w in enumerate([19**(10-mask.bit_count()),30*int(mask==0)+int(mask in adj)]):
                    totals[law][i][2 if a<0 else int(a!=i)] += w
    entry = {}
    for name,counts,den in zip(['iid','burst'],totals,[20**10,40]):
        assert all(sum(z)==den for z in counts)
        c,e,h = map(sum,zip(*counts))
        if name=='iid':
            assert (price+1)*c-99*price*e==policy['value']*20
        entry[name] = dict(correct=c/(48*den),wrong=e/(48*den),held=h/(48*den),
                           error=e/(e+c) if e+c else None,passes=5*c>=3*48*den and 99*e<=c)
    entry['bound'] = policy['value']/(48*20**9)
    print(price,entry,flush=True)
    out[price] = dict(entry,counts=totals)
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
