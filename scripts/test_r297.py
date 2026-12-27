"""Direct error counting, independent greedy replay, and privileged diagnostic."""
import itertools
import json
from pathlib import Path
import random
import sys
import numpy as np

words = [''.join(x) for n in range(9) for x in itertools.product('ab',repeat=n)]


def all_labels(pool,inputs):
    h = np.zeros((len(pool),len(inputs)),int)
    for chars in zip(*inputs,strict=True):
        h = pool[np.arange(len(pool))[:,None],2*h+np.array([ch=='b' for ch in chars])]
    return (pool[:,10,None]>>h)&1


def check(src,old,row,p):
    key = row['key']
    raw = bytes.fromhex(src['data'][p]['pool'])
    t = np.frombuffer(raw,np.uint8).reshape(-1,11)[:1020]
    errors = np.zeros((1020,30),int)
    for q,y in src['trace']:
        h = np.zeros(1020,int)
        for ch in words[q]:
            h = t[np.arange(1020),2*h+int(ch=='b')]
        errors += ((np.arange(1,31)>>h[:,None])&1)!=y
    i,k = np.where(errors<=errors.min()+1)
    order = errors[i,k].argsort(kind='stable')
    pool = t[i].copy()
    pool[:,10] = k+1
    pool = pool[order]
    initial = errors[i,k][order]-errors.min()
    arm = row[p]
    n = int(sum(initial==0))
    assert n==arm['n'] and pool.tobytes().hex()==arm['pool']
    target = np.array(src['gold'][0]+[src['gold'][1]])
    tables = np.vstack((pool,target))
    votes = np.hstack([all_labels(tables,words[2**j-1:2**(j+1)-1]) for j in range(9)])
    rng = random.Random(key+900000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    labels = all_labels(tables,test)
    correct = (labels[:-1]==labels[-1]).sum(1)
    exact = (pool==target).all(1)
    for mode in 'DFMW':
        loss = initial[:n].copy() if mode=='D' else initial.copy()
        avail = sorted(set(range(511))-{q for q,y in src['trace']})
        random.Random(key+610000000).shuffle(avail)
        rng = random.Random(key+620000000)
        assert len(arm[mode]['steps'])==8
        for j,item in enumerate(arm[mode]['steps']):
            if mode=='F':
                q = old[p+'D']['steps'][j]['q']
            else:
                best = loss.min()
                v = votes[:len(loss)]
                margin = (2*v[loss==best]-1).sum(0)
                if mode=='W':
                    margin = 19*margin+(2*v[loss==best+1]-1).sum(0)
                q = min(avail,key=lambda u:abs(margin[u]))
            avail.remove(q)
            y = int(votes[-1,q])^int(rng.random()<.05)
            loss += votes[:len(loss),q]!=y
            idx = loss.argmin()
            assert (q,y,idx)==tuple(item[k] for k in ('q','y','index'))
            if mode=='D':
                assert all(item[k]==val for k,val in old[p+'D']['steps'][j].items()
                           if k not in ('ask','oracle','update'))
            if j in (0,3,7):
                assert item['exact']==exact[idx] and item['correct']==correct[idx]
                assert item['labels']==labels[idx].astype('uint8').tobytes().hex()
    return [len(pool),int(exact.any()),int(correct.max())]


with open('results/r294/tasks.jsonl') as a,open('results/r296/tasks.jsonl') as b, \
        (Path(sys.argv[1])/'tasks.jsonl').open() as c:
    for i,(src,old,row) in enumerate(zip(*[map(json.loads,f) for f in (a,b,c)],strict=True)):
        assert row['key']==src['key']==old['key']==(29401+i//128)*1000+i%128
        print(json.dumps(dict(key=row['key'],**{p:check(src,old,row,p) for p in 'EL'})))
assert i==383
