"""Small exact controls including ties and overflow beyond int64."""
import itertools
import sys

import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r247 import costs

votes = np.array(list(itertools.product((0,1),repeat=3)),dtype=np.uint8)
for weights in (np.ones(8,int),np.arange(1,9),np.array([19,1,1,1,1,1,1,1])):
    hard,risk = costs(votes,weights)
    direct = [sum(int(w)*int((a!=b).sum()) for w,b in zip(weights,votes)) for a in votes]
    assert risk.tolist()==direct
    if weights.sum()==8:
        assert hard.tolist()==votes.sum(1).tolist()
wide = np.zeros((1024,256),np.uint8)
wide[512:] = 1
_,risk = costs(wide,np.full(1024,19**12,dtype=np.int64))
assert min(risk)==max(risk)==512*256*19**12>2**63
print('Exact cost, tied vote and large-sum checks passed')
