"""Runtime census plus an exact fractional-knapsack relaxation."""
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS, compile_policy, acquire

adjacent = {(1<<j)|(1<<((j+1)%10)) for j in range(10)}


def upper(counts):
    items = []
    for row in counts:
        c = max(row)
        e = sum(row)-c
        items.append((F(99*e-c,c),c))
    budget = F(0)
    correct = F(0)
    for cost,amount in sorted(items):
        take = amount if cost<=0 else min(amount,budget/cost)
        budget -= take*cost
        correct += take
        assert budget>=0
    return correct/(48*20**10)


def audit(root,name):
    source = root if name=='P' else Path('results/r476/retry')
    policy = json.loads((source/f'{name}.json').read_text())
    blob = compile_policy(policy)
    counts = [[0]*48 for _ in range(512)]
    totals = [[[0]*3 for _ in range(48)] for _ in range(3)]
    with gzip.open(root/f'{name}.tsv.gz','xt') as f:
        print('target','mask','leaf','decision',sep='\t',file=f)
        for j,(p,d) in enumerate(ORDERS):
            for m in range(1024):
                bits = []
                def ask(x):
                    if len(bits)==9:
                        assert x==(0,0,0)
                        return 1
                    vec = tuple(x[k]*s for k,s in zip(p,d))
                    y = int(vec>(0,0,0)) ^ ((m>>len(bits))&1)
                    bits.append(str(y))
                    return 2*y
                order = acquire(blob,ask)
                idx = ORDERS.index(order) if order else -1
                leaf = int(''.join(bits),2)
                assert len(bits)==9 and policy['actions'][leaf]==idx
                print(j,m,leaf,idx,sep='\t',file=f)
                weights = [19**(10-m.bit_count()),30*int(m==0)+int(m in adjacent),9**(10-m.bit_count())]
                counts[leaf][j] += weights[0]
                for law,w in enumerate(weights):
                    totals[law][j][2 if idx<0 else int(idx!=j)] += w
    for i,row in enumerate(counts):
        b = format(i,'09b')
        for j,(p,d) in enumerate(ORDERS):
            matches = 0
            for z in range(9):
                x = policy['queries'][b[:z]]
                matches += int(next(x[k]*s for k,s in zip(p,d) if x[k])>0)==int(b[z])
            assert row[j]==20*19**matches
    bound = upper(counts)
    out = dict(ceiling=str(bound),upper=float(bound))
    for law,rows,den in zip(['iid5','burst','iid10'],totals,[20**10,40,10**10]):
        assert all(sum(r)==den for r in rows)
        if name!='P':
            old = json.loads((source/'summary.json').read_text())[name]['per_target_counts']
            assert rows==[r[['iid5','burst','iid10'].index(law)] for r in old]
        c,e,h = map(sum,zip(*rows))
        out[law] = dict(correct=c/(48*den),wrong=e/(48*den),held=h/(48*den),
                        conditional=e/(c+e) if c+e else None,
                        passes=5*c>=3*48*den and 99*e<=c)
    out['status'] = 'PASS' if out['iid5']['passes'] and out['burst']['passes'] else 'FAIL'
    print(name,out)
    out['counts'] = totals
    return out


root = Path(sys.argv[1])
summary = {n:audit(root,n) for n in ['V','lookahead','P']}
with (root/'summary.json').open('x') as f:
    print(json.dumps(summary,indent=2),file=f)
