"""Validate all grid values and tabulate setup-inclusive wall times."""
import gzip
import io
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys
import numpy as np


def verify(root,exe,fit,grid):
    path = root/f'{fit}.bin'
    data = path.read_bytes()
    assert len(data)==35700*316
    with gzip.open(root/f'{fit}.bin.gz','xb') as dst:
        dst.write(data)
    with gzip.open(root/f'{fit}.bin.gz','rb') as src:
        assert src.read()==data
    path.unlink()
    policies = np.frombuffer(data,np.uint8).reshape(35700,2,158)
    nodes = (Path('results/r419')/f'80-{fit}.txt').read_text().splitlines()
    assert int(nodes[0])==len(nodes)-1
    tree = [list(map(float,line.split())) for line in nodes[1:]]
    for spec,row in zip(grid,policies[:,1]):
        i = 0
        while tree[i][0]>=0:
            col,left,right,cut = tree[i]
            i = int(left if spec[int(col)]<=cut else right)
        assert row.tolist()==tree[i][4:]
    values = np.loadtxt(io.BytesIO(subprocess.check_output([exe],input=data)))
    assert values.shape==(35700,2)
    np.savez_compressed(root/f'{fit}-values.npz',costs=values)
    return values[:,1]/values[:,0]-1


def main(root,exe):
    with gzip.open(root/'runs.jsonl.gz') as src:
        timings = list(map(json.loads,src))
    assert len(timings)==7200
    train = set(map(tuple,np.load('results/r419/specs.npy')[:2048]))
    grid = [t for t in product(range(1,36),range(1,36),range(1,31)) if t[0]!=t[1]]
    unseen = np.array([t not in train for t in grid])
    assert unseen.sum()==35700-2048
    meta = json.loads(Path('results/r419/meta.json').read_text())
    summary = []
    for fit in range(41911,41914):
        seed = fit+90
        training = next(r for r in meta['fits'] if r['n']==80 and r['seed']==fit)
        offline = sum(training[k] for k in ('teacher_ns','fit_ns','pack_ns'))
        error = verify(root,exe,fit,grid)
        ids = list(range(35700))
        random.Random(seed).shuffle(ids)
        item = dict(fit=fit,training_ns=offline,tree_bytes=training['bytes'],
                    grid_loss=float(error.mean()),held_out=float(error[unseen].mean()))
        for regime,period in [('broad',35700),('hot',256)]:
            records = {}
            for n in (1000,10000,30000,100000):
                order = np.resize(ids[:period],n)
                cost = {}
                for a in 'DTEL':
                    job = a if period==35700 else a.lower()
                    runs = sorted((rep,setup+populate+online+(offline if a=='T' else 0))
                                  for s,f,rep,j,k,setup,populate,online in timings
                                  if (s,f,j,k)==(seed,fit,job,n))
                    assert [r for r,t in runs]==[0,1,2]
                    cost[a] = [t for r,t in runs]
                med = {a:sorted(v)[1] for a,v in cost.items()}
                saving = 1-med['T']/min(med[a] for a in 'DEL')
                records[n] = dict(unique=min(n,period),excess=float(error[order].mean()),
                                  ns=cost,median_ns=med,saving=saving)
            item[regime] = records
        primary = item['broad'][30000]
        item['pass'] = primary['saving']>=.20 and primary['excess']<=.01
        summary.append(item)
    passes = sum(t['pass'] for t in summary)
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(dict(status='PASS' if passes==3 else 'FAIL' if not passes else 'UNCERTAIN',
                              fits=summary),indent=2),file=dst)


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
