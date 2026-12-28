"""Rebuild deletion sets and rerank surviving tables independently."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r368 import check
from test_r350 import votes


def verify(root):
    lengths = [(q+1).bit_length()-1 for q in range(511)]
    with gzip.open(root/'tasks.jsonl.gz','rt') as f, gzip.open('results/r379/tasks.jsonl.gz','rt') as src:
        for r,old in zip(map(json.loads,f),map(json.loads,src),strict=True):
            assert all(r[k]==old[k] for k in ('gold','key','w'))
            for a in 'CT':
                assert all(r[a][k]==old[a][k] for k in ('trace','model','cost','exact','labels','correct'))
            pool = np.frombuffer(bytes.fromhex(old['pool']),np.uint8).reshape(1024,12)
            bank = list(map(bytes,pool[:,1:]))
            y = votes(pool[:,1:])
            t,b = r['gold']
            key = r['key']
            graph = [i for i,z in enumerate(bank) if z[:10]==bytes(t)]
            target = [i for i,z in enumerate(bank) if z==bytes(t+[b])]
            others = sorted(set(range(1024))-set(graph))
            random.Random(key+380000000).shuffle(others)
            first = sorted(set(range(64))-set(target))
            picks = [random.Random(key+380000001).choice(first)] if target else []
            expected = dict(C=[],X=target,G=graph,R=others[:len(target)],K=others[:len(graph)],P=picks)
            factors = np.rint(1e6*np.tanh(np.array(r['w'])/2000)**2).astype(int)[lengths]
            for a,removed in expected.items():
                assert r[a]['removed']==removed
                trace = r[a]['trace']
                order = list(range(511))
                random.Random(key+610000000).shuffle(order)
                for q,_ in trace[:36]:
                    order.remove(q)
                available = set(range(1024))-set(removed)
                for n,selected in zip((36,42),r[a]['selected'],strict=True):
                    qs,answers = np.array(trace[:n]).T
                    loss = np.count_nonzero(y[qs]!=answers[:,None],axis=0)
                    if n==36:
                        assert np.array_equal(loss,pool[:,0])
                    assert selected==sorted(available,key=lambda i:(loss[i],bank[i]))[:64]
                    z = y[:,selected]
                    groups = [np.arange(64)]
                    for q,_ in trace[n:n+6]:
                        scores = np.zeros(511,int)
                        for g in groups:
                            yes = z[:,g].sum(1,dtype=int)
                            scores += yes*(len(g)-yes)*factors
                        if not scores[order].any():
                            yes = z.sum(1,dtype=int)
                            scores = yes*(64-yes)*factors
                        assert q==max(order,key=scores.__getitem__)
                        order.remove(q)
                        groups = [h for g in groups for bit in (0,1)
                                  if len(h:=g[z[q,g]==bit])>1]


if __name__=='__main__':
    root = Path(sys.argv[1])
    verify(root)
    check(root,sys.argv[2],379,replay_arms='CXGRKPT')
