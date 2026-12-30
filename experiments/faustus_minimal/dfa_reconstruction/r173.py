import ctypes as c
import itertools
import json
import random
import sys
import time
from pathlib import Path
import numpy as np
import r110_family_generalization as m


def probabilities(z,n=4):
    x = z[:,:2*n*n].reshape(-1,2,n,n)
    p = np.exp(x-x.max(-1,keepdims=True))
    return p/p.sum(-1,keepdims=True), 1/(1+np.exp(-z[:,2*n*n:]))


def objective(z,x,y,n=4):
    p,a = probabilities(z,n)
    h = np.zeros((*y.shape,n))
    h[:,:,0] = 1
    history = []
    for bit in x:
        history.append(h)
        h = np.where(bit[:,:,None]<0,h,
                     (h@p[:,0])*(bit==0)[:,:,None]+(h@p[:,1])*(bit==1)[:,:,None])
    err = (h*a[:,None]).sum(-1)-y
    g = 2*err/y.shape[1]
    da = (h*g[:,:,None]).sum(1)*a*(1-a)
    dh = g[:,:,None]*a[:,None]
    dp = np.zeros_like(p)
    for bit,prev in zip(x[::-1],history[::-1]):
        grad = dh*(bit<0)[:,:,None]
        for s in range(2):
            part = dh*(bit==s)[:,:,None]
            dp[:,s] += prev.transpose(0,2,1)@part
            grad += part@p[:,s].transpose(0,2,1)
        dh = grad
    dz = p*(dp-(p*dp).sum(-1,keepdims=True))
    return (err**2).mean(1),np.c_[dz.reshape(len(z),2*n*n),da]


def fit(rows,seed,steps=240,n=4):
    width = len(rows[0]['F']['trace'])
    assert all(len(r['F']['trace'])==width for r in rows)
    x = np.full((8,len(rows),width),-1,np.int8)
    y = np.zeros((len(rows),width))
    for i,r in enumerate(rows):
        for j,(q,v) in enumerate(r['F']['trace']):
            w = m.WORDS[q]
            x[:len(w),i,j] = [ch=='b' for ch in w]
            y[i,j] = v
    z = np.random.default_rng(seed).normal(0,.5,(len(rows),2*n*n+n))
    u = v = 0
    for step in range(1,steps+1):
        loss,g = objective(z,x,y,n)
        u = .9*u+.1*g
        v = .999*v+.001*g*g
        z -= .08*(u/(1-.9**step))/(np.sqrt(v/(1-.999**step))+1e-8)
    p,a = probabilities(z,n)
    return np.c_[p.reshape(len(rows),2*n*n),a].astype(np.float32),objective(z,x,y,n)[0]


def main():
    out = Path(sys.argv[1])
    out.mkdir()
    lib = c.CDLL(sys.argv[2])
    for f in (lib.indexed,lib.learned):
        f.argtypes = [c.c_void_p,c.c_char_p,c.c_uint,c.c_void_p]
        f.restype = None
    cat = m.build_catalog()
    clock = time.perf_counter_ns
    for seed in range(17301,17304):
        rows = list(map(json.loads,Path(f'results/r170/{seed-300}.jsonl').read_text().splitlines()))
        start = clock()
        weights,loss = fit(rows,seed)
        duration = clock()-start
        assert np.isfinite(weights).all()
        with (out/f'{seed}.jsonl').open('x') as fh:
            for i,r in enumerate(rows):
                key = seed*1000+i
                rng = random.Random(key)
                raw = ''.join(rng.choices('ab',k=65*64)).encode()
                w = weights[i]
                assert w.ctypes.data%16==0
                t,a = cat[r['F']['chosen']][:2]
                start = clock()
                d = np.array([*t,a],np.uint8)
                d_ns = clock()-start
                start = clock()
                trans = w[:32].reshape(2,4,4).argmax(-1).T.ravel()
                hard = np.array([*trans,sum(1<<j for j in range(4) if w[32+j]>=.5)],np.uint8)
                h_ns = clock()-start
                orders = list(itertools.permutations('DNH'))
                rng.shuffle(orders)
                buf = (c.c_uint8*64)()
                samples,outputs = [],{}
                for arm in itertools.chain.from_iterable(orders):
                    f = lib.learned if arm=='N' else lib.indexed
                    ptr = dict(D=d,N=w,H=hard)[arm].ctypes.data
                    cpu = time.thread_time_ns()
                    start = clock()
                    for _ in range(16):
                        f(ptr,raw,65,buf)
                    wall = clock()-start
                    samples.append([arm,wall,time.thread_time_ns()-cpu])
                    assert outputs.setdefault(arm,list(buf))==list(buf)
                print(json.dumps(dict(key=key,target=r['target'],chosen=r['F']['chosen'],
                      weights=w.tolist(),hard=hard.tolist(),mse=loss[i],batch_fit_ns=duration,
                      d_ns=d_ns,h_ns=h_ns,samples=samples,outputs=outputs)),file=fh)
                assert time.process_time()<300


if __name__=='__main__':
    main()
