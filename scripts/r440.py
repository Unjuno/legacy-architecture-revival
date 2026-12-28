"""Retain the learned model and the classical cache across matched sessions."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r439 import predict, quantize, score, check_trace, verdict

N = 20000
SEEDS = range(44001,44004)


def inputs(seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    x = rng.uniform([1,1,1],[35,35,30],(4*N,3))
    rates = x[:,(np.arange(80)>=64).astype(int)]
    return x,(rng.random(rates.shape)<rates/100).astype('u1')


def collect(root,worker,source=inputs,seeds=SEEDS):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(affinity=cpu,python=sys.version,numpy=np.__version__,
                cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
                revision=subprocess.getoutput('git rev-parse HEAD'),
                gcc=subprocess.getoutput('g++ -dumpfullversion'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as log:
        for seed in seeds:
            x,tape = source(seed)
            proc = subprocess.run([worker,str(seed),f'results/r419/80-{seed-2090}.txt'],
                                  input=x.tobytes()+tape.tobytes(),capture_output=True,check=True)
            src = io.BytesIO(proc.stdout)
            data = dict(grid=x,tape=np.packbits(tape,axis=1),
                        opt=np.frombuffer(src.read(4*N*8),'<f8'))
            for a in 'ALT':
                data[a] = np.frombuffer(src.read(4*N*158),'u1').reshape(-1,158)
            data['projected'] = np.frombuffer(src.read(4*N*8),'<f8')
            for line in proc.stderr.decode().splitlines():
                r,a,s,u,t,c = line.split()
                v = np.frombuffer(src.read(N*3),'u1').reshape(N,3)
                name = ('L' if a=='C' else a)+s
                assert np.array_equal(data.setdefault(name,v),v)
                print(json.dumps([seed,int(r),a,int(s),int(u),int(t),int(c)]),file=log)
            assert not src.read()
            np.savez_compressed(root/f'{seed}.npz',**data)


def report(root,source=inputs):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==240
    train = json.loads(Path('results/r419/meta.json').read_text())['fits']
    blocks = []
    for seed in SEEDS:
        fit = seed-2090
        h = next(z for z in train if z['n']==80 and z['seed']==fit)
        training = sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns'))
        x,tape = source(seed)
        with np.load(root/f'{seed}.npz') as f:
            assert np.array_equal(x,f['grid']) and np.array_equal(tape,np.unpackbits(f['tape'],axis=1))
            opt = f['opt']
            keys = quantize(x,'H')
            exact,lazy,tree = f['A'],f['L'],f['T']
            assert np.max(abs(score(x,exact)-opt))<1e-9
            assert np.max(abs(score(keys,lazy)-f['projected']))<1e-9
            assert np.array_equal(predict(fit,x),tree)
            mask = x[:,0]<=3
            hybrid = np.where(mask[:,None],exact,tree)
            gaps = {}
            for a,pol in dict(L=lazy,T=tree,B=hybrid).items():
                gaps[a] = score(x,pol)-opt
                assert gaps[a].min()>-1e-9
                for s in range(4):
                    sl = slice(s*N,(s+1)*N)
                    check_trace(pol[sl],np.arange(N),tape[sl],f[a+str(s)])
        gaps['C'] = gaps['L']
        counts = dict(T=[0]*4,B=mask.reshape(4,N).sum(axis=1).tolist(),C=[],L=[])
        seen = set()
        for section in keys.reshape(4,N,3):
            current = set(map(tuple,section))
            counts['C'].append(len(current))
            counts['L'].append(len(current-seen))
            seen.update(current)
        arms = {}
        for a,gap in gaps.items():
            passes = []
            for rep in range(5):
                rows = sorted(r[3:] for r in runs if r[:3]==[seed,rep,a])
                assert [r[0] for r in rows]==list(range(4))
                assert [r[-1] for r in rows]==counts[a]
                assert all((u>0)==(s==0) and t>0 for s,u,t,c in rows)
                passes.append(np.cumsum([u+t for s,u,t,c in rows]))
            charge = training if a in 'TB' else 0
            cpu = np.median(passes,axis=0)+charge
            extra = gap.reshape(4,N).sum(axis=1).cumsum()
            priced = cpu+80000*extra
            arms[a] = dict(solves=counts[a],training_ns=charge,cpu_ns=cpu.astype(int).tolist(),
                           avoidable_ns=priced.tolist(),
                           total_ns=(priced+80000*opt.reshape(4,N).sum(axis=1).cumsum()).tolist(),
                           above=((gap/opt>.01).reshape(4,N).sum(axis=1).cumsum()).tolist(),
                           mean=[float(np.mean((gap/opt)[:j*N])) for j in range(1,5)])
        for a in 'TB':
            for b in 'LC':
                arms[a]['saving_vs_'+b] = [1-u/v for u,v in zip(arms[a]['avoidable_ns'],arms[b]['avoidable_ns'])]
            arms[a]['passed'] = arms[a]['saving_vs_L'][1]>=.05 and arms[a]['mean'][1]<=.01
        blocks.append(dict(seed=seed,fit=fit,arms=arms))
    return dict(status={a:verdict([b['arms'][a]['passed'] for b in blocks]) for a in 'TB'},
                blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        collect(root,sys.argv[2])
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
