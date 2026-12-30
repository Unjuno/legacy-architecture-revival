"""Audit binary32 arithmetic against all archived feature rankings."""
import json
from math import comb
from pathlib import Path
import subprocess
import sys
import numpy as np
from r504 import local

root = Path(sys.argv[1])
root.mkdir()
tasks = [json.loads(line) for line in Path('results/r509/runs.jsonl').read_text().splitlines()]
levels = np.loadtxt('results/r513/levels.txt',dtype=np.int64)
keys = ((levels[:,0,None]>>np.arange(28,-1,-4))&15)
idx = {tuple(x):i for i,x in enumerate(keys)}
text = ''.join(' '.join(map(str,x))+'\n' for x in keys)
sizes = [2,6,16,64,4,12,32,128]
report = {}
for seed in range(50901,50904):
    w = np.fromfile(f'results/r511/{seed}.bin',dtype='<f8').astype('<f4')
    path = root/f'{seed}.bin'
    w.tofile(path)
    raw = subprocess.check_output([sys.argv[2],'0',path,'0'],input=text,text=True)
    (root/f'{seed}.txt').write_text('\n'.join(line.rstrip() for line in raw.splitlines())+'\n')
    scores = np.fromstring(raw,sep=' ',dtype=np.int64).reshape(693,8)
    a = w[:288].reshape(9,32)
    for k,size in enumerate(sizes):
        x = np.column_stack((keys,np.full(693,np.log2(size)))).astype('f')
        h = np.zeros((693,32),dtype='f')
        for j in range(9):
            h += x[:,j,None]*a[j]
        z = np.maximum(h+w[320:352],0)*w[288:320]
        y = np.full(693,w[-1],dtype='f')
        for j in range(32):
            y += z[:,j]
        assert np.array_equal(np.floor(y.astype(float)*1e10+.5),scores[:,k])
    ranks = np.stack([np.unique(col,return_inverse=True)[1] for col in scores.T],axis=1)
    ref = np.fromfile(f'results/r511/{seed}.table',dtype=[('id','<u4'),('rank','<u2',(8,))])
    assert np.array_equal(ref['id'],levels[:,0])
    chosen,accuracy,changed = [],[],[]
    for j,t in enumerate(tasks):
        e = list(map(tuple,t['task']['edges']))
        picks = scores[[idx[tuple(x)] for x in local(e)]].argmax(axis=0).tolist()
        chosen.append(picks)
        accuracy.append([t['counts'][k][v+1]/comb(256,sizes[k]) for k,v in enumerate(picks)])
        for k,v in enumerate(picks):
            if v!=t['picks'][f'multi{seed}'][k]:
                changed.append([j,k,v])
    (root/f'{seed}.json').write_text(json.dumps(chosen)+'\n')
    report[seed] = dict(rank_changes=int((ranks!=ref['rank']).sum()),changed=changed,
                        accuracy=np.mean(accuracy,axis=0).tolist())
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print([(k,v['rank_changes'],len(v['changed'])) for k,v in report.items()])
