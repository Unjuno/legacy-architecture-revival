"""Recompute policy slots via prefix counts, then replay all decisions."""
from collections import Counter
from r876 import Path,sys,json,random,arms,rates,tail,panel,stream
from check_r869 import np,gzip,reference,median


def reconstruct(s):
    rng = random.Random(str(s)+'train')
    votes = Counter()
    for _ in range(512):
        q = tail(rng,rng.choice((.1,.5,.95)),64)
        for j in range(59):
            if q[j]!=4:
                continue
            n = q[:j].count(4)
            success = sum(a==b==4 for a,b in zip(q[:j],q[1:j+1]))
            votes[success,n-success] += 1 if q[j+1:j+6]==[4]*5 else -1
    return bytes(int((a,b) in votes and votes[a,b]>=0) for a in range(33) for b in range(33))


def verify(row,first,data,table,ks):
    s,p = row['seed'],row['rate']
    changes = [4]*7+[64]*8+tail(random.Random(f'{s}/{p}'),p,32)
    banks = stream(s,first,changes)
    truth = [reference(ks,x,q) for (_,x),q in zip(data,banks,strict=True)]
    assert bytes.fromhex(row['table'])==table
    order = list(row['trials'][0])
    assert len(row['trials'])==4 and set(order)==set(arms)
    for j,t in enumerate(row['trials']):
        assert list(t)==order[j:]+order[:j]
    result = []
    for a in arms:
        active = True
        state = 1
        history = []
        for j,(u,v) in enumerate(zip(banks,banks[1:]),1):
            diff = {i for i,(x,y) in enumerate(zip(u,v)) if x!=y}
            assert len(diff)==changes[j-1]
            low = (len(diff)<=16 if active else
                   sum(i*175//16 in diff for i in range(16))<=2)
            history.append(low)
            h = history[15:]
            n = h[:-1].count(True)
            t = sum(x and y for x,y in zip(h,h[1:]))
            eligible = {'wait':all(history[-3:]) and len(history)>=3,
                        'empirical':2*(t+1)**5>=(n+2)**5,'retire':False,
                        'learned':bool(table[33*t+n-t])}
            active = low and (active or eligible[a])
            state |= int(active)<<j
        for trial in row['trials']:
            ns,trace,answers = trial[a]
            assert ns>0 and trace==state and answers==truth
        result.append(np.median([t[a][0] for t in row['trials']]))
    return result


def audit(root):
    samples = {p:[] for p in rates}
    costs = []
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for s in range(876001,876065):
            p,_,first,data = panel(s,48)
            table = reconstruct(s)
            z = data[0][0][1]
            opts = [[k for k in range(1,7) if all(not v or (d>=k)==(v==1)
                      for d,v in enumerate(row,1))] for row in z]
            ks = median(opts,p)
            seen = set()
            for _ in rates:
                r = json.loads(next(file))
                assert r['seed']==s and r['p']==p
                seen.add(r['rate'])
                samples[r['rate']].append(verify(r,first,data,table,ks))
            assert seen==set(rates)
            costs.append(r['training'])
        assert not file.read()
    samples['mix'] = np.mean(list(samples.values()),axis=0)
    ids = np.random.default_rng(876).integers(64,size=(10000,64))
    out = dict(training_ns=np.percentile(costs,[0,50,100],axis=0).tolist())
    for key,x in samples.items():
        avg = np.mean(x,axis=0)
        b = np.array(x)[ids].mean(1)
        rec = dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist())
        for i in (1,2):
            lo,hi = np.percentile(1-b[:,3]/b[:,i],[1.25,98.75])
            rec[arms[i]] = [1-avg[3]/avg[i],lo,hi,
                            'PASS' if lo>=.05 else 'FAIL' if hi<.05 else 'UNCERTAIN']
        out[key] = rec
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
