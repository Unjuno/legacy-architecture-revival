"""Vary only the number of answers between vote updates."""
from types import SimpleNamespace
import ctypes as ct
from r368 import (acquire, solve, prepare368, os, gzip, json, clock, np, five_targets,
                  RATES, calibrate, random, trial, m, words, time, Path, sys)


def main(root,so,exe,cycle=371):
    arms = {371:"ABF",372:"ADF",373:"AGF",374:"AFBGRM"}[cycle]
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen,meta,calls = prepare368(so,cpu)
    for n in [368,369,*range(371,cycle)]:  # R366 and R367 reuse R365 graphs
        opener = open if n<368 else gzip.open
        suffix = '' if n<368 else '.gz'
        with opener(f'results/r{n}/tasks.jsonl{suffix}','rt') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    lib = ct.CDLL(so)
    policies = {'A':calls}
    for a in arms[1:]:
        version = 374 if cycle==374 and a in 'BRM' else {'G':373,'D':372}.get(a,371)
        fn = getattr(lib,f'acquire{version}{a}')
        fn.argtypes = calls.acquire361.argtypes
        policies[a] = SimpleNamespace(decode323=calls.decode323,acquire361=fn,select348=calls.select348)
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(cycle*100+1,cycle*100+4):
            rows = []
            stream = five_targets(seed,seen)
            for i in range(128):
                key = seed*10000+i
                gold = next(stream)
                row = {}
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+cycle*1000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['fit'] = fit
                    row['cal'] = elapsed+fit['base']+fit['convert']
                row.update(key=key,gold=gold,w=w.tolist())
                for a in random.Random(key).sample(arms,len(arms)):
                    src = trial(policies[a],key,gold,w,p,None,offset=(cycle+600)*1000000,order_override='L')
                    pool = src['Cbank']['pool']
                    assert row.setdefault('pool',pool)==pool
                    row[a] = dict(trace=src['L']['trace'],acquire=src['L']['acquire'],
                                  supply=src['common']+src['Cbank']['retrieve']+src['L']['acquire'])
                rows.append(row)
            for a in random.Random(seed).sample(arms,len(arms)):
                solve(exe,rows,a,meta)
            for r in rows:
                test = words(r['key'],(cycle+600)*1000000)
                truth = bytes(m.accepts(*r['gold'],x) for x in test)
                for a in random.Random(r['key']+cycle).sample(arms,len(arms)):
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
