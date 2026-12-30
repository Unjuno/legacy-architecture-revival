"""Linear collision answer compilation."""
from r890 import (Path,sys,json,random,clock,subprocess,np,sklearn,
                  boolean,compile_bank,evaluate,prior,panels,
                  compile_panel,infer_panel)

from r854 import sample
from sklearn.linear_model import Ridge

heads = ('signed128','signed1024','hot128','hot1024')
arms = ('mid','fit',*heads)


def design(z,keys,basis):
    local = basis[[[keys[tuple(v)] for v in rows] for rows in z]]
    context = np.broadcast_to(local.mean(axis=1,keepdims=True),local.shape)
    return np.concatenate((local,context),axis=2).reshape(-1,2*basis.shape[1])


def train(seed,a,cache):
    rng = random.Random(str(seed)+'train')
    start = clock()
    tasks = [sample(rng,7,.8) for _ in range(128 if a.endswith('128') else 1024)]
    ready = clock()
    keys = {v:i for i,v in enumerate(cache)}
    basis = np.eye(len(keys)) if a.startswith('hot') else np.array(list(keys),float)
    X = design([z for _,z in tasks],keys,basis)
    Y = np.array([[d>=k for d in range(1,6)] for ks,_ in tasks for k in ks],float)
    model = Ridge(alpha=1.,solver='cholesky').fit(X,Y)
    fitted = clock()
    left,right = np.split(model.coef_.T,2)
    table = keys,basis@left+model.intercept_,basis@right
    return (model,basis,table),[ready-start,fitted-ready,clock()-fitted]


def linear(jobs,table):
    keys,local,context = table
    ids = np.array([[keys[tuple(v)] for v in z] for (_,z),_ in jobs])
    scores = local[ids]+context[ids].mean(axis=1,keepdims=True)
    return (scores>.5).astype(int).tolist()


def reference(jobs,model,basis,table):
    X = design([z for (_,z),_ in jobs],table[0],basis)
    return (model.predict(X)>.5).reshape(16,12,5).astype(int).tolist()


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(892)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(892001,892013):
            p,cache,t = prior(seed)
            start = clock()
            compiled = compile_panel(cache,p)
            info = dict(seed=seed,p=p,prior=t+[clock()-start])
            models = {}
            for a in rng.sample(heads,len(heads)):
                models[a],info[a] = train(seed,a,cache)
            meta['training'].append(info)
            for rate,i,q,jobs in panels(seed):
                ref = {a:reference(jobs,*models[a]) for a in heads}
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
                            rows = linear(jobs,models[a][2])
                        out = []
                        for r,(_,x) in zip(rows,jobs,strict=True):
                            mask = boolean(x,r,bank) if a in heads else evaluate(x,q,r,bank)
                            out.append((r,mask))
                        times[a] = clock()-start
                        outputs[a] = out
                    row['trials'].append(times)
                    assert all([v for v,_ in outputs[a]]==ref[a] for a in heads)
                    assert outputs==row.setdefault('outputs',outputs)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
