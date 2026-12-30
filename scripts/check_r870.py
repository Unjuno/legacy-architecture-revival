"""Verify routing against regenerated lists, graph semantics and baseline costs."""
from r870 import permutations,Path,sys,json,arms,patterns,panel,stream
from check_r869 import np,gzip,median,reference


def replay(root,first_seed,arms,monitor=False):
    samples = {m:[] for m in patterns}
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for s in range(first_seed,first_seed+64):
            p,_,first,data = panel(s)
            z = data[0][0][1]
            opts = [[k for k in range(1,7) if all(not v or (d>=k)==(v==1)
                      for d,v in enumerate(row,1))] for row in z]
            ks = median(opts,p)
            seen = set()
            for _ in patterns:
                r = json.loads(next(file))
                assert r['seed']==s and r['p']==p
                m = r['mode']
                seen.add(m)
                banks = stream(s,first,patterns[m])
                assert [sum(u!=v for u,v in zip(a,b)) for a,b in zip(banks,banks[1:])]==patterns[m]
                use = sum(u!=v for u,v in zip(first[:16],banks[1][:16]))<=2
                stop = next((j for j in range(1,16) if sum(u!=v for u,v in
                             zip(banks[j-1][:16],banks[j][:16]))>2),16)
                expected = [reference(ks,x,q) for (_,x),q in zip(data,banks,strict=True)]
                assert sorted(map(tuple,r['trials']))==sorted(permutations(arms))
                for t in r['trials']:
                    for a,(ns,c,y) in t.items():
                        assert ns>0 and y==expected
                        if monitor:
                            assert c==dict(adj=0,route=16*use,monitor=stop if use else 0)[a]
                        else:
                            assert c==(('patch' if use else 'adj') if a=='route' else a)
                times = [np.median([t[a][0] for t in r['trials']]) for a in arms]
                samples[m].append(times+([stop if use else 0] if monitor else [min(times[:2]),int(use)]))
            assert seen==set(patterns)
        assert not file.read()
    samples['mix'] = (np.array(samples['low'])+samples['high'])/2
    return samples


def audit(root):
    samples = replay(root,870001,arms)
    ids = np.random.default_rng(870).integers(64,size=(10000,64))
    out = {}
    for m,v in samples.items():
        x = np.array(v)
        avg = x.mean(0)
        boot = x[ids].mean(1)
        rec = dict(mean_ns=avg[:4].tolist(),patch_rate=avg[4],
                   ns=np.percentile(x[:,:3],[0,50,100],axis=0).tolist())
        for j in range(2):
            rec[arms[j]] = [1-avg[2]/avg[j],*np.percentile(1-boot[:,2]/boot[:,j],[1.25,98.75])]
        out[m] = rec
    tests = [out['mix'][a] for a in arms[:2]]
    out['status'] = ('PASS' if min(t[1] for t in tests)>=.1 else
                     'FAIL' if min(t[2] for t in tests)<.1 else 'UNCERTAIN')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
