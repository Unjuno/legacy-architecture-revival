"""Independent graph, program, MLP and winner replay, plus paired inference."""
import json
from pathlib import Path
import sys
import numpy as np


def load(path):
    return [json.loads(s) for s in Path(path).read_text().splitlines()]


def graph(edges):
    a = np.zeros((8,8),bool)
    for i,j in edges:
        a[i,j] = True
    for _ in range(3):
        a |= a@a
    assert not a.diagonal().any()
    return a


def signature(edges):
    a = graph(edges)
    return tuple(sorted(zip(a.sum(1),a.sum(0))))


def ranked(p,d):
    # Integer positional order over the complete eight-bit domain.
    return [sum((((v>>i)&1)==(d[i]>0))<<(7-j) for j,i in enumerate(p)) for v in range(256)]


root = Path(sys.argv[1])
tasks = load(root/'tasks.jsonl')
rows = load(root/'runs.jsonl')
assert len(tasks)==1536 and len(rows)==512
seen = {signature(t['edges']) for t in load('results/r502/tasks.jsonl')}
for t in tasks:
    key = signature(t['edges'])
    assert key not in seen
    seen.add(key)
    assert all(t['order'].index(i)<t['order'].index(j) for i,j in t['edges'])
nets = {str(i):np.load(root/f'{i}.npz') for i in range(50401,50404)}
arms = ['enum','dp','cheap',*nets]
records = {k:[] for k in arms+['random']}
for t,r in zip(tasks[1024:],rows,strict=True):
    e,d,o = t['edges'],t['d'],t['order']
    pairs = [(i,j) for i in range(8) for j in range(i+1,8) if [i,j] not in e and [j,i] not in e]
    assert len(pairs)==len(r['branches'])==14
    a = graph(e)
    score = a.sum(0)-a.sum(1)
    inputs = []
    for i,j in pairs:
        values = [abs(score[i]-score[j]),int(a[i,j] or a[j,i])]
        for u in (a.T,a):
            values.extend([(u[i]|u[j]).sum(),(u[i]&u[j]).sum(),abs(u[i].sum()-u[j].sum())])
        inputs.append(values)
    x = np.array(inputs,dtype=float)
    assert x[:,0].argmin()==r['picks']['cheap']
    for seed,w in nets.items():
        z = np.maximum(0,x@w['arr_0']+w['arr_2'])@w['arr_1']+w['arr_3']
        assert z.argmin()==r['picks'][seed]
    gap = abs(2*np.array(r['m'])-r['n'])/r['n']
    assert gap.argmin()==r['picks']['enum']==r['picks']['dp']
    ref = ranked(o,d)
    gold = [max(group,key=ref.__getitem__) for group in t['groups']]
    scores = []
    for b,(i,j) in zip(r['branches'],pairs):
        u = graph(e+[[i,j] if o.index(i)<o.index(j) else [j,i]])
        p = np.argsort(u.sum(0)-u.sum(1),kind='stable').tolist()
        assert bytes(2*k+int(d[k]>0) for k in p).hex()==b['payload']
        rank = ranked(p,d)
        assert b['winners']==[max(group,key=rank.__getitem__) for group in t['groups']]
        scores.append(np.equal(gold,b['winners']).mean())
    for k in arms:
        j = r['picks'][k]
        b = r['branches'][j]
        records[k].append([scores[j],gap[j],gap[j]==min(gap),np.median(r['times'][k]),b['build_ns'],b['service_ns']])
    records['random'].append([np.mean(scores),gap.mean(),np.mean(gap==gap.min()),0,0,0])

values = {k:np.array(v) for k,v in records.items()}
values['learned'] = np.mean([values[k] for k in nets],axis=0)
idx = np.random.default_rng(50404).integers(512,size=(10000,512))
def interval(v,fn):
    l,h = np.percentile(fn(v[idx],axis=1),[.625,99.375])
    return [float(fn(v)),float(l),float(h)]
result = {}
for arm,v in values.items():
    result[arm] = dict(means=v[:,:3].mean(0).tolist(),ns=np.median(v[:,3:],axis=0).tolist())
    if arm in ('enum','dp','cheap'):
        learned = values['learned']
        q = interval(learned[:,0]-v[:,0],np.mean)
        s = interval(v[:,3]/learned[:,3],np.median)
        result[arm].update(quality=q,speed=s)
        if arm!='cheap':
            result[arm]['status'] = ('PASS' if q[1]>=-.01 and s[1]>=2 else
                                     'FAIL' if q[2]<-.01 or s[2]<2 else 'UNCERTAIN')
print(json.dumps(result,indent=2))
