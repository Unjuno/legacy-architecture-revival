"""Independent graph verifier and paired session summaries."""
from itertools import combinations
from r846 import tasks,Path,sys,json,grammar,bounded
import numpy as np


def answer(n,x,q):
    g = [set() for _ in range(n)]
    for (u,v),b in zip(combinations(range(n),2),x,strict=True):
        if b:
            g[u].add(v)
            g[v].add(u)
    return sum(1<<j for j,t in enumerate(q)
               if any((len(g[u])>=2 if u==v else v in g[u]) for u,v in combinations(t,2)))


def verify(row,n,x,h,q,rules):
    ref = answer(n,x,q)
    assert len(row['trials'])==3
    keys = {b+'_'+a for b in ('sql','dict') for a in ('gate','support','all','influence')
            if n==5 or a!='influence'}
    for trial in row['trials']:
        assert set(trial)==keys
        for key,(ns,out,trace) in trial.items():
            assert ns>0 and out==ref and len(set(trace))==len(trace) and set(trace)<=set(h)
            assert trace==row['trials'][0]['dict_'+key.split('_')[1]][2]
            if key.endswith('_all'):
                assert trace==h
    visible = [None if j in h else b for j,b in enumerate(x)]
    for w in range(256 if n==5 else 1):
        y = x.copy()
        if n==5:
            for j,pos in enumerate(h):
                y[pos] = (w>>j)&1
        trace = []
        def read(i):
            assert i in h and i not in trace
            trace.append(i)
            return y[i]
        assert bounded(visible,q,read,rules)==answer(n,y,q)
    return {key:[np.median([t[key][0] for t in row['trials']]),len(trial[key][2])] for key in keys}


def audit(root):
    data = {5:[],12:[]}
    rules = {n:grammar(n) for n in data}
    with (root/'runs.jsonl').open() as f:
        for row,(seed,i,n,(x,h,q)) in zip(map(json.loads,f),tasks(),strict=True):
            assert (row['seed'],row['i'],row['n'])==(seed,i,n)
            assert row['task']==[x,h,list(map(list,q))]
            data[n].append(verify(row,n,x,h,q,rules[n]))
    ids = np.random.default_rng(846).integers(16,size=(10000,16))
    out = {}
    for n,rows in data.items():
        result = {}
        for key in sorted(rows[0]):
            vals = np.array([r[key] for r in rows])
            tm = vals[:,0].reshape(16,32).mean(1)
            gate = np.array([r[key.split('_')[0]+'_gate'][0] for r in rows]).reshape(16,32).mean(1)
            lo,hi = np.percentile(1-gate[ids].mean(1)/tm[ids].mean(1),[2.5,97.5])
            result[key] = dict(mean=vals.mean(0).tolist(),ns=np.percentile(vals[:,0],[0,50,100]).tolist(),
                               saving=[1-gate.mean()/tm.mean(),lo,hi])
        out[n] = result
    controls = [out[5][key]['saving'] for key in ('sql_all','sql_support')]
    out['status'] = ('PASS' if min(c[1] for c in controls)>=.1 else
                     'FAIL' if min(c[2] for c in controls)<.1 else 'UNCERTAIN')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
