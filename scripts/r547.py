"""Execute all four R545 score paths including compact ordinal decoding."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
from r545 import arms,fits


def pack(seed):
    keys = json.loads(Path('results/r546/keys.json').read_text())
    ranks = Path(f'results/r546/{seed}.tie').read_bytes()
    offsets = bytearray(128)
    for i,(n,s,a,b) in enumerate(keys):
        offsets[n*16+s*4+a] = i+1-b
    return offsets+ranks


def summarize(rows):
    def stats(vals):
        v = sorted(vals)
        return [v[i] for i in (0,4,10,16,20)]
    names = arms+['ordinal']
    speed = {a:stats(r[a][0]/r['ordinal'][0] for r in rows) for a in arms}
    peak = {a:stats(r[a][1] for r in rows) for a in names}
    size = {a:rows[0][a][4]+5120 for a in names}
    storage = peak['ordinal'][2]<=peak['live'][2] and size['ordinal']<=size['live']
    status = ('FAIL' if not storage or speed['live'][3]<2 else
              'PASS' if speed['live'][1]>=2 else 'UNCERTAIN')
    return dict(status=status,speed=speed,peak=peak,bytes=size,
                ns={a:stats(r[a][0]/16384 for r in rows) for a in names})


def run(root,source,folder):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                compiler=subprocess.getoutput('g++ --version | head -1'),
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),pack_ns={})
    for seed in fits:
        start = time.perf_counter_ns()
        data = pack(seed)
        meta['pack_ns'][seed] = time.perf_counter_ns()-start
        (root/f'{seed}.ord').write_bytes(data)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    base = Path('results/r545')
    rows = []
    with (root/'blocks.jsonl').open('x') as f:
        for seed in range(54731,54752):
            jobs = {}
            fit = fits[(seed-54731)%3]
            for a in random.Random(seed).sample(arms+['ordinal'],4):
                cmd = [folder/a,source,str(seed),'8']
                if a=='ordinal':
                    cmd.append(root/f'{fit}.ord')
                elif a!='classical':
                    cmd.append(base/f"{fit}.{'net' if a=='live' else 'table'}")
                proc = subprocess.run(cmd,check=True,capture_output=True)
                name = 'classical' if a=='classical' else str(fit)
                expected = (base/f'{name}.bin').read_bytes()
                assert proc.stdout==expected
                jobs[a] = list(map(int,proc.stderr.split()))
                assert jobs[a][2]==4*(256*sum(expected[::2])+sum(expected[1::2]))
            rows.append(jobs)
            print(json.dumps(dict(seed=seed,fit=fit,jobs=jobs)),file=f,flush=True)
    result = summarize(rows)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
