"""Reconstruct calibration, training targets and decisions from raw evidence."""
from r877 import Path,sys,json,panel,stream,random,tail,arms,rates,dataset
from check_r876 import reconstruct,median,reference,np,gzip


def records(root,name):
    path = root/(name+'.jsonl')
    with (path.open() if path.exists() else gzip.open(str(path)+'.gz','rt')) as f:
        yield from map(json.loads,f)


def thresholds(data,p):
    z = data[0][0][1]
    opts = [[k for k in range(1,7) if all(not v or (d>=k)==(v==1)
             for d,v in enumerate(row,1))] for row in z]
    return median(opts,p)


def calibration(root):
    rows = records(root,'calibration')
    samples = [[] for _ in range(16)]
    for s in range(877901,877933):
        p,_,first,data = panel(s,17)
        ks = thresholds(data,p)
        seen = set()
        for _ in range(16):
            r = next(rows)
            n = r['n']
            assert r['seed']==s and 1<=n<=16 and n not in seen
            seen.add(n)
            q = stream(s,first,[4]*(n-1)+[64])
            expected = [reference(ks,x,t) for (_,x),t in zip(data,q)]
            assert len(r['trials'])==3
            for pair in r['trials']:
                assert all(ns>0 and masks==expected for ns,masks in pair.values())
            samples[n-1].append(np.median([t['0'][0]-t['1'][0] for t in r['trials']]))
    assert next(rows,None) is None
    return np.array(samples)


def key(flags):
    return sum(int(v)<<i for i,v in enumerate(flags[-8:][::-1]))


def rebuild(s,savings):
    rng = random.Random(str(s)+'train')
    groups = [[] for _ in range(256)]
    for _ in range(512):
        seq = [v==4 for v in tail(rng,rng.choice((.1,.5,.95)),64)]
        for i in range(59):
            if seq[i]:
                n = (seq[i:i+16]+[False]).index(False)
                groups[key(seq[:i+1])].append(n)
    return dict(count=reconstruct(s),
                proxy=bytes(int(bool(g) and 2*sum(n>5 for n in g)>=len(g)) for g in groups),
                cost=bytes(int(sum(savings[n-1] for n in g)>0) for g in groups))


def trace(a,jobs,tables):
    active = True
    result = 1
    flags = []
    for j,((_,old),(_,new)) in enumerate(zip(jobs,jobs[1:]),1):
        changes = {i for i,(x,y) in enumerate(zip(old,new)) if x!=y}
        low = (len(changes)<=16 if active else
               sum(i*175//16 in changes for i in range(16))<=2)
        flags.append(low)
        n = flags[:-1].count(True)
        t = sum(x and y for x,y in zip(flags,flags[1:]))
        choices = dict(retire=False,wait=j>=3 and all(flags[-3:]),
                       count=tables['count'][33*min(t,32)+min(n-t,32)],
                       proxy=tables['proxy'][key(flags)],cost=tables['cost'][key(flags)])
        active = low and (active or choices[a])
        result |= int(active)<<j
    return result


def audit(root):
    meta = json.loads((root/'meta.json').read_text())
    samples = calibration(root)
    savings = np.median(samples,axis=1)
    assert savings.tolist()==meta['savings']
    data = {p:[] for p in rates}
    rows = records(root,'runs')
    for s,info in zip(range(877001,877065),meta['training'],strict=True):
        tables = rebuild(s,savings)
        assert s==info[0] and {a:b.hex() for a,b in tables.items()}==info[3]
        p,_,first,jobs = panel(s,48)
        ks = thresholds(jobs,p)
        seen = set()
        for _ in rates:
            r = next(rows)
            assert r['seed']==s and r['p']==p
            rate = r['rate']
            seen.add(rate)
            seq = dataset(s,rate,first,jobs)
            expected = [reference(ks,x,q) for x,q in seq]
            traces = {a:trace(a,seq,tables) for a in arms}
            order = list(r['trials'][0])
            assert set(order)==set(arms) and len(r['trials'])==5
            for j,row in enumerate(r['trials']):
                assert list(row)==order[j:]+order[:j]
                for a,(ns,state,masks) in row.items():
                    assert ns>0 and state==traces[a] and masks==expected
            data[rate].append([np.median([t[a][0] for t in r['trials']]) for a in arms])
        assert seen==set(rates)
    assert next(rows,None) is None
    out = dict(calibration=np.percentile(samples,[0,50,100],axis=1).tolist())
    ids = np.random.default_rng(877).integers(64,size=(10000,64))
    data['mix'] = np.mean(list(data.values()),axis=0)
    for rate,x in data.items():
        avg = np.mean(x,axis=0)
        b = np.array(x)[ids].mean(1)
        rec = dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist())
        for i in (0,3):
            lo,hi = np.percentile(1-b[:,4]/b[:,i],[1.25,98.75])
            rec[arms[i]] = [1-avg[4]/avg[i],lo,hi,
                            'PASS' if lo>=.05 else 'FAIL' if hi<.05 else 'UNCERTAIN']
        out[rate] = rec
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
