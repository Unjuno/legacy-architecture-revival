"""Exact spatial census plus independent routing and graph replay."""
from r872 import Path,sys,json,arms,cases,panel,build,schedule
from check_r869 import np,gzip,median,reference


def stop(a,edits):
    if a in ('adj','patch'):
        return 0 if a=='adj' else 16
    for j,changed in enumerate(edits):
        if a=='spaced':
            sample = {int(i*175/16) for i in range(16)}
        else:
            start = j*16 if a=='rotate' else 0
            sample = {(start+i)%175 for i in range(16)}
        assert sample==set(schedule[a][j]) and len(sample)==16
        if len(sample & changed)>2:
            return j+1 if j else 0
    return 16


def census():
    out = {}
    for a in schedule:
        rec = {}
        for n in (4,64):
            changes = [{(start+i)%175 for i in range(n)} for start in range(175)]
            stops = [stop(a,[c]*15) for c in changes]
            rec[n] = dict(first_errors=sum((j==0)!=(n==64) for j in stops),
                          bank_uses=np.bincount(stops,minlength=17).tolist())
        blind = sorted(set(range(175))-set(schedule[a][0]))[:64]
        assert stop(a,[set(blind)]*15)!=0
        rec['missed_first']=blind
        out[a]=rec
    return out


def replay(root,first_seed=872001,arms=arms,cases=cases,build=build,stop=stop):
    samples = {c:[] for c in cases}
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for s in range(first_seed,first_seed+64):
            p,_,first,data = panel(s)
            z = data[0][0][1]
            opts = [[k for k in range(1,7) if all(not v or (d>=k)==(v==1)
                     for d,v in enumerate(row,1))] for row in z]
            ks = median(opts,p)
            seen = set()
            for _ in cases:
                r = json.loads(next(file))
                assert r['seed']==s and r['p']==p
                case = r['case']
                seen.add(case)
                banks = build(s,first,case)
                changes = [{i for i,(a,b) in enumerate(zip(old,new)) if a!=b}
                           for old,new in zip(banks,banks[1:])]
                n = 64 if case.endswith('64') else 4
                assert all(len(c)==n for c in changes)
                if case.startswith('cluster'):
                    assert all(c==changes[0] for c in changes)
                    assert sum((i-1)%175 not in changes[0] for i in changes[0])==1
                expected = [reference(ks,x,q) for (_,x),q in zip(data,banks,strict=True)]
                order = list(r['trials'][0])
                assert set(order)==set(arms) and len(r['trials'])==len(arms)
                stops = {a:stop(a,changes) for a in arms}
                for j,t in enumerate(r['trials']):
                    assert list(t)==order[j:]+order[:j]
                    for a,(ns,k,y) in t.items():
                        assert ns>0 and k==stops[a] and y==expected
                samples[case].append([np.median([t[a][0] for t in r['trials']]) for a in arms])
            assert seen==set(cases)
        assert not file.read()
    return samples


def audit(root):
    samples = replay(root)
    out = dict(census=census())
    ids = np.random.default_rng(872).integers(64,size=(10000,64))
    samples['mix'] = (np.array(samples['cluster4'])+samples['cluster64'])/2
    for c,x in samples.items():
        avg = np.mean(x,axis=0)
        boot = np.array(x)[ids].mean(1)
        lo,hi = np.percentile(1-boot[:,3]/boot[:,2],[2.5,97.5])
        out[c] = dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist(),
                      saving=[1-avg[3]/avg[2],lo,hi])
    _,lo,hi = out['mix']['saving']
    out['speed'] = 'PASS' if lo>=.15 else 'FAIL' if hi<.15 else 'UNCERTAIN'
    out['routing'] = 'PASS' if all(out['census']['spaced'][n]['first_errors']==0 for n in (4,64)) else 'FAIL'
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
