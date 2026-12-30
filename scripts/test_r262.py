"""Boundary checks for the fixed 16-way likelihood compiler."""
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r262 import decide
from r248 import pack

assert decide(3,[3]+[4]*15)=='rescan'
assert decide(3,[2,2]+[3]*14)=='rescan'
assert decide(3,[2]*16)=='complete'
assert decide(3,[2]+[3]*15)=='majority'
tables = np.arange(16*11,dtype=np.uint8).reshape(16,11)
for gap in range(1,13):
    # Include the largest possible weight and the closest competitors.
    weights = np.array([19**gap]+[19**(gap-1)]*15,dtype=np.int64)
    assert int(weights.sum())==19**gap+15*19**(gap-1)
    assert 2*int(weights[0])<2**63
    assert pack(tables,weights)==bytes(2)+tables[0].tobytes()
print('cutoff, tie, majority and int64 boundaries passed')
