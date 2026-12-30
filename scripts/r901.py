"""Matched prior fits and repaired linear controls."""
from r898 import Path,sys,json,random,clock,subprocess,np,sklearn,compile_bank,panels,compile_probes
from r887 import prior,evaluate
from experiments.faustus_minimal.panel_posterior import compile_panel,infer_panel

arms = ('mid','fit128','fit1024','half','privileged')


def prepare(seed,rng):
    start = clock()
    grammar = compile_probes(0.)
    info = dict(seed=seed,grammar_ns=clock()-start)
    tables = {}
    for a in rng.sample(arms[1:],4):
        if a.startswith('fit'):
            p,cache,t = prior(seed,int(a[3:]))
            start = clock()
            tables[a] = compile_panel(cache,p)
            info[a] = [*t,clock()-start,p]
        else:
            p = .5 if a=='half' else .8
            start = clock()
            tables[a] = compile_panel(compile_probes(p),p)
            info[a] = [clock()-start,p]
    return grammar,tables,info


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(901)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(901001,901025):
            grammar,tables,info = prepare(seed,rng)
            meta['training'].append(info)
            for rate,i,q,jobs in panels(seed):
                row = dict(seed=seed,rate=rate,i=i,trials=[])
                for _ in range(5):
                    times,outputs = {},{}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        bank = compile_bank(q)
                        if a=='mid':
                            rows = [[grammar[tuple(v)][2] for v in z] for (_,z),_ in jobs]
                        else:
                            rows = infer_panel(jobs,tables[a])
                        out = []
                        for r,(_,x) in zip(rows,jobs,strict=True):
                            mask = evaluate(x,q,r,bank)
                            out.append((r,mask))
                        times[a] = clock()-start
                        outputs[a] = out
                    row['trials'].append(times)
                    assert outputs==row.setdefault('outputs',outputs)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
