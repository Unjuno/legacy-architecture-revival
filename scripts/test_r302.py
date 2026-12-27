"""Exhaust two-column patterns and contrast native work with a scalar oracle."""
import ctypes as ct
import itertools
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r302 import bind

fn = bind(ct.CDLL(sys.argv[1]))
cases = 0
order = np.array([510,0],np.int32)
stats = np.zeros(2,np.int32)
for n in range(1,5):
    votes = np.zeros((n,511),np.uint8)
    for weights in itertools.product((0,1,19),repeat=n):
        if 19 not in weights:
            continue
        w = np.array(weights,np.int64)
        floor = min(abs(sum(t*s for t,s in zip(weights,signs)))
                    for signs in itertools.product((-1,1),repeat=n))
        for bits in itertools.product((0,1),repeat=2*n):
            votes[:,510],votes[:,0] = bits[:n],bits[n:]
            margins = [abs(sum((2*int(v)-1)*t for t,v in zip(weights,votes[:,q]))) for q in order]
            for cut in (0,1):
                i = fn(cut,n,2,votes.ctypes.data,w.ctypes.data,order.ctypes.data,stats.ctypes.data)
                assert i==int(margins[1]<margins[0])
                assert stats.tolist()==[1 if cut and margins[0]==floor else 2,
                                       n-weights.count(0) if cut else n]
                cases += 1
print(cases,'native decisions and counters verified')
