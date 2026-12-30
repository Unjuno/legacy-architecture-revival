"""Compile measured continuation values into an eight-bit history lookup."""
from statistics import median
from r876 import (Path,sys,json,clock,random,panel,stream,posterior,compile_bank,
                  evaluate,adjacency,toggle,schedule,tail,rates,train,subprocess)

arms = ('retire','wait','count','proxy','cost')


def patch(bank,old,new):
    count = 0
    for j,(a,b) in enumerate(zip(old,new)):
        if a!=b:
            count += 1
            if count>16:
                return None
            toggle(bank,j,a,b)
    return bank


def execute(a,ks,jobs,tables,initial):
    bank = compile_bank(jobs[0][1]) if initial else None
    result = []
    trace = streak = ll = lh = history = 0
    for j,(x,q) in enumerate(jobs):
        if j:
            if bank is not None:
                bank = patch(bank,old,q)
                low = bank is not None
            elif a in ('given','given_wait'):
                low = tables['flags'][j]
            elif a=='bounded':
                hits = 0
                for i in schedule['spaced'][0]:
                    if old[i]!=q[i]:
                        hits += 1
                        if hits==3:
                            break
                low = hits<3
            else:
                low = a!='retire' and sum(old[i]!=q[i] for i in schedule['spaced'][0])<=2
            if a=='count' and j>1 and prev:
                ll = min(32,ll+low)
                lh = min(32,lh+int(not low))
            prev = low
            history = ((history<<1)|low)&255
            streak = streak+1 if low else 0
            if bank is None and low and (
                (a in ('wait','given_wait') and streak>=3) or
                (a=='count' and tables[a][33*ll+lh]) or
                (a in ('proxy','cost') and tables[a][history]) or
                (a=='five' and streak>=5) or
                (a=='guard' and streak>=5 and len(jobs)-j>=4) or
                (a in ('frozen','bounded','given') and tables[a][history] and len(jobs)-j>=4)):
                bank = compile_bank(q)
        old = q
        if bank is None:
            result.append(adjacency(x,q,ks,None))
        else:
            trace |= 1<<j
            result.append(evaluate(x,q,ks,bank))
    return trace,result


def calibrate(root):
    savings = [[] for _ in range(16)]
    rng = random.Random(877)
    with (root/'calibration.jsonl').open('x') as f:
        for s in range(877901,877933):
            p,_,first,data = panel(s,17)
            ks = posterior(data[0][0][1],p)
            for n in rng.sample(range(1,17),16):
                q = stream(s,first,[4]*(n-1)+[64])
                jobs = [(x,t) for (_,x),t in zip(data,q)]
                trials = []
                for j in range(3):
                    pair = {}
                    for active in ((0,1) if (s+j)%2 else (1,0)):
                        start = clock()
                        trace,out = execute('cal',ks,jobs,None,active)
                        elapsed = clock()-start
                        assert trace==active*((1<<n)-1)
                        pair[active] = [elapsed,out]
                    assert pair[0][1]==pair[1][1]
                    trials.append(pair)
                savings[n-1].append(median(t[0][0]-t[1][0] for t in trials))
                print(json.dumps(dict(seed=s,n=n,trials=trials)),file=f)
    return list(map(median,savings))


def learn(s,savings):
    start = clock()
    rng = random.Random(str(s)+'train')
    proxy,cost,seen = [0]*256,[0]*256,[0]*256
    for _ in range(512):
        seq = tail(rng,rng.choice((.1,.5,.95)),64)
        history = 0
        for j,v in enumerate(seq[:-5]):
            history = ((history<<1)|(v==4))&255
            if v==4:
                n = 1
                while n<16 and j+n<len(seq) and seq[j+n]==4:
                    n += 1
                proxy[history] += 1 if n>=6 else -1
                cost[history] += savings[n-1]
                seen[history] += 1
    tables = dict(proxy=bytes(int(n>0 and v>=0) for n,v in zip(seen,proxy)),
                  cost=bytes(int(v>0) for v in cost))
    spent = clock()-start
    tables['count'],count_ns = train(s)
    return tables,[spent,*count_ns]


def dataset(s,rate,first,data):
    high = random.Random(str(s)+'boundary').randint(4,12)
    edits = [4]*7+[64]*high+tail(random.Random(f'{s}/{rate}'),rate,40-high)
    return [(x,q) for (_,x),q in zip(data,stream(s,first,edits),strict=True)]


def run(root):
    start = clock()
    savings = calibrate(root)
    meta = dict(calibration_ns=clock()-start,savings=savings,python=sys.version,
                revision=subprocess.getoutput('git rev-parse HEAD'),training=[])
    rng = random.Random(877)
    with (root/'runs.jsonl').open('x') as f:
        for s in range(877001,877065):
            p,offline,first,data = panel(s,48)
            tables,training = learn(s,savings)
            meta['training'].append([s,offline,training,{a:v.hex() for a,v in tables.items()}])
            for rate in rng.sample(rates,3):
                jobs = dataset(s,rate,first,data)
                order = rng.sample(arms,5)
                row = dict(seed=s,rate=rate,p=p,trials=[])
                for j in range(5):
                    trial = {}
                    for a in order[j:]+order[:j]:
                        start = clock()
                        ks = posterior(data[0][0][1],p)
                        trace,out = execute(a,ks,jobs,tables,True)
                        trial[a] = [clock()-start,trace,out]
                    row['trials'].append(trial)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
