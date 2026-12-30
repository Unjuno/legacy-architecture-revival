"""Uniform accuracy for a single table via exact counts in a product DFA."""
import json
from pathlib import Path
import random
import sys


def count(t,u,length):
    edges = [(5*t[2*i]+u[2*j],5*t[2*i+1]+u[2*j+1]) for i in range(5) for j in range(5)]
    current = [1]+[0]*24
    for _ in range(length):
        nxt = [0]*25
        for n,(a,b) in zip(current,edges):
            nxt[a] += n
            nxt[b] += n
        current = nxt
    assert sum(current)==1<<length
    return sum(n for k,n in enumerate(current) if ((t[10]>>(k//5))^(u[10]>>(k%5)))&1==0)


def run(t,bits):
    h = 0
    for b in bits:
        h = t[2*h+int(b)]
    return (t[10]>>h)&1


if __name__=='__main__':
    rng = random.Random(25100)
    for _ in range(64):
        t,u = [rng.choices(range(5),k=10)+[rng.randrange(32)] for _ in range(2)]
        assert count(t,u,8)==sum(run(t,w)==run(u,w) for w in (format(j,'08b') for j in range(256)))
        assert count(t,t,70)==1<<70

    root = Path(sys.argv[1])
    records = []
    with open('results/r250/inputs.jsonl') as a, open('results/r249/tasks/runs.jsonl') as b:
        for r,task in zip(map(json.loads,a),map(json.loads,b),strict=True):
            assert r['key']==task['key']
            gold = task['gold'][0]+[task['gold'][1]]
            bank = bytes.fromhex(r['model']['j'])
            candidates = [bank[2:]] if len(bank)==13 else [bank[i:i+11] for i in range(10,len(bank),19)]
            assert candidates[0].hex()==r['model']['d']
            chosen = candidates.index(bytes.fromhex(r['model']['w']))
            hits = [count(t,gold,70) for t in candidates]
            records.append(dict(key=r['key'],disputed=len(bank)>13,d=hits[0],w=hits[chosen],oracle=max(hits)))
    with (root/'exact.jsonl').open('x') as f:
        for r in records:
            print(json.dumps(r),file=f)
    summary = {}
    for name,group in [('all',records),('disputed',[r for r in records if r['disputed']]),
                       ('majority',[r for r in records if not r['disputed']])]:
        summary[name] = dict(n=len(group),**{k:sum(r[k] for r in group)/(len(group)<<70) for k in ('d','w','oracle')})
    assert summary['disputed']['n']==60 and summary['majority']['n']==708
    with (root/'uniform.json').open('x') as f:
        json.dump(summary,f,indent=2)
    print(summary)
