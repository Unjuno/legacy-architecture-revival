"""Check packed lookups and compare paired layouts."""
from check_r846 import tasks,Path,sys,json,np,answer


def audit(root):
    data = {5:[],12:[]}
    with (root/'runs.jsonl').open() as f:
        for row,(s,i,n,(x,h,q)) in zip(map(json.loads,f),tasks(84701),strict=True):
            assert (row['seed'],row['i'],row['n'])==(s,i,n)
            assert row['task']==[x,h,list(map(list,q))]
            trials = row['trials']
            assert len(trials)==3
            ref = answer(n,x,q)
            for t in trials:
                assert set(t)=={'all','range','gate','scalar'}
                assert t['all'][2]==h and sorted(t['range'][2])==sorted(h)
                assert t['scalar'][2]==t['gate'][2]==trials[0]['gate'][2]
                for ns,out,trace in t.values():
                    assert ns>0 and out==ref and len(trace)==len(set(trace)) and set(trace)<=set(h)
            data[n].append({a:[np.median([t[a][0] for t in trials]),len(v[2]),
                               len(v[2]) if a=='scalar' else int(bool(v[2]))]
                            for a,v in trials[0].items()})
    ids = np.random.default_rng(847).integers(16,size=(10000,16))
    out = {}
    for n,rows in data.items():
        out[n] = {}
        gate = np.array([r['gate'][0] for r in rows]).reshape(16,32).mean(1)
        for key in sorted(rows[0]):
            v = np.array([r[key] for r in rows])
            tm = v[:,0].reshape(16,32).mean(1)
            lo,hi = np.percentile(1-gate[ids].mean(1)/tm[ids].mean(1),[2.5,97.5])
            out[n][key] = dict(mean=v.mean(0).tolist(),ns=np.percentile(v[:,0],[0,50,100]).tolist(),
                               saving=[1-gate.mean()/tm.mean(),lo,hi])
    _,lo,hi = out[5]['all']['saving']
    out['status'] = 'PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN'
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
