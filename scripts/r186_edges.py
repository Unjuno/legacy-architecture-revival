"""Independent lazy cache accounting on tied and mixed native inputs."""
import ctypes as ct
import numpy as np
import sys
from dfa_five import catalogue

fn = ct.CDLL(sys.argv[1]).select186
callback = ct.CFUNCTYPE(ct.c_int,ct.c_int,ct.c_int)
fn.argtypes = [ct.c_int,ct.c_void_p,callback,ct.c_void_p,ct.c_void_p]
pool = np.zeros((1024,12),np.uint8)
trace = np.empty((16,2),np.int32)
stats = np.empty(3,np.int32)

def run(mode,answer):
    return fn(mode,pool.ctypes.data,callback(answer),trace.ctypes.data,stats.ctypes.data)

for mode in range(2):
    assert run(mode,lambda q,j:0)==-2
    for col,value in [(0,41),(1,5),(10,5),(11,32)]:
        pool[-1,col] = value
        assert run(mode,lambda q,j:0)==-1
        pool[-1,col] = 0
t,valid = catalogue()
rng = np.random.default_rng(186)
for trial in range(12):
    idx = rng.choice(np.flatnonzero(valid.any(1)),1024,replace=False)
    pool[:,1:11] = t[idx]
    for i,k in enumerate(idx):
        pool[i,11] = 1+rng.choice(np.flatnonzero(valid[k]))
    pool[:,0] = (0 if trial==0 else 40 if trial==1 else rng.integers(0,8,1024))
    labels = rng.integers(0,2,16).tolist()
    levels = [np.zeros((1024,1),int)]
    for _ in range(8):
        child = 1+2*levels[-1][:,:,None]+np.array([0,1])
        levels.append(pool[np.arange(1024)[:,None,None],child].reshape(1024,-1))
    votes = (pool[:,11,None]>>np.hstack(levels))&1
    loss = pool[:,0].astype(int)
    seen = set()
    single = 0
    expected = []
    for y in labels:
        top = loss.argsort(kind='stable')[:16]
        seen.update(top)
        single += 1024-len(seen)
        count = votes[top].sum(0)
        q = np.argmax(np.where(votes[top[0]]!=votes[top[1]],count*(16-count),-1))
        expected.append([int(q),y])
        loss += votes[:,q]!=y
    for mode in range(2):
        assert run(mode,lambda q,j:2)==-3
        assert run(mode,lambda q,j:labels[j])==loss.argmin()
        assert trace.tolist()==expected
        if mode:
            assert stats.tolist()==[len(seen),single,256*511]
print('12 pools in both modes matched, including ties, cache work and invalid inputs.')
