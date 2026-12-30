"""Matched acquisition timing and archive verification."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from scipy.stats import t

arms = ['classical','table','live']
fits = [54521,54522,54523]


def read(root,name):
    return np.fromfile(root/f'{name}.bin',dtype='u1').reshape(4096,8,2)


def report(root):
    gold = np.fromfile(root/'gold.bin',dtype='u1').reshape(4096,8)
    outputs = {str(k):read(root,k) for k in ['classical',*fits]}
    correct = {k:(v[:,:,1]==gold) for k,v in outputs.items()}
    base = correct['classical']
    diff = base.mean(axis=1)-np.mean([correct[str(k)].mean(axis=1) for k in fits],axis=0)
    gap = float(diff.mean())
    radius = float(diff.std(ddof=1)*t.ppf(.9875,4095)/64)
    quality = {k:dict(acc=float(c.mean()),live=float((outputs[k][:,:,0]!=0).mean()),
                      fixed=int((c&~base).sum()),lost=int((~c&base).sum()),
                      changed=int((outputs[k][:,:,0]!=outputs['classical'][:,:,0]).sum()))
               for k,c in correct.items()}
    rows = [json.loads(s) for s in (root/'blocks.jsonl').read_text().splitlines()]
    assert len(rows)==21
    for i,r in enumerate(rows):
        assert r['seed']==54531+i and r['fit']==fits[i%3]
        for a in arms:
            q,w = outputs['classical' if a=='classical' else str(r['fit'])].astype(int).T
            assert r['jobs'][a][2]==4*int((256*q+w).sum())
    def stats(values):
        s = sorted(values)
        return [s[i] for i in (0,4,10,16,20)]
    jobs = [r['jobs'] for r in rows]
    ratios = {a:stats(j[a][0]/j['classical'][0] for j in jobs) for a in arms[1:]}
    v = ratios['table']
    status = ('PASS' if gap-radius>=-.01 and v[1]>=2 else
              'FAIL' if gap+radius<-.01 or v[3]<2 else 'UNCERTAIN')
    return dict(status=status,gap=gap,radius=radius,quality=quality,ratios=ratios,
                ns={a:stats(j[a][0]/16384 for j in jobs) for a in arms},
                peak_kib={a:stats(j[a][1] for j in jobs) for a in arms},
                bytes={a:jobs[0][a][4]+5120 for a in arms})


def run(root,source,folder):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                compiler=subprocess.getoutput('g++ --version | head -1'),
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    with (root/'meta.json').open('x') as f:
        print(json.dumps(meta,indent=2),file=f)
    with (root/'blocks.jsonl').open('x') as f:
        for seed in range(54531,54552):
            fit = fits[(seed-54531)%3]
            jobs = {}
            for a in random.Random(seed).sample(arms,3):
                cmd = [folder/a,source,str(seed),'8']
                if a!='classical':
                    cmd.append(root/f"{fit}.{'net' if a=='live' else 'table'}")
                p = subprocess.run(cmd,check=True,capture_output=True)
                name = 'classical' if a=='classical' else str(fit)
                expected = (root/f'{name}.bin').read_bytes()
                assert p.stdout==expected,(a,fit,sum(x!=y for x,y in zip(p.stdout,expected)))
                jobs[a] = list(map(int,p.stderr.split()))
            print(json.dumps(dict(seed=seed,fit=fit,jobs=jobs)),file=f,flush=True)
    result = report(root)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
