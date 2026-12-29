"""Paired end-to-end runtime and independent tuple replay."""
import json
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys
import tempfile

sizes = [2,6,16,64,4,12,32,128]
arms = ['double','float','levels','switch']
names = ['multi50901','multi50902','multi50903','switch']


def fixture():
    rng = random.Random(51700)
    data = bytearray()
    expected = {(name,r):bytearray() for name in names for r in (1,8)}
    gold = bytearray()
    for line in Path('results/r509/runs.jsonl').read_text().splitlines():
        row = json.loads(line)
        t = row['task']
        d,o = t['d'],t['order']
        data.extend(o.index(i) for i in range(8))
        data.extend(int(s>0) for s in d)
        for pair in sorted(sorted(e) for e in t['edges']):
            data.extend(pair)
        rules = [o]+[[x//2 for x in bytes.fromhex(s)] for s in row['payloads'][1:]]
        ranks = [[tuple((v>>i&1)*d[i] for i in order) for v in range(256)] for order in rules]
        for k,n in enumerate(sizes):
            groups = [rng.sample(range(256),n) for _ in range(8)]
            data.extend(sum(groups,[]))
            gold.extend(max(g,key=ranks[0].__getitem__) for g in groups)
            for name in names:
                pick = row['picks'][name][k]
                rule = bytes.fromhex(row['payloads'][1+pick])
                winners = bytes(max(g,key=ranks[1+pick].__getitem__) for g in groups)
                for r in (1,8):
                    expected[name,r].extend(rule+bytes([pick])+winners[:r]+bytes(8-r))
    return data,expected,gold


def summary(rows):
    result = {}
    for r in ('1','8'):
        raw = [b['times'][r] for b in rows]
        med = statistics.median
        ns = {a:med(t[a][0] for t in raw)/16384 for a in arms}
        peak = {a:med(t[a][1] for t in raw) for a in arms}
        ratios = {}
        for arm in ('double','float','switch'):
            v = sorted(t[arm][0]/t['levels'][0] for t in raw)
            ratios[arm] = [v[i] for i in (0,5,10,15,20)]
        result[r] = dict(ns=ns,peak_kib=peak,ratios=ratios)
    sizes_b = [Path(f'results/r513/{fit}.bin').stat().st_size+144 for fit in range(50901,50904)]
    small = max(sizes_b)<=1412 and result['1']['peak_kib']['levels']<=result['1']['peak_kib']['float']
    ratio = result['1']['ratios']['float']
    result.update(level_bytes=sizes_b,status='FAIL' if not small or ratio[3]<2 else
                  'PASS' if ratio[1]>=2 else 'UNCERTAIN')
    return result


def run(root,exe64,exe32):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                compiler=subprocess.getoutput('g++ --version | head -1'),
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    data,expected,gold = fixture()
    (root/'gold.bin').write_bytes(gold)
    for name in names:
        (root/f'{name}.bin').write_bytes(expected[name,8])
    def call(arm,fit,r,seed):
        exe = exe32 if arm=='float' else exe64
        path = dict(double=f'results/r511/{fit}.bin',float=f'results/r516/{fit}.bin',
                    levels=f'results/r513/{fit}.bin',switch='/dev/null')[arm]
        code = dict(double=0,float=0,levels=3,switch=2)[arm]
        proc = subprocess.run([exe,str(code),path,str(seed),str(r),file.name],capture_output=True,check=True)
        out = expected['switch' if arm=='switch' else f'multi{fit}',r]
        assert proc.stdout==out,(fit,arm,r,seed)
        if seed:
            times = list(map(int,proc.stderr.split()))
            assert times[2]==4*sum(sum(out[j::17]) for j in range(9,9+r))
            return times
    blocks = []
    with tempfile.NamedTemporaryFile() as file, (root/'blocks.jsonl').open('x') as f:
        file.write(data)
        file.flush()
        jobs = [(a,r) for a in arms for r in (1,8)]
        for fit in range(50901,50904):
            for a,r in jobs:
                call(a,fit,r,0)
        for seed in range(51701,51722):
            fit = 50901+(seed-51701)%3
            times = {'1':{},'8':{}}
            order = random.Random(seed).sample(jobs,8)
            for a,r in order:
                times[str(r)][a] = call(a,fit,r,seed)
            blocks.append(dict(seed=seed,fit=fit,order=order,times=times))
            print(json.dumps(blocks[-1]),file=f,flush=True)
    report = summary(blocks)
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    run(Path(sys.argv[1]),*sys.argv[2:])
