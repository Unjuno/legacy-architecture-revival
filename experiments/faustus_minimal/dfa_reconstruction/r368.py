"""R368: adaptive MLP queries with exact on-demand construction."""
from types import SimpleNamespace
from r362 import (Answer, RATES, calibrate, clock, ct, excluded, five_targets,
                  gzip, json, m, np, os, Path, random, setup, sys, time, trial)


import subprocess
from r339 import encode,forward,panel,other,words


def acquire(key,gold,mode,net,factors):
    tick = clock()
    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    for q in qs:
        order.remove(q)
    if mode=='H':
        order.sort(key=lambda q:len(m.WORDS[q]))
    rng = random.Random(key)
    trace = []
    for j in range(48):
        if j<36:
            q = qs[j]
        elif mode in 'PH':
            q = order.pop(0)
        else:
            if j==36 or mode=='N':
                prob = forward(encode(trace),net).astype(float)
                scores = prob*(1-prob)*factors
            q = order.pop(int(np.argmax(scores[order])))
        x = m.WORDS[q]
        trace.append([q,m.accepts(*gold,x)^int(rng.random()<(.09 if len(x)>6 else .01))])
    return dict(trace=trace,supply=clock()-tick)


def solve(exe,rows,mode,meta):
    lines = []
    for r in rows:
        z = r[mode]
        tick = clock()
        triples = [(q,y,r['w'][len(m.WORDS[q])]) for q,y in z['trace']]
        z['weight'] = clock()-tick
        lines.extend(f'{q} {y} {v}' for q,y,v in triples)
    buf = '\n'.join(lines)+'\n'
    tick = clock()
    output = subprocess.check_output([exe],input=buf,text=True,timeout=300).splitlines()
    wall = clock()-tick
    size,peak,unit = output.pop().split()
    assert unit=='kB'
    meta['runs'].append(dict(first=rows[0]['key'],mode=mode,wall_ns=wall,bytes=int(size),peak_kib=int(peak)))
    for r,line in zip(rows,output,strict=True):
        dt,n,l,cost,*table = map(int,line.split())
        r[mode].update(build=dt,visited=n,leaves=l,cost=cost,model=bytes(table).hex())


def prepare368(so,cpu,*,native=False):
    seen = excluded(True)
    with open('results/r340/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open('results/r341/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open("results/r342/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r343/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r346/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r347/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r348/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r349/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r350/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r351/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["H"]["gold"][0]) for r in map(json.loads, f))
    with open('results/r353/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    meta,lib = setup(so,cpu,True)
    lib.acquire350.argtypes = [ct.c_void_p,ct.c_void_p,Answer,ct.c_void_p]
    lib.select348.argtypes = [ct.c_void_p]*4
    meta.update(excluded=len(seen),fits={},sklearn=m.sklearn.__version__)

    with gzip.open('results/r354/tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==4864
    seen.update(tuple(r['gold'][0]) for r in rows)

    with gzip.open('results/r355/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))


    lib.decode359.argtypes = [ct.c_void_p]*4
    lib.acquire360.argtypes = lib.acquire350.argtypes+[ct.c_void_p]*2
    lib.acquire361.argtypes = lib.acquire360.argtypes+[ct.c_void_p]
    for n in (356,357,358,359,360,361,362,363,364,365):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    lib.decode365.argtypes = lib.decode364.argtypes = lib.decode323.argtypes
    lib.profile365.argtypes = [ct.c_void_p]*3
    meta.update(load=[],runs=[])
    calls = SimpleNamespace(decode323=lib.decode364,acquire361=lib.acquire361,select348=lib.select348)
    meta['excluded'] = len(seen)
    return seen,meta,(lib if native else calls)


def main(root,so,exe):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen,meta,calls = prepare368(so,cpu)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(36801,36804):
            tick = clock()
            with np.load(f'results/r339/{seed-2900}.npz') as f:
                net = tuple(f.values())
            meta['load'].append(clock()-tick)
            rows = []
            stream = five_targets(seed,seen)
            for i in range(128):
                key = seed*10000+i
                gold = next(stream)
                row = {}
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+368000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['fit'] = fit
                    row['cal'] = elapsed+fit['base']+fit['convert']
                row.update(key=key,gold=gold,w=w.tolist())
                for a in random.Random(key).sample('APHFN',5):
                    if a=='A':
                        src = trial(calls,key,gold,w,p,None,offset=968000000,order_override='L')
                        row[a] = dict(trace=src['L']['trace'],
                                      supply=src['common']+src['Cbank']['retrieve']+src['L']['acquire'])
                    else:
                        tick = clock()
                        factor = p['C'][[len(x) for x in m.WORDS]] if a in 'FN' else None
                        elapsed = clock()-tick
                        row[a] = acquire(key,gold,a,net,factor)
                        row[a]['supply'] += elapsed
                rows.append(row)
            for a in random.Random(seed).sample('APHFN',5):
                solve(exe,rows,a,meta)
            for r in rows:
                test = words(r['key'],968000000)
                truth = bytes(m.accepts(*r['gold'],x) for x in test)
                for a in random.Random(r['key']+368).sample('APHFN',5):
                    rec = r[a]
                    raw = bytes.fromhex(rec['model'])
                    model = raw[:10],raw[10]
                    tick = clock()
                    labels = bytes(m.accepts(*model,x) for x in test)
                    rec.update(execute=clock()-tick,labels=labels.hex(),exact=bool(m.equivalent(model,r['gold'])),
                               correct=sum(x==y for x,y in zip(labels,truth)))
                print(json.dumps(r,separators=(',',':')),file=dst)
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),*sys.argv[2:])
