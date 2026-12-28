"""Nested conditional early rates, with common price, late rate and tape noise."""
import numpy as np

COUNTS = (1600,9412,24000)
N = 160000


def mixtures(seed):
    rng = np.random.default_rng(seed+50)
    x = rng.uniform([3,1,1],[35,35,30],(N,3))
    assert x[:,0].min()>3
    early = rng.uniform(1,3,N)
    rank = rng.permutation(N)
    noise = rng.random((N,80))
    for k in COUNTS:
        z = x.copy()
        z[rank<k,0] = early[rank<k]
        tape = (noise < np.where(np.arange(80)<64,z[:,0,None],z[:,1,None])/100).astype('u1')
        yield k,z,tape
