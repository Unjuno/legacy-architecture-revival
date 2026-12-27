"""Reconstruct all R187 shortlists and native predictions independently."""
import json, sys, random
from pathlib import Path
import multiprocessing as mp
import numpy as np
from prefix_replay import full,m,target_index,valid,full_pool,check_pool
from r173 import objective

root = Path(sys.argv[1])
matched = sys.argv[2:]==['--r234']
certified = sys.argv[-1]=='--r282'
source = Path('results/r232') if matched else root
first,size,length = (28201,256,70) if certified else (23201,256,70) if matched else (18701,128,69)
rows = list(map(json.loads,(source/('runs.jsonl' if certified else 'tasks.jsonl')).open()))
logs = list(map(json.loads,(source/'acquired.jsonl').open()))
assert len(rows)==len(logs)==3*size
seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
for cycle in (178,179,180,183):
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,open(f'results/r{cycle}/tasks.jsonl')))
with np.load('results/r181/train.npz') as train:
    seen.update(map(tuple,train['y'][:,:50].reshape(-1,10,5).argmax(2)))
panel = json.load(open('results/r152/panels.json'))['panel']
for r in rows:
    t,a = r['gold']
    assert tuple(t) not in seen and valid[target_index[tuple(t)],a-1]
    seen.add(tuple(t))


def check_gradient(n):
    rng = np.random.default_rng(187)
    z = rng.normal(size=(2,2*n*n+n))
    x = rng.integers(-1,2,(8,2,56))
    y = rng.integers(2,size=(2,56))
    _,grad = objective(z,x,y,n)
    errors = []
    for i in range(z.shape[1]):
        delta = np.zeros_like(z)
        delta[:,i] = 1e-5
        fd = (objective(z+delta,x,y,n)[0]-objective(z-delta,x,y,n)[0])/2e-5
        errors.append(abs(fd-grad[:,i]).max())
    assert max(errors)<1e-8
    return float(max(errors))


def sum5(x):
    return ((x[:,:,0]+x[:,:,1])+(x[:,:,2]+x[:,:,3]))+x[:,:,4]


def check_models(w,trace,mse,bits):
    assert np.all((0<=w)&(w<=1))
    trans = w[:,:50].reshape(4,2,5,5)
    assert np.allclose(trans.sum(-1),1,rtol=1e-6)
    errors = []
    for q,y in trace:
        state = np.tile([1.,0,0,0,0],(4,1))
        for ch in m.WORDS[q]:
            state = np.einsum('ij,ijk->ik',state,trans[:,int(ch=='b')])
        errors.append(((state*w[:,50:]).sum(1)-y)**2)
    assert np.allclose(np.mean(errors,0),mse,atol=1e-6,rtol=0)
    state = np.zeros((4,64,5),np.float32)
    state[:,:,0] = 1
    for bit in bits.T:
        state = sum5(state[:,:,:,None]*trans[:,bit])
    return (sum5(state*w[:,None,50:])>=.5).astype(int)


def run(block):
    seed = first+block
    fit = np.load(root/f'{seed}.npz')
    tests = list(map(json.loads,(root/f'{seed}.jsonl').open()))
    assert len(tests)==size
    records = []
    if matched:
        previous = list(map(json.loads,(source/f'{seed}.jsonl').open()))
    for i,test in enumerate(tests):
        r,log = rows[size*block+i],logs[size*block+i]
        key = seed*1000+i
        if certified:
            assert r['key']==seed*10000+i and test['key']==log['key']==key
            arm = r['arms']['0']
            trace = arm['trace']
            assert log['model']==list(bytes.fromhex(arm['table']))
            # The last four use an independent stream only after a tie.
            def consistent(split):
                base = random.Random(r['key'])
                suffix = random.Random(r['key']+600000000)
                return all(m.accepts(*r['gold'],m.WORDS[q])^int(
                    (base if j<split else suffix).random()<.05)==y
                    for j,(q,y) in enumerate(trace))
            assert any(consistent(n) for n in (len(trace),len(trace)-4) if 48<=n<=52)
            d = dict(exact=int(m.equivalent((log['model'][:10],log['model'][10]),r['gold'])))
        else:
            assert r['key']==log['key']==test['key']==key
            rng = random.Random(key)
            assert r['noise']==[int(rng.random()<.05) for _ in range(44 if matched else 56)]
            qs = panel+random.Random(key+1000000).sample([q for q in range(511) if q not in panel],32)[:16]
            assert r['trace']==[[q,m.accepts(*r['gold'],m.WORDS[q])^z] for q,z in zip(qs,r['noise'])]
            d = check_pool(r,log,full_pool(r),0,4) if matched else full(r,log)
            trace = r['trace']+log['trace']
        rng = random.Random(key+500000000)
        raw = ''.join(rng.choices('ab',k=length*64))
        bits = np.array([int(ch=='b') for ch in raw]).reshape(64,length)
        order = rng.sample('ASHD',4)
        assert [k for k,t in test['samples']]==sum((order[j:]+order[:j] for j in range(4)),[])
        w,mse = fit['weights'][:,i],fit['mses'][:,i]
        pred = check_models(w,trace,mse,bits)
        j = fit['best'][i]
        assert j==np.argmin(mse)
        outputs = test['outputs']
        if matched:
            assert outputs['D']==previous[i]['outputs']['D']
        assert outputs['A']==pred[0].tolist() and outputs['S']==pred[j].tolist()
        hard = [int(w[j,5*(5*(k%2)+k//2):5*(5*(k%2)+k//2+1)].argmax()) for k in range(10)]
        hard.append(int((w[j,50:]>=.5)@np.array([1,2,4,8,16])))
        assert test['hard']==hard
        words = [raw[k:k+length] for k in range(0,len(raw),length)]
        truth = np.array([m.accepts(*r['gold'],x) for x in words])
        for arm,model in [('H',hard),('D',log['model'])]:
            assert outputs[arm]==[m.accepts(model[:10],model[10],x) for x in words]
        rec = dict(key=key,D_exact=d['exact'],H_exact=int(m.equivalent((hard[:10],hard[10]),r['gold'])))
        for k in 'ASHD':
            calls = [t/16 for arm,t in test['samples'] if arm==k]
            assert len(calls)==4 and min(calls)>0
            rec[k] = [float(np.mean(truth==outputs[k])),np.mean(calls)]
        records.append(rec)
    return records


report = dict(gradient=[check_gradient(n) for n in [4,5]])
with mp.get_context('fork').Pool(3) as workers:
    blocks = workers.map(run,range(3))
with (root/'scores.jsonl').open('x') as fh:
    for records in blocks:
        for rec in records:
            print(json.dumps(rec),file=fh)
print(json.dumps(report))
