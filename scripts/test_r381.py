"""Scalar subset retrieval and independent two-round replay."""
import ctypes as ct
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r368 import check
from test_r350 import votes
from test_r376 import check_target


def verify(root,so):
    lib = ct.CDLL(so)
    lib.top381.argtypes = [ct.c_void_p]*3
    check(root,so,381,replay_arms='FHQS')
    excluded = set()
    for n in [365,368,369,371,372,373,374,376,377,378,379]:
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as f:
            excluded.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    lengths = [(q+1).bit_length()-1 for q in range(511)]
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        for i,r in enumerate(map(json.loads,src)):
            check_target(r['gold'])
            assert tuple(r['gold'][0]) not in excluded
            if i%128==0:
                perm = np.random.default_rng(381001+i//128).permutation(160675)
            factors = np.rint(1e6*np.tanh(np.array(r['w'])/2000)**2).astype(int)[lengths]
            for a,d in zip('FHQS',(1,2,4,16)):
                rec = r[a]
                bank = np.frombuffer(bytes.fromhex(rec['pool']),np.uint8).reshape(1024,12)
                assert list(map(bytes,bank))==sorted(set(map(bytes,bank)))
                trace = rec['trace']
                if i%16==0:
                    keep = np.zeros(160675,np.uint8)
                    keep[perm[:160675//d]] = 1
                    dest = np.empty_like(bank)
                    x = np.array(trace,np.int32)
                    assert lib.top381(keep.ctypes.data,x.ctypes.data,dest.ctypes.data)==1024
                    assert np.array_equal(dest,bank)
                y = votes(bank[:,1:])
                order = list(range(511))
                random.Random(r['key']+610000000).shuffle(order)
                for q,_ in trace[:36]:
                    order.remove(q)
                for start in (36,42):
                    ids,labels = np.array(trace[:start]).T
                    bad = y[ids]!=labels[:,None]
                    if start==36:
                        assert np.array_equal(bad.sum(0),bank[:,0])
                    cost = np.array(r['w'])[np.array(lengths)[ids]]@bad
                    mass = np.rint(1024*np.exp((cost.min()-cost)/1000)).astype(np.int64)
                    active = np.flatnonzero(mass)
                    yes = y[:,active]@mass[active]
                    base = yes*(mass.sum()-yes)*factors
                    groups = [active]
                    for q,_ in trace[start:start+6]:
                        scores = np.zeros(511,int)
                        for g in groups:
                            yes = y[:,g]@mass[g]
                            scores += yes*(mass[g].sum()-yes)*factors
                        if not scores[order].any():
                            scores = base
                        assert q==max(order,key=scores.__getitem__)
                        order.remove(q)
                        groups = [h for g in groups for bit in (0,1)
                                  if len(h:=g[y[q,g]==bit])>1]
    print('Verified 96 exhaustive subset shortlists and all tail queries')


if __name__=='__main__':
    verify(Path(sys.argv[1]),sys.argv[2])
