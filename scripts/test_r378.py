"""Independent answer ranks, packed signatures and class-wise selection replay."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from scipy.special import expit
from test_r350 import votes
from test_r376 import audit


def patterns(mode,trace,y,net):
    ids,answers = np.array(trace).T
    loss = np.count_nonzero(y[ids]!=answers[:,None],axis=0)
    nearest = y[:,np.lexsort((np.arange(len(loss)),loss))[:64]]
    if mode=='T':
        return nearest
    w,v,b,c = net
    x = np.zeros(511,np.float32)
    x[ids] = 2*answers-1
    counts = np.rint(64*expit(np.maximum(x@w+b,0)@v+c)).astype(int)
    rng = np.random.default_rng([378,len(trace),*ids[:36]])
    priority = nearest+rng.random((64,511)).T
    ranks = np.argsort(np.argsort(-priority,axis=1),axis=1)
    z = (ranks<counts[:,None]).astype(np.uint8)
    if mode=='S':
        z = rng.permuted(z.T.copy(),axis=0).T
    assert np.array_equal(z.sum(1),counts)
    return z


def verify_patterns(root):
    lengths = [(q+1).bit_length()-1 for q in range(511)]
    packed = []
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,row in enumerate(map(json.loads,f)):
            if i%128==0:
                with np.load(f'results/r327_retry/{32701+i//128}.npz') as src:
                    tables = np.column_stack([src['edges'],src['masks']]).astype(np.uint8)
                y = np.hstack([votes(chunk) for chunk in np.split(tables,4)])
                with np.load(f'results/r339/{33901+i//128}.npz') as src:
                    net = tuple(src.values())
            factors = np.rint(1e6*np.tanh(np.array(row['w'])/2000)**2).astype(int)[lengths]
            for mode in 'JST':
                trace = row[mode]['trace']
                order = list(range(511))
                random.Random(row['key']+610000000).shuffle(order)
                for q,_ in trace[:36]:
                    order.remove(q)
                for start in (36,42):
                    z = patterns(mode,trace[:start],y,net)
                    packed.append(np.packbits(z,axis=1))
                    groups = [np.arange(64)]
                    for q,_ in trace[start:start+6]:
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
    return np.array(packed).reshape(384,3,2,511,8)


if __name__=='__main__':
    root = Path(sys.argv[1])
    audit(root,sys.argv[2],378)
    patterns_path = root/'patterns.npz'
    data = verify_patterns(root)
    if patterns_path.exists():
        with np.load(patterns_path) as src:
            assert np.array_equal(data,src['packed'])
    else:
        np.savez_compressed(patterns_path,packed=data)
    print('Verified 2304 generated or retrieved pattern sets')
