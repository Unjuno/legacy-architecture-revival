"""Matched compiled probe paths."""
from r886 import (Path,sys,json,random,clock,subprocess,np,sklearn,
                  posterior,acquire,combinations,compile_bank,evaluate,
                  inputs,fit,rates,route)
from experiments.faustus_minimal.probe_cache import compile_probes,infer

arms = ('mid','fit','likelihood','original','known','gold')


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(886)
    with (root/'runs.jsonl').open('x') as f:
        for s in range(886001,886033):
            info = fit(s)
            start = clock()
            cache = compile_probes(info[1])
            meta['training'].append(info+[clock()-start,len(cache)])
            for rate,i,ks,z,x,q in inputs(s):
                row = dict(seed=s,rate=rate,i=i,trials=[])
                for _ in range(3):
                    t = {}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        use = None
                        if a in ('likelihood','fit'):
                            rules,use = infer(z,info[1],cache,a=='likelihood')
                        elif a=='original':
                            rules,use = route('likelihood',z,info[1])
                        elif a=='gold':
                            rules = ks
                        elif a=='mid':
                            rules = acquire('mid',z,None)
                        else:
                            rules = posterior(z,info[1] if a=='fit' else rate)
                        ready = clock()
                        mask = evaluate(x,q,rules,compile_bank(q))
                        t[a] = [ready-start,clock()-start,rules,mask,use]
                    row['trials'].append(t)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
