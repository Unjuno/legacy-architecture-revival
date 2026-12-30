"""Matched reuse across fresh graphs with stable support."""
from r893 import (Path,sys,json,random,clock,subprocess,np,sklearn,boolean,
                  compile_bank,evaluate,prior,panels,compile_panel,infer_panel,
                  train,reference,convert)
from r854 import task
from experiments.faustus_minimal.output_masks import EDGES

arms = ('direct','pad','first','clip','fit')
prefix = (1,4,16,64,128)


def inputs(seed):
    rng = random.Random(f'{seed}/graphs')
    for rate,i,q,jobs in panels(seed):
        graphs = [x for _,x in jobs]+[task(rng,12,48)[0] for _ in range(112)]
        yield rate,i,q,jobs[:1],graphs


def padded(x,rows,bank):
    cross,repeated = bank
    degree = [0]*12
    out = 0
    for bit,(u,v),mask in zip(x,EDGES,cross):
        if bit:
            degree[u] += 1
            degree[v] += 1
            out |= mask
    for d,row,mask in zip(degree,rows,repeated):
        if row[d]:
            out |= mask
    return out


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(894)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(894001,894013):
            p,cache,t = prior(seed)
            start = clock()
            compiled = compile_panel(cache,p)
            info = dict(seed=seed,p=p,prior=t+[clock()-start])
            model,info['hot1024'] = train(seed,'hot1024',cache)
            start = clock()
            bounds = tuple(np.array([v[0][i] for v in cache.values()]) for i in (0,-1))
            info['bounds_ns'] = clock()-start
            meta['training'].append(info)
            for rate,i,q,jobs,graphs in inputs(seed):
                row = dict(seed=seed,rate=rate,i=i,trials=[])
                for _ in range(5):
                    times,outputs = {},{}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        bank = compile_bank(q)
                        if a=='fit':
                            r = infer_panel(jobs,compiled)[0]
                        elif a=='pad':
                            r = [[0]+v+[1]*6 for v in convert(jobs,model[2],bounds,'direct')[0]]
                        else:
                            r = convert(jobs,model[2],bounds,a)[0]
                        out = []
                        stamps = [clock()-start]
                        for x in graphs:
                            if a=='direct':
                                mask = boolean(x,r,bank)
                            elif a=='pad':
                                mask = padded(x,r,bank)
                            else:
                                mask = evaluate(x,q,r,bank)
                            out.append(mask)
                            if len(out) in prefix:
                                stamps.append(clock()-start)
                        times[a] = stamps
                        outputs[a] = r,out
                    row['trials'].append(times)
                    assert outputs['pad'][1]==outputs['direct'][1]
                    assert outputs==row.setdefault('outputs',outputs)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
