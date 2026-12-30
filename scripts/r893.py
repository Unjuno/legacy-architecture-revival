"""Convert score tables to feasible cutoffs at acquisition."""
from r892 import (Path,sys,json,random,clock,subprocess,np,sklearn,boolean,
                  compile_bank,evaluate,prior,panels,compile_panel,infer_panel,
                  train,reference)

arms = ('mid','fit','direct','first','clip','nearest')


def convert(jobs,table,bounds,a):
    keys,local,context = table
    ids = np.array([[keys[tuple(v)] for v in z] for (_,z),_ in jobs])
    scores = local[ids]+context[ids].mean(axis=1,keepdims=True)
    if a=='direct':
        return (scores>.5).astype(int).tolist()
    if a=='nearest':
        # Moving cutoff one step replaces a 1 by 0, adding 2*score-1.
        losses = np.pad((2*scores-1).cumsum(axis=2),((0,0),(0,0),(1,0)))
        ks = np.arange(1,7)
        lo,hi = bounds
        losses[(ks<lo[ids,None])|(ks>hi[ids,None])] = np.inf
        return (1+losses.argmin(axis=2)).tolist()
    hits = scores>.5
    first = np.where(hits.any(axis=2),1+hits.argmax(axis=2),6)
    if a=='clip':
        lo,hi = bounds
        first = np.clip(first,lo[ids],hi[ids])
    return first.tolist()


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(893)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(893001,893013):
            p,cache,t = prior(seed)
            start = clock()
            compiled = compile_panel(cache,p)
            info = dict(seed=seed,p=p,prior=t+[clock()-start])
            model,info['hot1024'] = train(seed,'hot1024',cache)
            start = clock()
            bounds = tuple(np.array([v[0][i] for v in cache.values()]) for i in (0,-1))
            info['bounds_ns'] = clock()-start
            meta['training'].append(info)
            for rate,i,q,jobs in panels(seed):
                ref = reference(jobs,*model)
                row = dict(seed=seed,rate=rate,i=i,trials=[])
                for _ in range(5):
                    times,outputs = {},{}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        bank = compile_bank(q)
                        if a=='fit':
                            rows = infer_panel(jobs,compiled)
                        elif a=='mid':
                            rows = [[cache[tuple(v)][2] for v in z] for (_,z),_ in jobs]
                        else:
                            rows = convert(jobs,model[2],bounds,a)
                        out = []
                        for r,(_,x) in zip(rows,jobs,strict=True):
                            mask = boolean(x,r,bank) if a=="direct" else evaluate(x,q,r,bank)
                            out.append((r,mask))
                        times[a] = clock()-start
                        outputs[a] = out
                    row['trials'].append(times)
                    assert [v for v,_ in outputs['direct']]==ref
                    assert outputs==row.setdefault('outputs',outputs)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
