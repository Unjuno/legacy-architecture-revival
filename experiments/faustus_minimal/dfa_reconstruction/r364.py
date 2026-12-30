"""R364: balanced 24-observation lower-bound test."""
from types import SimpleNamespace
from r362 import (Answer, RATES, calibrate, clock, ct, excluded, five_targets,
                  gzip, json, m, np, os, Path, random, setup, sys, time, trial)


def repeated(lib,key,gold,w,p):
    times = []
    for pair in random.Random(key+364).sample(['BP','PB'],2):
        for arm in pair:
            calls = SimpleNamespace(decode323=lib.decode323 if arm=='B' else lib.decode364,
                                    acquire361=lib.acquire361,select348=lib.select348)
            row = trial(calls,key,gold,w,p,None,offset=964000000,order_override='L')
            if not times:
                first = row
            assert row['Cbank']['pool']==first['Cbank']['pool']
            assert all(row['L'][k]==first['L'][k] for k in ('trace','model','labels','correct','exact'))
            times.append(dict(arm=arm,common=row['common'],retrieve=row['Cbank']['retrieve'],
                              **{k:row['L'][k] for k in ('acquire','select','execute')}))
    first['times'] = times
    first['blocks'] = lib.blocks364()
    first['skipped'] = lib.skipped364()
    return first


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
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
    for n in (356,357,358,359,360,361,362,363):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    lib.decode364.argtypes = lib.decode323.argtypes
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(36401,36404):
            stream = five_targets(seed,seen)
            for i in range(128):
                key = seed*10000+i
                gold = next(stream)
                row = {}
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+364000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['fit'] = fit
                    row['cal'] = elapsed+fit['base']+fit['convert']
                row.update(repeated(lib,key,gold,w,p))
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<240
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
