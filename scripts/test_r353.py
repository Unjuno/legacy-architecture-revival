"""Independent decoding, full local search replay and product comparisons."""
import gzip
import json
from multiprocessing import Pool
from pathlib import Path
import random
import sys

import numpy as np
from scipy.special import expit
from test_r310 import audit,equivalent,run
from test_r350 import votes


def decode(trace,net):
    w,v,b,c = net
    x = np.zeros(511,np.float32)
    for q,y in trace:
        x[q] = 2*y-1
    p = expit(np.maximum(x@w+b,0)@v+c)
    edges = []
    seen = 1
    for j in range(10):
        minimum = max(5-(9-j),1+(j+1)//2 if j<9 else 5)
        allowed = [k for k in range(5) if k<=seen and seen+(k==seen)>=minimum]
        k = max(allowed,key=lambda a:max(1e-7,p[5*j+a]))
        edges.append(k)
        seen += k==seen
    assert seen==5
    return bytes(edges+[sum(1<<j for j,x in enumerate(p[50:]) if x>=.5)])


def check(args):
    i,old,line = args
    old = json.loads(old)['H64']
    r = json.loads(line)
    key = r['key']
    assert key==old['key'] and r['gold']==old['gold']
    t,b = r['gold']
    gold = t+[b]
    rng = random.Random(key+953000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    truth = [run(gold,w) for w in test]
    bank = np.frombuffer(bytes.fromhex(old['pool']),np.uint8).reshape(1024,12)
    v = votes(bank[:,1:])
    for s in 'LC':
        group = r[s]
        trace = group['trace']
        assert trace==old[s]['trace'] and group['B']['model']==old[s]['model']
        assert group['A']['model']==decode(trace,nets[i//256]).hex()
        assert group['G']['starts'][0]==group['A']['model'][:20]
        assert group['G']['starts'][1:]==group['U']['starts'][1:]
        q,y = np.array(trace).T
        order = np.argsort((v[q]!=y[:,None]).sum(0),kind='stable')
        starts = list(dict.fromkeys(bytes(bank[j,1:11]).hex() for j in order))[:4]
        assert starts==group['K']['starts']
        examples = [(list(map(int,bin(q+1)[3:])),y) for q,y in trace]
        cache = {}
        for a in 'BAGUK':
            rec = group[a]
            model = bytes.fromhex(rec['model'])
            assert len(model)==11 and max(model[:10])<5 and model[10]<32
            assert rec['errors']==sum(run(model,bin(q+1)[3:].translate(str.maketrans('01','ab')))!=y
                                      for q,y in trace)
            if a in 'GUK':
                audit(rec,list(map(bytes.fromhex,rec['starts'])),'W',examples,cache,gold,test,truth)
            else:
                assert equivalent(model,gold)==rec['exact']
                labels = bytes(run(model,w) for w in test)
                assert labels.hex()==rec['labels']
                assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
    return tuple(t)


nets = []
for seed in range(18101,18104):
    with np.load(f'results/r181/{seed}.npz') as f:
        nets.append(tuple(f[f'arr_{j}'] for j in range(4)))

if __name__=='__main__':
    root = Path(sys.argv[1])
    with np.load('results/r181/train.npz') as f:
        train = set(map(tuple,f['y'][:,:50].reshape(-1,10,5).argmax(2)))
    with gzip.open('results/r352/tasks.jsonl.gz','rt') as f,(root/'tasks.jsonl').open() as g,Pool(3) as workers:
        graphs = list(workers.imap(check,((i,x,y) for i,(x,y) in enumerate(zip(f,g,strict=True)))))
    assert len(graphs)==len(set(graphs))==768 and train.isdisjoint(graphs)
    print('Verified 1536 direct outputs, 4608 searches, 7680 products and 983040 labels')
