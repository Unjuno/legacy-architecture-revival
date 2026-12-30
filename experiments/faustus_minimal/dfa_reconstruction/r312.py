"""Counterfactual restarts on the same GW prefix."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
from r298 import encode, expit
from r310 import draw, equivalents, m, search, words


def read(name):
    return list(map(json.loads,Path('results',name+'.jsonl').read_text().splitlines()))


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    data = [read(f'r{n}/tasks') for n in (300,309,310)]
    with (root/'tasks.jsonl').open('x') as dst:
        for i,(r,old,prev) in enumerate(zip(*data,strict=True)):
            block = 30001+i//128
            if i%128==0:
                source = read(f'r307/{block}P')
                with np.load(f'results/r181/{block-11900}.npz') as f:
                    w,v,b,c = [f[f'arr_{j}'] for j in range(4)]
            src = source[i%128]
            key = r['key']
            assert key==old['key']==prev['key']==src['key']
            trace = r['trace']+[[s['q'],s['y']] for s in src['steps']]
            starts = [bytes.fromhex(old['G']['initial'])[:10]]+list(map(bytes.fromhex,prev['extra']))
            p = expit(np.maximum(encode(trace)@w+b,0)@v+c)
            u = np.random.default_rng(key+312000000).random((4,15))
            resets = dict(C=None,R=draw(np.ones(55),u),L=draw(p,u))
            row = dict(key=key)
            test = words(key,900000000)
            truth = bytes(m.accepts(*r['gold'],x) for x in test)
            variants = equivalents(*r['gold'])
            edges = {t[:10] for t in variants}
            for arm,tables in resets.items():
                reset = None if tables is None else [bytes(t[:10]) for t in tables]
                rec,models = search(starts,'W',trace,16,reset)
                assert rec['path'][:8]==prev['GW']['path']
                t = bytes.fromhex(rec['model'])
                labels = bytes(m.accepts(t[:10],t[10],x) for x in test)
                rec.update(reset=[x.hex() for x in reset] if reset else [],
                           graph=any(x[:10] in edges for x in models),
                           covered=bool(variants & models),exact=t in variants,
                           labels=labels.hex(),correct=sum(x==y for x,y in zip(labels,truth)))
                row[arm] = rec
            print(json.dumps(row),file=dst)
            assert time.process_time()<300
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
