"""Reconstruct each ordered window and verify paired tapes independently."""
import sys
from pathlib import Path
import numpy as np
from check_r427 import split


def audit(root):
    train = set(list(split())[:2048])
    grid = [(s,l,p) for s in range(1,36) for l in range(1,36)
            if s!=l for p in range(1,31)]
    pool = np.random.default_rng(42700).permutation([i for i,t in enumerate(grid) if t not in train])
    for seed in range(42901,42904):
        rng = np.random.default_rng(seed)
        order = rng.permutation(pool)
        positions = np.array([rng.permutation(20000)%10000 for _ in range(8)])
        draws = rng.integers(100,size=(160000,80))
        for k in (0,2000,3000):
            with np.load(root/str(k)/f'{seed}.npz') as f:
                ids = order[positions+k*np.arange(8)[:,None]]
                assert np.array_equal(ids,f['ids'])
                rates = np.asarray(grid)[ids.ravel()]
                tape = np.unpackbits(f['x'],axis=1)
                for j,start,end in [(0,0,64),(1,64,80)]:
                    assert np.array_equal(tape[:,start:end],draws[:,start:end]<rates[:,j,None])


if __name__=='__main__':
    audit(Path(sys.argv[1]))
