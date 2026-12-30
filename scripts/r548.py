"""Independent simulation oracle, native replay and paired task analysis."""
import itertools
import json
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile
import numpy as np
from scipy.stats import t


def fixture(root,run=548):
    ranks = np.array(list(itertools.permutations(range(8))),dtype=np.int16)
    panels = []
    for line in Path('results/r509/runs.jsonl').read_text().splitlines():
        task = json.loads(line)['task']
        edges = set(map(tuple,task['edges']))
        pool = ranks
        for a,b in sorted(edges):
            pool = pool[pool[:,a]<pool[:,b]]
        qs = [q for q in itertools.combinations(range(8),2) if q not in edges and q[::-1] not in edges]
        panels.append((task['d'],pool,qs))
    raw = bytearray()
    gold = bytearray()
    for seed in range(run*100+11,run*100+15):
        rng = random.Random(seed)
        for _ in range(1024):
            i = rng.randrange(512)
            d,pool,qs = panels[i]
            rank = rng.choice(pool)
            reply = sum(int(rank[a]<rank[b])<<j for j,(a,b) in enumerate(qs))
            raw.extend(struct.pack('<HH',i,reply))
            order = rank.argsort().tolist()
            for _ in range(8):
                g = rng.sample(range(256),64)
                raw.extend(g)
                gold.append(max(g,key=lambda x:tuple((x>>b&1)*d[b] for b in order)))
    return raw,gold


def summarize(root):
    meta = json.loads((root/'build.json').read_text())
    gold = np.fromfile(root/'gold.bin','u1')
    correct = {}
    arms = {}
    for path in sorted(root.glob('*.tbl')):
        key = path.stem
        out = np.fromfile(root/f'{key}.bin','u1').reshape(-1,2)
        ok = (out[:,0]!=255)&(out[:,1]==gold)
        correct[key] = ok.reshape(-1,8).mean(axis=1)
        arm = dict(acc=ok.mean(),abstain=int((out[:,0]==255).sum()),
                   live=np.mean((out[:,0]>0)&(out[:,0]<255)),bytes=path.stat().st_size+5120)
        if key!='pair7':
            counts = np.array(json.loads((root/f'{key}.json').read_text()))
            arm.update(valid=counts[:,1].sum()/counts[:,0].sum(),distinct=counts[:,2].mean(),
                       empty=int((counts[:,1]==0).sum()))
        arms[key] = arm
    methods = {}
    for name in ['raw','guided','dp','kahn']:
        keys = [name+str(i) for i in range(54801,54804)]
        diff = np.mean([correct[k] for k in keys],axis=0)-correct['pair7']
        rad = t.ppf(.975,4095)*diff.std(ddof=1)/64
        methods[name] = dict(acc=np.mean([arms[k]['acc'] for k in keys]),
                             gap=[diff.mean()-rad,diff.mean(),diff.mean()+rad],
                             build_ratio=[meta['build_ns']['pair7'+k[-5:]]/meta['build_ns'][k] for k in keys])
    gap = methods['guided']['gap']
    valid = all(v['valid']==1 for k,v in arms.items() if k.startswith('guided'))
    return dict(arms=arms,methods=methods,H08='FAIL' if not valid or gap[2]<-.01 else
                'PASS' if gap[0]>=-.01 else 'UNCERTAIN',H09='UNCERTAIN')


def measure(root,exe,run=548):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                compiler=subprocess.getoutput('g++ --version | head -1'),
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    raw,gold = fixture(root,run)
    with (root/'gold.bin').open('xb') as f:
        f.write(gold)
    paths = sorted(root.glob('*.tbl'))
    random.Random(54820).shuffle(paths)
    jobs = {}
    for path in paths:
        with tempfile.NamedTemporaryFile() as f:
            f.write(path.read_bytes()+raw)
            f.flush()
            p = subprocess.run([exe,f.name,'54820','8'],capture_output=True,check=True)
        with path.with_suffix('.bin').open('xb') as out:
            out.write(p.stdout)
        jobs[path.stem] = list(map(int,p.stderr.split()))
        assert len(p.stdout)==65536
        assert jobs[path.stem][2]==4*(sum(p.stdout[::2])*256+sum(p.stdout[1::2]))
    meta['jobs'] = jobs
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


def main(root,exe):
    measure(root,exe)
    report = summarize(root)
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['methods'],report['H08'])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
