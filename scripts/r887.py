"""Repeated triple banks with new evidence at every graph."""
from r884 import (Path,sys,json,random,clock,subprocess,grammar,task,np,sklearn,
                  sample,features,fit_answers,boolean,compile_bank,evaluate)
from r854 import combinations,sqrt
from experiments.faustus_minimal.probe_cache import compile_probes,infer

arms = ('mid','fit','sklearn','dense','split')
rates = (0,.2,.4,.6,.8)


def prior(seed,count=1024):
    rng = random.Random(str(seed)+'train')
    start = clock()
    data = [sample(rng,7,.8)[0] for _ in range(count)]
    ready = clock()
    same = sum(a==b for row in data for a,b in combinations(row,2))
    p = sqrt((6*same/(21*len(data))-1)/5)
    fitted = clock()
    cache = compile_probes(p)
    return p,cache,[ready-start,fitted-ready,clock()-fitted]


def panels(seed):
    rng = random.Random(seed)
    universe = sorted(grammar(12))
    for rate in rates:
        for i in range(8):
            q = rng.sample(universe,175)
            yield rate,i,q,[(sample(rng,12,rate),task(rng,12,48)[0]) for _ in range(16)]


def neural(a,z,m,local):
    if a=='sklearn':
        return m.predict(features(z,z)).tolist()
    w,v = m.coefs_
    b,c = m.intercepts_
    if a=='dense':
        hidden = np.asarray(features(z,z))@w+b
    else:
        context = np.array([sum(col) for col in zip(*z)])/len(z)
        hidden = np.stack([local[tuple(row)] for row in z])+(context@w[5:]+b)
    return (np.tanh(hidden)@v+c>0).astype(int).tolist()


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(887)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(887001,887013):
            p,cache,t = prior(seed)
            m,c = fit_answers(seed)
            start = clock()
            local = {row:np.asarray(row)@m.coefs_[0][:5] for row in cache}
            meta['training'].append([seed,p,t,c,clock()-start])
            for rate,i,q,jobs in panels(seed):
                row = dict(seed=seed,rate=rate,i=i,trials=[])
                for _ in range(5):
                    trial = {}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        bank = compile_bank(q)
                        out = []
                        times = []
                        for (_,z),x in jobs:
                            if a in ('mid','fit'):
                                r = ([cache[tuple(v)][2] for v in z] if a=='mid'
                                     else infer(z,p,cache,False)[0])
                                mask = evaluate(x,q,r,bank)
                            else:
                                r = neural(a,z,m,local)
                                mask = boolean(x,r,bank)
                            out.append((r,mask))
                            if len(out) in (1,16):
                                times.append(clock()-start)
                        trial[a] = [times,out]
                    row['trials'].append({a:v[0] for a,v in trial.items()})
                    for a in arms:
                        assert trial[a][1]==trial['sklearn' if a in ('dense','split') else a][1]
                    outputs = {a:trial[a][1] for a in arms[:3]}
                    assert outputs==row.setdefault('outputs',outputs)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
