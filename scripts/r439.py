"""Paired frozen CART and untrained controls on continuous streams."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r435 import quantize, score, verdict
from r431 import check_trace

SEEDS = range(43901,43904)
SIZES = (20000,5000)


def inputs(seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    grids = [rng.uniform(lo,hi,(n,3)) for n,lo,hi in
             zip(SIZES,([1,1,1],[3,1,20]),([35,35,30],[5,5,30]))]
    for x in grids:
        rates = x[:,(np.arange(80)>=64).astype(int)]
        yield x,(rng.random(rates.shape)<rates/100).astype('u1')


def collect(root,worker):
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
        for seed in SEEDS:
            payload = b''.join(v.tobytes() for pair in inputs(seed) for v in pair)
            proc = subprocess.run([worker,str(seed),f'results/r419/80-{seed-1990}.txt'],
                                  input=payload,capture_output=True,check=True)
            src = io.BytesIO(proc.stdout)
            timings = iter(proc.stderr.decode().splitlines())
            for x,tape in inputs(seed):
                n = len(x)
                data = dict(grid=x,tape=np.packbits(tape,axis=1),
                            opt=np.frombuffer(src.read(n*8),'<f8'),
                            projected=np.frombuffer(src.read(n*8),'<f8'))
                for _ in range(20):
                    size,r,a,u,t,c = next(timings).split()
                    assert int(size)==n
                    for name,width in [(a,158),(a+'_trace',3)]:
                        v = np.frombuffer(src.read(n*width),'u1').reshape(n,width)
                        assert np.array_equal(data.setdefault(name,v),v)
                    print(json.dumps([seed,n,int(r),a,int(u),int(t),int(c)]),file=log)
                np.savez_compressed(root/f'{seed}-{n}.npz',**data)
            assert not src.read() and not list(timings)


def predict(fit,x):
    lines = Path(f'results/r419/80-{fit}.txt').read_text().splitlines()
    nodes = [line.split() for line in lines[1:]]
    assert len(nodes)==int(lines[0])
    result = np.zeros((len(x),158),'u1')
    stack = [(0,np.arange(len(x)))]
    while stack:
        i,ix = stack.pop()
        col,left,right,cut,*leaf = nodes[i]
        if int(col)<0:
            result[ix] = np.array(leaf,dtype='u1')
        else:
            yes = x[ix,int(col)]<=float(cut)
            stack.extend([(int(left),ix[yes]),(int(right),ix[~yes])])
    return result


def report(root):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==120
    train = json.loads(Path('results/r419/meta.json').read_text())['fits']
    blocks = []
    for seed in SEEDS:
        fit = seed-1990
        h = next(z for z in train if z['n']==80 and z['seed']==fit)
        training = sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns'))
        for x,tape in inputs(seed):
            n = len(x)
            with np.load(root/f'{seed}-{n}.npz') as f:
                assert np.array_equal(x,f['grid']) and np.array_equal(tape,np.unpackbits(f['tape'],axis=1))
                opt = f['opt']
                keys = quantize(x,'H')
                assert np.max(abs(score(x,f['A'])-opt))<1e-9
                assert np.max(abs(score(keys,f['L'])-f['projected']))<1e-9
                assert np.array_equal(predict(fit,x),f['T'])
                mask = x[:,0]<=3
                assert np.array_equal(np.where(mask[:,None],f['A'],f['T']),f['B'])
                arms = {}
                for a,count in dict(A=n,L=len(np.unique(keys,axis=0)),T=0,B=int(mask.sum())).items():
                    samples = sorted((r,u,t) for s,k,r,b,u,t,c in runs
                                     if (s,k,b,c)==(seed,n,a,count) and 0<u<t)
                    assert [r for r,_,_ in samples]==list(range(5))
                    session = sorted(t for _,_,t in samples)[2]
                    creation = training if a in 'TB' else 0
                    cpu = session+creation
                    check_trace(f[a],np.arange(n),tape,f[a+'_trace'])
                    gap = score(x,f[a])-opt
                    assert gap.min()>-1e-9
                    if a=='A':
                        gap[:] = 0
                    relative = gap/opt
                    arms[a] = dict(solves=count,training_ns=creation,session_ns=session,cpu_ns=cpu,
                                   setup_ns=sorted(u for _,u,_ in samples)[2],
                                   mean=float(relative.mean()),maximum=float(relative.max()),
                                   above=int((relative>.01).sum()),extra=float(gap.sum()),
                                   avoidable_ns=float(cpu+80000*gap.sum()),
                                   total_ns=float(cpu+80000*(opt+gap).sum()))
            best = min(arms[a]['avoidable_ns'] for a in 'AL')
            for a in 'TB':
                m = arms[a]
                m['saving'] = 1-m['avoidable_ns']/best
                m['passed'] = m['saving']>=.05 and m['mean']<=.01
            blocks.append(dict(seed=seed,fit=fit,n=n,arms=arms))
    return dict(status={a:verdict([r['arms'][a]['passed'] for r in blocks
                                   if r['n']==20000]) for a in 'TB'},blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        collect(root,sys.argv[2])
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
