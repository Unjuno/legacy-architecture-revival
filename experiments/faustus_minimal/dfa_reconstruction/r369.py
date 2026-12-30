"""R369: intervention on reliability during question selection only."""
from r368 import (acquire, solve, prepare368, os, gzip, json, clock, np, five_targets,
                  RATES, calibrate, random, trial, m, words, time, Path, sys)


def main(root,so,exe):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen,meta,calls = prepare368(so,cpu)
    with gzip.open('results/r368/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(36901,36904):
            tick = clock()
            with np.load(f'results/r339/{seed-3000}.npz') as f:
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
                    flips = np.random.default_rng(key+369000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['fit'] = fit
                    row['cal'] = elapsed+fit['base']+fit['convert']
                row.update(key=key,gold=gold,w=w.tolist())
                for a in random.Random(key).sample('APHFNUV',7):
                    if a=='A':
                        src = trial(calls,key,gold,w,p,None,offset=969000000,order_override='L')
                        row[a] = dict(trace=src['L']['trace'],
                                      supply=src['common']+src['Cbank']['retrieve']+src['L']['acquire'])
                    else:
                        tick = clock()
                        factor = p['C'][[len(x) for x in m.WORDS]] if a in 'FN' else 1.0
                        elapsed = clock()-tick
                        row[a] = acquire(key,gold,{'U':'F','V':'N'}.get(a,a),net,factor)
                        row[a]['supply'] += elapsed
                rows.append(row)
            for a in random.Random(seed).sample('APHFNUV',7):
                solve(exe,rows,a,meta)
            for r in rows:
                test = words(r['key'],969000000)
                truth = bytes(m.accepts(*r['gold'],x) for x in test)
                for a in random.Random(r['key']+369).sample('APHFNUV',7):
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
