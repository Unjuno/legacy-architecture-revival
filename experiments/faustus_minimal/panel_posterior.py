"""R854 shared cutoff model for complete panels of twelve-type supports."""
import numpy as np


def compile_panel(cache,p):
    """Each CDF conditions on one feasible probe row and one latent value."""
    keys = {row:i for i,row in enumerate(cache)}
    factors = np.array([v[1] for v in cache.values()])
    joint = np.eye(6)*p+(1-p)/6
    feasible = np.array([[k in v[0] for k in range(1,7)] for v in cache.values()])
    mass = feasible[:,:,None]*joint
    cdf = mass.cumsum(axis=1)[:,:5,:]/factors[:,None,:]
    return keys,factors,cdf


def infer_panel(jobs,compiled):
    keys,factors,cdf = compiled
    ids = np.array([[keys[tuple(row)] for row in z] for (_,z),_ in jobs])
    weights = factors[ids].prod(axis=1)
    cumulative = np.einsum('bijk,bk->bij',cdf[ids],weights)
    half = weights.sum(axis=1)[:,None,None]*(.5*(1-1e-12))
    return (1+(cumulative<half).sum(axis=2)).tolist()
