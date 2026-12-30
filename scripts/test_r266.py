"""Replay decisions via scalar DFA simulation and integer vote sums."""
import json
import random
import sys
from pathlib import Path

from r251_exact import count, run
from test_r250 import student


def records(path):
    with open(path) as f:
        yield from map(json.loads,f)


def check(r,x,policies=('uniform','disagree','active'),plans=None):
    key = r['key']
    assert x['key']==key
    target = bytes((*r['gold'][0],r['gold'][1]))
    raw = bytes.fromhex(r['short']['final'])
    tables = [raw[i+1:i+12] for i in range(0,len(raw),12)]
    assert len(set(tables))==16
    words = [bin(i+1)[3:] for i in range(511)]
    votes = [[run(t,w) for t in tables] for w in words]
    for policy in policies:
        arm = x[policy]
        options = [i for i,v in enumerate(votes) if policy!='disagree' or min(v)!=max(v)]
        qs = random.Random(key+800000000).choices(options,k=4)
        if plans and policy in plans:
            qs = plans[policy]
        rng = random.Random(key+600000000)
        losses = list(raw[::12])
        assert len(arm['trace'])==4
        for j,(q,y) in enumerate(arm['trace']):
            if policy=='active':
                weights = [19**(max(losses)-v) for v in losses]
                total = sum(weights)
                qs[j] = min(options,key=lambda i:abs(total-2*sum(
                    w for w,b in zip(weights,votes[i]) if b)))
            assert q==qs[j] and y==run(target,words[q])^int(rng.random()<.05)
            losses = [v+int(y!=b) for v,b in zip(losses,votes[q])]
        assert losses==arm['loss']
        ids = sorted(range(16),key=losses.__getitem__)
        ids = [i for i in ids if losses[i]<=min(losses)+12]
        weights = [19**(losses[ids[-1]]-losses[i]) for i in ids]
        if 2*weights[0]>sum(weights):
            bank = bytes(2)+tables[ids[0]]
        else:
            bank = len(ids).to_bytes(2,'little')+sum(weights).to_bytes(8,'little')
            bank += b''.join(tables[i]+w.to_bytes(8,'little') for i,w in zip(ids,weights))
        table = student(key,bank)
        assert bank.hex()==arm['bank'] and table.hex()==arm['table']
        assert count(table,target,70)==arm['hits'] and (target==table)==arm['exact']
        assert arm['total_ns']>=sum(arm[k+'_ns'] for k in ('ask','score','pack','compile'))


if __name__=='__main__':
    n = 0
    for r,x in zip(records('results/r265/selected.jsonl'),
                   records(Path(sys.argv[1])/'runs.jsonl'),strict=True):
        check(r,x)
        n += 1
    assert n==768
    print('Checked 2304 builds and 9216 answers')
