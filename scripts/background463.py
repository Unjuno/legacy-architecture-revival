"""Nested background traffic with unchanged regional records."""
import numpy as np
from mix462 import mixtures


def workloads(seed):
    _,x,tape = next(item for item in mixtures(seed) if item[0]==9412)
    rng = np.random.default_rng(seed+3000)
    keep = np.ones(len(x),bool)
    keep[rng.choice(np.flatnonzero(x[:,0]>3),80000,replace=False)] = False
    yield 1,x[keep],tape[keep]
    yield 2,x,tape
    extra = rng.uniform([3,1,1],[35,35,30],x.shape)
    assert extra[:,0].min()>3
    extra_tape = rng.random(tape.shape)<np.where(
        np.arange(80)<64,extra[:,0,None],extra[:,1,None])/100
    original = rng.permutation(320000)<160000
    rates = np.empty((320000,3))
    bits = np.empty((320000,80),'u1')
    rates[original],rates[~original] = x,extra
    bits[original],bits[~original] = tape,extra_tape
    yield 4,rates,bits
