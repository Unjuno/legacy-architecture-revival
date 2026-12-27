"""Direct disagreement counting over all masks and independently checked order."""
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r228 import m

with np.load('results/r181/train.npz') as f:
    seen = set(map(tuple,f['y'][:,:50].reshape(-1,10,5).argmax(2)))
with open('results/r291/tasks.jsonl') as src:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
with (Path(sys.argv[1])/'tasks.jsonl').open() as src:
    for i,r in enumerate(map(json.loads,src)):
        assert r['key']==(29201+i//128)*1000+i%128
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        for a in 'EL':
            arm = r['data'][a]
            pool = np.frombuffer(bytes.fromhex(arm['pool']),np.uint8).reshape(1024,11)
            high = np.zeros(1024,int)
            for j in range(10):
                col = pool[:,j]
                assert np.all(high>=j//2) and np.all(col<=high+1) and max(col)<5
                high = np.maximum(high,col)
            assert min(high)==4
            masks = np.column_stack((pool[:,10],np.broadcast_to(np.arange(1,31),(1024,30))))
            errors = np.zeros_like(masks)
            for q,y in r['trace']:
                state = np.zeros(1024,int)
                for ch in m.WORDS[q]:
                    state = pool[np.arange(1024),2*state+int(ch=='b')]
                errors += ((masks>>state[:,None])&1)!=y
            match = (pool[:,:10]==t).all(1)
            for mode,part in [('S',slice(0,1)),('J',slice(1,None))]:
                for n in (64,256,1024):
                    e = errors[:n,part]
                    row,k = np.unravel_index(e.argmin(),e.shape)
                    record = arm['arms'][mode]['records'][str(n)]
                    table = bytes(pool[row,:10])+bytes([int(masks[:,part][row,k])])
                    assert record['table']==table.hex() and record['loss']==e.min()
                    assert record['exact']==(list(table)==t+[b])
                    assert record['covered']==bool((match[:n,None] & (masks[:n,part]==b)).any())
assert i==383
print('Verified 786432 rows and 4608 prefix decisions')

# Post hoc diagnosis of the rare covered targets.
with (Path(sys.argv[1])/'tasks.jsonl').open() as src:
    for r in map(json.loads,src):
        rec = r['data']['L']['arms']['J']['records']['1024']
        if rec['covered']:
            noise = sum(m.accepts(*r['gold'],m.WORDS[q])!=y for q,y in r['trace'])
            print(r['key'],noise,rec['errors'],rec['exact'])
