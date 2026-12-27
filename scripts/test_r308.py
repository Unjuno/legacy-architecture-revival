"""Independent replay of every output and diagnostic substitution."""
import json
from pathlib import Path
import random
import sys
import numpy as np


def run(t,word):
    s = 0
    for ch in word:
        s = t[2*s+int(ch=='b')]
    return (t[10]>>s)&1


def equivalent(t,u):
    work = [(0,0)]
    seen = set()
    while work:
        i,j = work.pop()
        if (i,j) in seen:
            continue
        seen.add((i,j))
        if ((t[10]>>i)^(u[10]>>j))&1:
            return False
        work.extend((t[2*i+k],u[2*j+k]) for k in (0,1))
    return True


root = Path(sys.argv[1])
def endpoint(t,q):
    s = 0
    for bit in bin(q+1)[3:]:
        s = t[2*s+int(bit)]
    return s


def best_mask(edges,trace,tie):
    counts = [[0,0] for _ in range(5)]
    for q,y in trace:
        counts[endpoint(edges,q)][y] += 1
    bits = [int(b>a) if a!=b else (tie>>j)&1 for j,(a,b) in enumerate(counts)]
    return bytes(edges+[sum(b<<j for j,b in enumerate(bits))])


with open('results/r300/tasks.jsonl') as f, (root/'tasks.jsonl').open() as g:
    for i,(r,row) in enumerate(zip(map(json.loads,f),map(json.loads,g),strict=True)):
        block = 30001+i//128
        if i%128==0:
            sources = {a:list(map(json.loads,Path(f'results/r307/{block}{a}.jsonl').read_text().splitlines()))
                       for a in 'PD'}
        key = r['key']
        assert key==row['key']==block*1000+i%128
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        edges,mask = r['gold']
        gold = edges+[mask]
        truth = [run(gold,w) for w in test]
        bank = bytes.fromhex(r['body'])
        for a,group in sources.items():
            src = group[i%128]
            assert src['key']==key
            trace = r['trace']+[[s['q'],s['y']] for s in src['steps']]
            assert len({q for q,y in trace})==48
            data = row[a]
            d = bytes.fromhex(data['D']['model'])
            if a=='D':
                assert d.hex()==src['model']
            else:
                assert data['S']['model']==src['model']
            def cost(j):
                t = bank[j:j+11]
                return sum(((t[-1]>>endpoint(t,q))&1)!=y for q,y in trace)
            j = min(range(0,len(bank),11),key=cost)
            expected = dict(D=d,S=bank[j:j+11],F=best_mask(list(d[:10]),trace,d[-1]),
                            M=d[:10]+bytes([mask]),T=bytes(edges)+d[-1:],U=best_mask(edges,trace,0))
            for name,t in expected.items():
                rec = data[name]
                assert t.hex()==rec['model']
                labels = bytes(run(t,w) for w in test)
                assert labels.hex()==rec['labels']
                assert sum(x==y for x,y in zip(labels,truth))==rec['correct']
                assert equivalent(t,gold)==rec['exact']
assert i==383
print('Verified 4608 products and 589824 outputs')
