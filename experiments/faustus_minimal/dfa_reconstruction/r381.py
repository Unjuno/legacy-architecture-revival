"""Nested graph samples and isolated native workers for catalogue scaling."""
import gzip
import io
import json
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import numpy as np
from r368 import prepare368, five_targets, calibrate, RATES, clock, panel, other, words, m

SIZES = dict(F=1,H=2,Q=4,S=16)


def inputs(seed,seen):
    rows = []
    buf = io.BytesIO()
    for i in range(128):
        key = seed*10000+i
        t,b = next(seen)
        row = dict(key=key,gold=[t,b])
        if i%16==0:
            tick = clock()
            flips = np.random.default_rng(key+381000000).random((64,9))<RATES['H']
            elapsed = clock()-tick
            w,p,fit = calibrate(flips)
            row['cal'] = elapsed+fit['base']+fit['convert']
        row['w'] = w.tolist()
        rng = random.Random(key)
        noise = [int(x<.01)+2*int(x<.09) for x in (rng.random() for _ in range(48))]
        prefix = panel+random.Random(key+1000000).sample(other,16)[:12]
        order = list(range(511))
        random.Random(key+610000000).shuffle(order)
        for q in prefix:
            order.remove(q)
        test = words(key,981000000)
        row['truth'] = bytes(m.accepts(t,b,x) for x in test)
        buf.write(bytes([*t,b,*noise]))
        buf.write(np.array(prefix+order,np.int32).tobytes())
        buf.write(w.tobytes()+p['C'].tobytes())
        buf.write(bytes(int(c=='b') for x in test for c in x))
        rows.append(row)
    return rows,buf.getvalue()


def worker(exe,seed,a,perm,rows,buf,*,mode=None,model=None):
    tick = clock()
    mask = np.zeros(len(perm),np.uint8)
    mask[perm[:len(perm)//SIZES[a]]] = 1
    data = np.asarray(panel,np.int32).tobytes()+mask.tobytes()+buf
    start = clock()
    f = io.BytesIO(subprocess.check_output([exe,mode,model] if model else [exe,mode] if mode else [exe],input=data,timeout=300))
    wall = clock()-start
    size,setup = struct.unpack('=qq',f.read(16))
    for r in rows:
        retrieval,acquisition,built,total = struct.unpack('=4q',f.read(32))
        if mode:
            seeded,idx,upper,scored,visits,leaves = struct.unpack('=q5i',f.read(28))
        trace = np.frombuffer(f.read(384),np.int32).reshape(48,2).tolist()
        bank = f.read(12288)
        table = bytes(struct.unpack('=11i',f.read(44)))
        cost, = struct.unpack('=i',f.read(4))
        labels = f.read(128)
        r[a] = dict(trace=trace,pool=bank.hex(),model=table.hex(),cost=cost,labels=labels.hex(),
                    exact=bool(m.equivalent((table[:10],table[10]),r['gold'])),
                    correct=sum(x==y for x,y in zip(labels,r['truth'],strict=True)),
                    retrieval=retrieval,selection=acquisition-retrieval,build=built-acquisition,
                    execute=total-built,total=total)
        if mode:
            r[a].update(seed_ns=seeded-acquisition,index=idx,upper=upper,scored=scored,
                        visits=visits,leaves=leaves)
    peak, = struct.unpack('=i',f.read(4))
    assert not f.read()
    return dict(seed=seed,arm=a,graphs=int(mask.sum()),catalogue_bytes=size,setup_ns=setup,
                input_ns=start-tick,wall_ns=wall,peak_kib=peak)


def main(root,so,exe):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen,meta,_ = prepare368(so,cpu,native=True)
    meta['controller_setup_ns'] = meta.pop('setup')
    for n in [368,369,*range(371,375),*range(376,380)]:
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(38101,38104):
            tick = clock()
            perm = np.random.default_rng(seed+342900).permutation(160675)
            meta.setdefault('permutation_ns',[]).append(clock()-tick)
            rows,buf = inputs(seed,five_targets(seed,seen))
            for a in random.Random(seed).sample(list(SIZES),4):
                meta['runs'].append(worker(exe,seed,a,perm,rows,buf))
            for r in rows:
                del r['truth']
                print(json.dumps(r,separators=(',',':')),file=dst)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
