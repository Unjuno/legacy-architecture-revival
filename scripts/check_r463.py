"""Verify that each shorter input is an ordered subsequence of the next."""
import numpy as np
from background463 import workloads

for seed in range(46201,46225):
    prev = None
    for h,x,tape in workloads(seed):
        assert x.shape==(h*80000,3) and tape.shape==(len(x),80)
        assert np.count_nonzero(x[:,0]<=3)==9412
        assert len(np.unique(x[:,2]))==len(x)
        if prev is not None:
            old,bits = prev
            keep = np.isin(x[:,2],old[:,2])
            assert np.array_equal(x[keep],old)
            assert np.array_equal(tape[keep],bits)
            assert np.all(x[~keep,0]>3)
        prev = x,tape
print('All 24 ordered input and tape inclusions verified.')
