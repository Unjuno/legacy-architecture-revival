"""Linear collision answer compilation."""
from r890 import (Path,sys,json,random,clock,subprocess,np,sklearn,
                  boolean,compile_bank,evaluate,prior,panels,
                  compile_panel,infer_panel)


from r892 import train,linear,reference
from experiments.faustus_minimal.partial_repair import compile_repair

heads = ('signed128','signed_fixed','hot1024','hot_fixed')
arms = ('hot128','signed1024',*heads)


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(897)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(897001,897013):
            p,cache,t = prior(seed)
            start = clock()
            compiled = compile_panel(cache,p)
            info = dict(seed=seed,p=p,prior=t+[clock()-start])
            models = {}
            tables = {}
            for a,b in [('signed128','signed_fixed'),('hot1024','hot_fixed')]:
                models[a],info[a] = train(seed,a,cache)
                tables[a] = models[a][2]
                start = clock()
                tables[b] = compile_repair(tables[a])
                info[b] = clock()-start
            for a in arms[:2]:
                models[a],info[a] = train(seed,a,cache)
                tables[a] = models[a][2]
            meta['training'].append(info)
            for rate,i,q,jobs in panels(seed):
                ref = {a:reference(jobs,*models[a]) for a in models}
                row = dict(seed=seed,rate=rate,i=i,trials=[])
                for _ in range(5):
                    times,outputs = {},{}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        bank = compile_bank(q)
                        rows = linear(jobs,tables[a])
                        out = []
                        for r,(_,x) in zip(rows,jobs,strict=True):
                            mask = boolean(x,r,bank)
                            out.append((r,mask))
                        times[a] = clock()-start
                        outputs[a] = out
                    row['trials'].append(times)
                    assert all([v for v,_ in outputs[a]]==ref[a] for a in models)
                    assert outputs==row.setdefault('outputs',outputs)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
