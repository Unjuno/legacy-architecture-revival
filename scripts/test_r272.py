"""Stress packed scoring with large totals and invalid grouped inputs."""
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r272 import library, native, packed, predictions, costs

lib = library(sys.argv[1])
tables = np.zeros((16,11),np.uint8)
tables[-1,10] = 1
loss = np.array([0]*15+[12])
words = b'a'*(256*70)
expected = [256]*15+[15*256*19**12]
assert 2**62<expected[-1]<2**63
for name in ('scalar','grouped'):
    assert native(lib,name,tables,loss,words)==expected
votes = predictions(tables,np.zeros((256,70),np.uint8))
weights = 19**(12-loss)
assert packed(votes,weights)==costs(votes,weights)[1].tolist()==expected
bad = tables.copy()
bad[0,0] = 5
for data,levels,raw in [(bad,loss,words),(tables,loss,words[:-1]+b'x'),
                         (tables,loss[::-1],words),(tables,loss+np.arange(16),words)]:
    try:
        native(lib,'grouped',data,levels,raw)
    except ValueError:
        continue
    raise AssertionError('accepted invalid input')
print('Packed boundary and four grouped rejection tests passed')
