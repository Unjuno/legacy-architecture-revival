"""Check archived table ordering with signed feature values and replay paired gates."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
report = json.loads((root/'report.json').read_text())
for seed in range(50901,50904):
    blob = (root/f'{seed}.table').read_bytes()
    records = np.frombuffer(blob,dtype=[('key','<u4'),('values','<u2',(8,))])
    assert len(records)==meta['keys']
    ids = records['key'].astype(np.int64)
    assert np.all(np.diff(ids)>0)
    if meta.get('first')==51101:
        lines = (root/'witness.txt').read_text().splitlines()
        assert ids.tolist()==[int(line.split()[0]) for line in lines[1:]]
    x = ((ids[:,None] >> np.arange(28,-1,-4)) & 15).astype(float)
    with np.load(f'results/r509/{seed}.npz') as net:
        a,b,c,d = [net[f'arr_{i}'] for i in range(4)]
    assert (root/f'{seed}.bin').read_bytes()==b''.join(v.astype('<f8').tobytes() for v in [a,b,c,d])
    for j,k in enumerate((2,6,16,64,4,12,32,128)):
        z = np.maximum(0,np.column_stack((x,np.full(len(x),np.log2(k))))@a+c)@b+d
        bins = np.floor(z.ravel()*1e10+.5).astype(int).tolist()
        order = {score:i for i,score in enumerate(sorted(set(bins)))}
        assert records['values'][:,j].tolist()==[order[s] for s in bins]
rows = [json.loads(line) for line in (root/'blocks.jsonl').read_text().splitlines()]
tasks = [json.loads(line) for line in Path('results/r509/runs.jsonl').read_text().splitlines()]
first = meta.get('first',51001)
assert [r['seed'] for r in rows]==list(range(first,first+21))
for i,r in enumerate(rows):
    assert r['fit']==50901+i%3
    for arm,v in r['results'].items():
        name = 'switch' if arm=='2' else 'multi'+str(r['fit'])
        assert v[2]==4*sum(sum(t['picks'][name]) for t in tasks)
a = np.array([[r['results'][str(j)] for j in range(3)] for r in rows])
assert (np.median(a[:,:,0],axis=0)/16384).tolist()==report['ns']
assert np.median(a[:,:,1],axis=0).tolist()==report['peak_kib']
assert np.sort(a[:,0,0]/a[:,1,0])[[0,5,10,15,20]].tolist()==report['ratio']
assert report['bytes']==[len((root/'50901.bin').read_bytes()),len(blob),0]
print('PASS',len(records)*8*3,'rank entries and',len(rows),'blocks')
