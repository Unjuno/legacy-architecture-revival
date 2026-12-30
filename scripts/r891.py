"""Width-only countertest for R890."""
from r890 import (Path,sys,json,random,clock,subprocess,np,sklearn,fit_answers,
                  boolean,compile_bank,evaluate,prior,panels,neural,project,
                  lookup,compile_panel,infer_panel)

widths = ('4','8','16')
arms = ('mid','fit',*widths)


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(891)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(891001,891013):
            p,cache,t = prior(seed)
            start = clock()
            compiled = compile_panel(cache,p)
            info = dict(seed=seed,p=p,prior=t+[clock()-start])
            models = {}
            for a in rng.sample(widths,len(widths)):
                m,c = fit_answers(seed,int(a))
                start = clock()
                table = project({v:i for i,v in enumerate(cache)},m)
                info[a] = c+[clock()-start,sum(v.nbytes for v in
                                               m.coefs_+m.intercepts_+list(table[1:]))]
                models[a] = m,table
            meta['training'].append(info)
            for rate,i,q,jobs in panels(seed):
                ref = {a:[neural('sklearn',z,m,None) for (_,z),_ in jobs]
                       for a,(m,_) in models.items()}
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
                            rows = lookup(jobs,*models[a])
                        out = []
                        for r,(_,x) in zip(rows,jobs,strict=True):
                            mask = boolean(x,r,bank) if a in widths else evaluate(x,q,r,bank)
                            out.append((r,mask))
                        times[a] = clock()-start
                        outputs[a] = out
                    row['trials'].append(times)
                    assert all([v for v,_ in outputs[a]]==ref[a] for a in widths)
                    assert outputs==row.setdefault('outputs',outputs)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
