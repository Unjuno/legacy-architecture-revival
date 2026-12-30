"""Repeated triple banks with new evidence at every graph."""
from r884 import (Path,sys,json,random,clock,subprocess,grammar,task,np,sklearn,
                  sample,features,fit_answers,boolean,compile_bank,evaluate)
from r854 import combinations,sqrt
from experiments.faustus_minimal.probe_cache import compile_probes,infer

from r887 import prior,panels,neural

arms = ('mid','fit','dense','batch','vector')
rates = (0,.2,.4,.6,.8)


def batch(a,jobs,m):
    if a=='batch':
        X = np.asarray([v for (_,z),_ in jobs for v in features(z,z)])
    else:
        z = np.asarray([z for (_,z),_ in jobs],dtype=float)
        pooled = np.broadcast_to(z.mean(axis=1,keepdims=True),z.shape)
        X = np.concatenate((z,pooled),axis=2).reshape(-1,10)
    w,v = m.coefs_
    b,c = m.intercepts_
    return (np.tanh(X@w+b)@v+c>0).reshape(16,12,5).astype(int).tolist()


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(888)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(888001,888013):
            p,cache,t = prior(seed)
            m,c = fit_answers(seed)
            start = clock()
            local = {row:np.asarray(row)@m.coefs_[0][:5] for row in cache}
            meta['training'].append([seed,p,t,c,clock()-start])
            for rate,i,q,jobs in panels(seed):
                ref = [neural('sklearn',z,m,local) for (_,z),_ in jobs]
                row = dict(seed=seed,rate=rate,i=i,trials=[])
                for _ in range(5):
                    trial = {}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        bank = compile_bank(q)
                        out = []
                        rows = batch(a,jobs,m) if a in arms[3:] else None
                        for (_,z),x in jobs:
                            if a in ('mid','fit'):
                                r = ([cache[tuple(v)][2] for v in z] if a=='mid'
                                     else infer(z,p,cache,False)[0])
                                mask = evaluate(x,q,r,bank)
                            else:
                                r = rows[len(out)] if rows is not None else neural(a,z,m,local)
                                mask = boolean(x,r,bank)
                            out.append((r,mask))
                        trial[a] = [clock()-start,out]
                    row['trials'].append({a:v[0] for a,v in trial.items()})
                    assert [r for r,_ in trial['dense'][1]]==ref
                    assert all(trial[a][1]==trial['dense'][1] for a in arms[3:])
                    outputs = {a:trial[a][1] for a in arms[:3]}
                    assert outputs==row.setdefault('outputs',outputs)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
