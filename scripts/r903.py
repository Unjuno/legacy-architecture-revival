"""R902 control at common emission probability."""
from r902 import (Path,sys,json,random,clock,subprocess,np,compile_probes,
                  compile_panel,dictionary,families,fit,base,weights,panels,
                  compile_bank,infer_panel,infer,evaluate)

arms = ('mid','half','equal','learned','single_only')


def run(root):
    start = clock()
    cache = compile_probes(.5)
    simple = compile_panel(cache,.5)
    ready = clock()
    compiled = dictionary(cache)
    meta = dict(setup_ns=[ready-start,clock()-ready],versions=[sys.version,np.__version__],
                revision=subprocess.getoutput('git rev-parse HEAD'),training=[])
    rng = random.Random(903)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(903001,903025):
            for family in rng.sample(families,4):
                w,t = fit(seed,family)
                meta['training'].append([seed,family,t,w.tolist()])
                priors = dict(equal=base,learned=w,single_only=weights('single'))
                for i,q,jobs in panels(seed,family):
                    row = dict(seed=seed,family=family,i=i,trials=[])
                    for _ in range(5):
                        times,out = {},{}
                        for a in rng.sample(arms,5):
                            start = clock()
                            bank = compile_bank(q)
                            if a=='mid':
                                rules = [[cache[tuple(v)][2] for v in z] for (_,z),_ in jobs]
                            elif a=='half':
                                rules = infer_panel(jobs,simple)
                            else:
                                rules = infer(jobs,compiled,priors[a])
                            out[a] = [(r,evaluate(x,q,r,bank)) for r,(_,x) in zip(rules,jobs,strict=True)]
                            times[a] = clock()-start
                        assert row.setdefault('outputs',out)==out
                        row['trials'].append(times)
                    print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
