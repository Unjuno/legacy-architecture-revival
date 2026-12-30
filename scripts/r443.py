"""Check all rows, independent Bellman costs and charged four-session totals."""
from r442 import collect, occupancy, source, SEEDS, score, verdict
from pathlib import Path
import sys
import subprocess
import json
import numpy as np


def decode(buf,checker):
    offsets = list(map(int,np.frombuffer(buf,'<u4',10)))+[len(buf)]
    ids = np.frombuffer(buf,'<u2',11505,40)
    refs = np.frombuffer(buf[23050:offsets[0]],'u1').reshape(-1,15)
    assert np.array_equal(np.unique(ids),np.arange(len(refs)))
    bits = np.unpackbits(refs,axis=1,bitorder='little').reshape(-1,10,12)
    indexes = bits @ (1<<np.arange(12))
    columns = []
    counts = []
    for j,(lo,hi) in enumerate(zip(offsets,offsets[1:])):
        chunks = np.frombuffer(buf[lo:hi],'u1').reshape(-1,12)
        assert np.array_equal(np.unique(indexes[:,j]),np.arange(len(chunks)))
        counts.append(len(chunks))
        words = np.unpackbits(chunks,axis=1,bitorder='little').reshape(-1,16,6)
        columns.append((words @ (1<<np.arange(6)))[indexes[:,j]])
    rows = np.hstack(columns)
    assert not rows[:,158:].any()
    policies = (rows[ids,:158]+1).astype('u1')
    raw = subprocess.check_output([checker])
    ref = np.frombuffer(raw,dtype=[('policy','u1',158),('opt','<f8')])
    assert np.array_equal(policies,ref['policy'])
    grid = np.array([(i/2,l,p/2) for i in range(6,71) for l in (2,9,26) for p in range(2,61)])
    err = float(np.max(abs(score(grid,policies)-ref['opt'])))
    assert err<1e-9
    return dict(payload=len(buf),rows=len(refs),counts=counts,max_delta=err)


def report(root,checker):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==216
    buf = (root/'44001M.bin').read_bytes()
    info = decode(buf,checker)
    train = json.loads(Path('results/r419/meta.json').read_text())['fits']
    blocks = []
    for seed in SEEDS:
        h = next(z for z in train if z['n']==80 and z['seed']==seed-2090)
        for order in 'MS':
            assert (root/f'{seed}{order}.bin').read_bytes()==buf
            with np.load(source(seed,order)) as f:
                x,opt = f['grid'],f['opt']
                counts,_ = occupancy(x)
                gaps = {a:score(x,f[a])-opt for a in 'LT'}
            arms = {}
            for a in 'PET':
                gap = gaps['T' if a=='T' else 'L']
                times,setup = [],[]
                for rep in range(3):
                    rows = sorted(r[4:] for r in runs if r[:4]==[seed,order,rep,a])
                    assert [r[0] for r in rows]==list(range(4))
                    for s,u,t,c,e,size in rows:
                        assert t>0 and (u>0)==(s==0)
                        assert c==counts[s]['bypass' if a=='P' else a]
                        assert e==(counts[s]['evictions'] if a=='E' else 0)
                        assert size==dict(P=len(buf)+24,E=318388,T=h['bytes'])[a]
                    setup.append(rows[0][1])
                    times.append(np.cumsum([r[1]+r[2] for r in rows]))
                training = sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns')) if a=='T' else 0
                cpu = np.median(times,axis=0)+training
                priced = cpu+80000*gap.reshape(4,-1).sum(axis=1).cumsum()
                arms[a] = dict(bytes=size,setup_ns=sorted(setup)[1],cpu_ns=cpu.astype(int).tolist(),
                               avoidable_ns=priced.tolist(),
                               total_ns=(priced+80000*opt.reshape(4,-1).sum(axis=1).cumsum()).tolist())
            saving = 1-arms['P']['avoidable_ns'][-1]/arms['T']['avoidable_ns'][-1]
            speed = 1-arms['P']['cpu_ns'][-1]/arms['E']['cpu_ns'][-1]
            blocks.append(dict(seed=seed,order=order,arms=arms,saving=saving,speed=speed,
                               passed=saving>=.05 and arms['P']['bytes']<=318388))
    return dict(info=info,vs_tree={o:verdict([b['passed'] for b in blocks if b['order']==o]) for o in 'MS'},
                vs_lru={o:verdict([b['speed']>=.2 for b in blocks if b['order']==o]) for o in 'MS'},
                blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>3:
        collect(root,sys.argv[2],True)
    result = report(root,sys.argv[-1])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
