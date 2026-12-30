"""Repeated triple banks with new evidence at every graph."""
from r884 import (Path,sys,json,random,clock,subprocess,grammar,task,np,sklearn,
                  sample,features,fit_answers,boolean,compile_bank,evaluate)
from r854 import combinations,sqrt
from experiments.faustus_minimal.probe_cache import compile_probes,infer

from r887 import prior,panels,neural

from r888 import batch
from experiments.faustus_minimal.panel_posterior import compile_panel,infer_panel

arms = ('mid','fit','scalar','lookup','vector')


def project(keys,m):
    x = np.array(list(keys),dtype=float)
    w = m.coefs_[0]
    return keys,x@w[:5],x@w[5:]


def lookup(jobs,m,table):
    keys,local,pool = table
    ids = np.array([[keys[tuple(row)] for row in z] for (_,z),_ in jobs])
    hidden = local[ids]+(pool[ids].mean(axis=1,keepdims=True)+m.intercepts_[0])
    logits = np.tanh(hidden)@m.coefs_[1]+m.intercepts_[1]
    return (logits>0).astype(int).tolist()


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(890)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(890001,890013):
            p,cache,t = prior(seed)
            m,c = fit_answers(seed)
            start = clock()
            compiled = compile_panel(cache,p)
            elapsed = clock()-start
            start = clock()
            table = project({v:i for i,v in enumerate(cache)},m)
            meta['training'].append([seed,p,t,c,elapsed,clock()-start])
            for rate,i,q,jobs in panels(seed):
                ref = [neural('sklearn',z,m,None) for (_,z),_ in jobs]
                row = dict(seed=seed,rate=rate,i=i,trials=[])
                for _ in range(5):
                    trial = {}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        bank = compile_bank(q)
                        out = []
                        rows = batch(a,jobs,m) if a=='vector' else None
                        if a=='lookup':
                            rows = lookup(jobs,m,table)
                        if a=='fit':
                            rows = infer_panel(jobs,compiled)
                        for (_,z),x in jobs:
                            if a in arms[:3]:
                                r = ([cache[tuple(v)][2] for v in z] if a=='mid'
                                     else rows[len(out)] if a=='fit' else infer(z,p,cache,False)[0])
                                mask = evaluate(x,q,r,bank)
                            else:
                                r = rows[len(out)]
                                mask = boolean(x,r,bank)
                            out.append((r,mask))
                        trial[a] = [clock()-start,out]
                    row['trials'].append({a:v[0] for a,v in trial.items()})
                    assert trial['fit'][1]==trial['scalar'][1]
                    assert [r for r,_ in trial['vector'][1]]==ref
                    assert trial['vector'][1]==trial['lookup'][1]
                    outputs = {a:trial[a][1] for a in ('mid','fit','vector')}
                    assert outputs==row.setdefault('outputs',outputs)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
