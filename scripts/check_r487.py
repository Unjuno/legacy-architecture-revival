"""Scalar audit of the selected upper bound and exported policy."""
import gzip
import json
from pathlib import Path
import sys
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import compile_policy,acquire,ORDERS
import itertools as it

root = Path(sys.argv[1])
base = json.loads(Path('results/r481/policy.json').read_text())
policy = json.loads((root/'policy.json').read_text())
assert all(policy['queries'][k]==x for k,x in base['queries'].items())
blob = compile_policy(policy,depth=10)
perm = json.loads(Path('results/r486/summary.json').read_text())['permutation']
assert sorted(perm)==list(range(11)) and all(i!=j for i,j in enumerate(perm))
best = json.loads((root/'best.json').read_text())
assert best==min(json.loads((root/'grid.json').read_text()),key=lambda v:v['value'])
assert best['law']=='mixture' and best['l']==0 and best['m']==20
pair = [int(i.bit_count()==2) for i in range(2048)]
pair[0] = 290
for i,j in enumerate(perm):
    pair[(1<<i)+(1<<j)] += 5
assert sum(pair)==400 and all(sum(w for m,w in enumerate(pair) if m>>j&1)==20 for j in range(11))
scores = []
for i in range(512):
    b = format(i,'09b')
    probes = [base['queries'][b[:k]] for k in range(9)]
    masks = []
    for p,d in ORDERS:
        masks.append(sum((int(tuple(x[k]*s for k,s in zip(p,d))>(0,0,0))!=int(y))<<j
                         for j,(x,y) in enumerate(zip(probes,b))))
    options = []
    for x in list(it.product((-1,0,1),repeat=3))[:13]:
        value = 0
        for y in range(2):
            ms = [m+512*(int(tuple(x[k]*s for k,s in zip(p,d))>(0,0,0))!=y)
                  for m,(p,d) in zip(masks,ORDERS)]
            mass = [pair[m]+pair[m+1024] for m in ms]
            total = sum(mass)
            value += max([0]+[19**(10-m.bit_count())+(100*w-99*total)*(20**10//2000)
                               for m,w in zip(ms,mass)])
        options.append(value)
    scores.append(max(options))
assert sum(scores)==best['value']
counts = [[0]*3 for _ in range(2)]
with gzip.open(root/'out.gz','xb') as f:
    for i,(p,d) in enumerate(ORDERS):
        for m in range(2048):
            calls = []
            def ask(x):
                reply = 1+next((x[k]*s for k,s in zip(p,d) if x[k]),0)
                calls.append(x)
                return 2-reply if m>>(len(calls)-1)&1 else reply
            o = acquire(blob,ask,depth=10)
            assert len(calls)==11
            f.write(bytes([1+ORDERS.index(o) if o else 0]))
            for j,w in enumerate((19**(11-m.bit_count()),pair[m])):
                counts[j][2 if not o else int(o!=(p,d))] += w
c = F(counts[0][0],48*20**11)
b,w,_ = counts[1]
bound = c+F(b-99*w,5*48*400)
assert bound==F(sum(scores),48*20**10)
print(bound,float(bound),float(c),counts)
with (root/'audit.json').open('x') as f:
    print(json.dumps(dict(status='PASS' if bound<F(3,5) else 'UNCERTAIN',
                          upper=str(bound),counts=counts,scores=scores),indent=2),file=f)
