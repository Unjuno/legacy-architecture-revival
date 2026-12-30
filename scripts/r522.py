"""Independent winner oracle and paired measurements of wider signed rules."""
import json
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile


def oracle(rule,group):
    survivors = list(range(len(group)))
    for b in rule:
        better = [i for i in survivors if (group[i]>>(b>>1))&1==b&1]
        if better:
            survivors = better
        if len(survivors)==1:
            break
    return survivors[0]


def fixture(seed):
    rng = random.Random(seed)
    buf = bytearray()
    outputs = bytearray()
    for w,fmt in zip((8,16,32,64),'BHIQ'):
        pack = struct.Struct('<64'+fmt).pack
        for _ in range(128):
            rule = [2*i+rng.getrandbits(1) for i in rng.sample(range(w),w)]
            buf.extend(rule)
            mask = sum(1<<(b>>1) for b in rule[:w//2])
            truth = bytearray()
            groups = [[rng.getrandbits(w) for _ in range(64)] for _ in range(8)]
            for stress in (False,True):
                for g in groups:
                    group = [v&~mask | (g[0]&mask) for v in g] if stress else g
                    buf.extend(pack(*group))
                    truth.append(oracle(rule,group))
            buf.extend(truth)
            outputs.extend(truth)
    return buf,outputs


def report(rows):
    cells = {}
    def stats(v):
        return [sorted(v)[i] for i in (0,8,15,22,30)]
    for w in (8,16,32,64):
        for s in (0,1):
            for u in (1,8):
                times = {m:[r[w,m,s,u]/512 for r in rows] for m in range(4 if w==8 else 3)}
                cells[f'{w}-{s}-{u}'] = dict(ns=[stats(v) for v in times.values()],
                    early_table=stats([x/y for x,y in zip(times[1],times[2])]))
    gates = [cells[f'{w}-0-8']['early_table'] for w in (16,32,64)]
    status = 'PASS' if all(v[1]>=2 for v in gates) else 'FAIL' if any(v[3]<2 for v in gates) else 'UNCERTAIN'
    return dict(status=status,cells=cells)


def run(root,exe,first=52201,analyze=report):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                compiler=subprocess.getoutput('g++ --version | head -1'),
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'blocks.jsonl').open('x') as f,(root/'winners.bin').open('xb') as winners:
        for seed in range(first,first+31):
            buf,gold = fixture(seed)
            winners.write(gold)
            with tempfile.NamedTemporaryFile() as tmp:
                tmp.write(buf)
                tmp.flush()
                proc = subprocess.run([exe,tmp.name,str(seed)],capture_output=True,text=True,check=True)
            jobs = [list(map(int,line.split())) for line in proc.stdout.splitlines()]
            row = {}
            for block,w,m,s,u,ns,total in jobs:
                offset = (w.bit_length()-4)*2048+8*s
                assert total==4*sum(sum(gold[offset+i:offset+2048-8*s:16]) for i in range(u))
                assert block==seed and ns>0
                row[w,m,s,u]=ns
            assert len(row)==len(jobs)
            rows.append(row)
            print(json.dumps(dict(seed=seed,peak_kib=int(proc.stderr),jobs=jobs)),file=f,flush=True)
    result = analyze(rows)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])


if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2])
