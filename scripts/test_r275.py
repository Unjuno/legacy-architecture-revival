"""Exercise early stops, repeated queries, integer guards and invalid inputs."""
import sys
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r275 import adapter, original

native,used = adapter(sys.argv[1])
rng = np.random.default_rng(275)
for gap in (0,1,12,23,24,48):
    for n in range(5):
        pool = rng.integers(0,5,size=(256,12),dtype=np.uint8)
        pool[:,0] = rng.integers(0,gap+1,size=256)
        pool[0,0],pool[-1,0] = 0,gap
        pool[:,11] = rng.integers(1,31,size=256)
        def answer(q,j):
            return (q+j)%2
        def stop(loss,left):
            return 4-left==n
        assert native(pool,answer,stop)==original(pool,answer,stop)
assert len(used)==10
pool = np.zeros((256,12),np.uint8)
assert native(pool,answer,stop)==[[0,j%2] for j in range(4)]
for col,value in [(0,49),(10,5),(11,32)]:
    bad = pool.copy()
    bad[-1,col] = value
    try:
        native(bad,answer,stop)
    except ValueError:
        continue
    raise AssertionError(col)
print('30 paired boundaries, constant vote tie and three rejections passed')
