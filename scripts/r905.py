"""Low-copy follow-up with midpoint comparator."""
from r904 import (Path,sys,json,random,clock,subprocess,np,base,compile_probes,
                  compile_bank,evaluate,dictionary,infer,sample,emission,estimate,prepare)
from r902 import grammar,task
rates = (0.,.03,.07,.10)
arms = ('half','fit','mid','oracle')

def panels(seed,p):
    rng = random.Random(f'test/{seed}/{p}')
    universe = sorted(grammar(12))
    for i in range(8):
        q = rng.sample(universe,175)
        yield i,q,[(sample(rng,p,12),task(rng,12,48)[0]) for _ in range(16)]


def run(root):
    start = clock()
    cache = compile_probes(0.)
    grammar_ns = clock()-start
    tables,setup = {},{}
    for a,fn in [('half',lambda:(dictionary(cache,emission(.5)),base)),
                 ('grid',lambda:prepare(cache))]:
        start = clock()
        tables[a] = fn()
        setup[a] = clock()-start
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),grammar_ns=grammar_ns,
                setup_ns=setup,versions=[sys.version,np.__version__],training=[])
    rng = random.Random(905)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(905001,905025):
            for p in rng.sample(rates,4):
                source = random.Random(f'train/{seed}/{p}')
                start = clock()
                z = [sample(source,p,7)[1] for _ in range(128)]
                ready = clock()
                fitted,scores = estimate(z,*tables['grid'])
                done = clock()
                tables['fit'] = dictionary(cache,emission(fitted)),base
                meta['training'].append([seed,p,fitted,scores,[ready-start,done-ready,clock()-done]])
                tables['oracle'] = dictionary(cache,emission(p)),base
                for i,q,jobs in panels(seed,p):
                    row = dict(seed=seed,p=p,i=i,trials=[])
                    for _ in range(5):
                        times,out = {},{}
                        for a in rng.sample(arms,4):
                            start = clock()
                            bank = compile_bank(q)
                            if a=='mid':
                                rules = [[cache[tuple(v)][2] for v in z] for (_,z),_ in jobs]
                            else:
                                rules = infer(jobs,*tables[a])
                            out[a] = [(r,evaluate(x,q,r,bank)) for r,(_,x) in zip(rules,jobs,strict=True)]
                            times[a] = clock()-start
                        assert row.setdefault('outputs',out)==out
                        row['trials'].append(times)
                    print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
