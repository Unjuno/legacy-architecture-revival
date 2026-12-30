"""Inverse supervision and constrained slot proposals, no catalogue at construction."""
import json, sys, random, time, resource
from pathlib import Path
import numpy as np
from sklearn.neural_network import MLPClassifier
from active_policy import policy, m
from five_targets import five_targets

clock = time.perf_counter_ns


def encode(trace):
    x = np.zeros(511,np.float32)
    for q,y in trace:
        x[q] = 2*y-1
    return x


def training(seen,panel):
    examples = five_targets(18100,seen)
    other = sorted(set(range(511))-set(panel))
    rng = random.Random(18100)
    x,y = [],[]
    for _ in range(16384):
        t,a = next(examples)
        qs = panel+rng.sample(other,16)
        x.append(encode([(q,m.accepts(t,a,m.WORDS[q])^int(rng.random()<.05)) for q in qs]))
        y.append([int(v==k) for v in t for k in range(5)]+[(a>>i)&1 for i in range(5)])
    return np.array(x),np.array(y,np.uint8)


def draw(p,u):
    # The current state must be reachable before its first outgoing edge.
    n = 1 if u is None else len(u)
    out = np.zeros((n,11),np.uint8)
    seen = np.ones(n,int)
    for j in range(10):
        k = np.arange(5)
        need = max((j+1)//2+1 if j<9 else 5,5-(9-j))
        legal = (k<=seen[:,None]) & ((seen[:,None]>=need)|(k==seen[:,None]))
        weights = legal*np.maximum(p[5*j:5*j+5],1e-7)
        if u is None:
            v = weights.argmax(1)
        else:
            c = weights.cumsum(1)
            v = (c<=u[:,j,None]*c[:,4,None]).sum(1)
        out[:,j] = v
        seen += v==seen
    assert (seen==5).all()
    bits = p[50:] >= (.5 if u is None else u[:,10:])
    out[:,10] = bits @ (1<<np.arange(5))
    return out


def minimal(t):
    # Signatures of suffixes of length <=3 distinguish minimal five-state DFAs.
    h = (t[:,10,None]>>np.arange(5))&1
    idx = np.arange(len(t))[:,None]
    for shift in (1,3,7):
        h = (h&1) | (h[idx,t[:,:10:2]]<<1) | (h[idx,t[:,1:10:2]]<<(1+shift))
    return (np.diff(np.sort(h,axis=1),axis=1)>0).all(1)


def propose(p,trace,key,answer, passive=False):
    t0 = clock()
    body = draw(p,np.random.default_rng(key).random((4096,15)))
    ok = body[minimal(body)]
    _,idx = np.unique(ok.view('V11').ravel(),return_index=True)
    pool = ok[np.sort(idx)[:1024]]
    t1 = clock()
    if len(pool)<16:
        return body[:1],dict(fallback=True,selected=0,trace=[],valid=len(ok),unique=len(idx),ns=clock()-t0)
    errors = np.zeros(len(pool),int)
    ix = np.arange(len(pool))
    for q,y in trace:
        h = np.zeros(len(pool),np.uint8)
        for ch in m.WORDS[q]:
            h = pool[ix,2*h+(ch=='b')]
        errors += ((pool[:,10]>>h)&1)!=y
    order = errors.argsort(kind='stable')
    ranked = pool[order]
    t2 = clock()
    if passive:
        return ranked, dict(selected=0,valid=len(ok),unique=len(idx),proposal_ns=t1-t0,rank_ns=t2-t1)
    log = policy(np.column_stack((errors[order],ranked)).astype(int),'active',None,answer,16)
    log.update(valid=len(ok),unique=len(idx),proposal_ns=t1-t0,rank_ns=t2-t1)
    return ranked,log


def main(out):
    out.mkdir()
    rows = list(map(json.loads,open('results/r180/tasks.jsonl')))
    panel = json.load(open('results/r152/panels.json'))['panel']
    start = clock()
    x,y = training({tuple(r['gold'][0]) for r in rows},panel)
    meta = dict(data_ns=clock()-start,versions=[sys.version,np.__version__,m.sklearn.__version__],
                cpu=m.cpu_model_name(),fits={})
    np.savez_compressed(out/'train.npz',x=x,y=y)
    for block,seed in enumerate(range(18101,18104)):
        start = clock()
        model = MLPClassifier((128,),max_iter=20,random_state=seed,tol=0,n_iter_no_change=21).fit(x,y)
        meta['fits'][seed] = dict(ns=clock()-start,epochs=model.n_iter_,loss=list(map(float,model.loss_curve_)))
        np.savez(out/f'{seed}.npz',*model.coefs_,*model.intercepts_)
        with (out/f'{seed}.jsonl').open('x') as fh:
            for r in rows[block*128:block*128+128]:
                key = r['key']
                def answer(q,j):
                    return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][40+j]
                rec = dict(key=key)
                for arm in random.Random(key).sample('DGUP',4):
                    start = clock()
                    p = (np.full(55,.5) if arm=='U' else
                         model.predict_proba((np.zeros(511,np.float32) if arm=='P' else encode(r['trace']))[None])[0])
                    pred_ns = clock()-start
                    if arm=='D':
                        winner,log = draw(p,None)[0],{}
                    else:
                        pool,log = propose(p,r['trace'],key,answer)
                        winner = pool[log['selected']]
                        log['pool_size'] = len(pool)
                    log['model'] = winner.tolist()
                    log.update(total_ns=clock()-start,pred_ns=pred_ns)
                    rec[arm] = log
                print(json.dumps(rec),file=fh)
                assert time.process_time()<360
        print(seed,meta['fits'][seed]['ns'],time.process_time(),flush=True)
    meta['rss_KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (out/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
