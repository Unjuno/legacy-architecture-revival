"""Offline posterior thinning with the unmodified R539 native backend."""
from pathlib import Path
import json
import os
import random
import statistics
import struct
import subprocess
import sys
import tempfile
import time
from scipy.stats import t
from fixture_r538 import compile_graph,build
import numpy as np

def match(bucket,second,k=8):
    n = len(bucket)
    if n<=k:
        return bucket
    masks = np.array([int.from_bytes(r[8:],'little') for r in bucket])
    x = 2*((masks[:,None]>>np.arange(14))&1)-1
    if second:
        a,b = np.triu_indices(14,1)
        x = np.column_stack([x,x[:,a]*x[:,b]])
    # All feature norms are identical. Maximize dot product with residual.
    target = x.sum(axis=0)
    residual = target.copy()
    selected = []
    for _ in range(k):
        scores = x@residual
        scores[selected] = np.iinfo(scores.dtype).min
        j = int(scores.argmax())
        selected.append(j)
        residual += target-n*x[j]
    return [bucket[i] for i in sorted(selected)]


def thin(bucket,arm,rng):
    if arm=='full':
        return bucket
    if arm in ('mean8','pair8','pair6','pair7'):
        return match(bucket,arm.startswith('pair'),int(arm[-1]))
    k = 8 if arm=='random8' else int(arm[3:])
    n = len(bucket)
    if n<=k:
        return bucket
    if arm=='random8':
        return sorted(rng.sample(bucket,k))
    return [bucket[(2*i+1)*n//(2*k)] for i in range(k)]


def pack(graphs,trees,arm):
    rng = random.Random(54000)
    blob = bytearray()
    for (_,m,records),tree in zip(graphs,trees,strict=True):
        q,yes,no = tree['tree']
        branches = [no[0],yes[0]]
        buckets = [[] for _ in range(4)]
        for bits,record in zip(m,records):
            u = bits>>q&1
            buckets[2*u+(bits>>branches[u]&1)].append(record)
        kept = [x for bucket in buckets for x in thin(bucket,arm,rng)]
        blob.extend(struct.pack('<HBBB',len(kept),q,*branches))
        blob.extend(b''.join(kept))
    return blob


def requests(graphs,run):
    buf = bytearray()
    for seed in range(100*run+1,100*run+5):
        rng = random.Random(seed)
        for _ in range(1024):
            i = rng.randrange(512)
            buf.extend(struct.pack('<HH',i,rng.choice(graphs[i][1])))
            for _ in range(8):
                buf.extend(rng.sample(range(256),64))
    return buf


def summarize(raw,outputs,rows,primary):
    gold = raw[2::3]
    correct = {a:[int(x==y) for x,y in zip(out[1::2],gold,strict=True)] for a,out in outputs.items()}
    def stats(values):
        s = sorted(values)
        ranks = (0,12,20,28,40) if len(s)==41 else (0,4,10,16,20)
        return [s[i] for i in ranks]
    result = {}
    for a,ok in correct.items():
        delta = [x-y for x,y in zip(ok,correct['full'])]
        paired = [sum(delta[i:i+8])/8 for i in range(0,len(ok),8)]
        mean = statistics.mean(paired)
        rad = float(t.ppf(.9875,4095)*statistics.stdev(paired)/64)
        result[a] = dict(accuracy=sum(ok)/len(ok),gap=[mean-rad,mean,mean+rad],
                         gain=delta.count(1),loss=delta.count(-1),
                         live=sum(q!=0 for q in outputs[a][::2])/len(ok),
                         speed=stats(r['full'][0]/r[a][0] for r in rows),
                         ns=stats(r[a][0]/16384 for r in rows),
                         peak=stats(r[a][1] for r in rows),
                         packing=stats(r[a][3] for r in rows),
                         bytes=rows[0][a][4]+5120)
    p = result[primary]
    gap,v = p['gap'],p['speed']
    status = ('PASS' if gap[0]>=-.01 and v[1]>=2 else
              'FAIL' if gap[2]<-.01 or v[3]<2 else 'UNCERTAIN')
    if primary in ('pair6','pair7') and (p['bytes']>result['full']['bytes'] or p['peak'][2]>result['full']['peak'][2]):
        status = 'FAIL'
    return dict(status=status,arms=result)


def main(root,exe,run=540):
    assert run in (540,541,542,543,544)
    arms = ['full','mid8','random8']+(['mean8','pair8'] if run==541 else ['mid4','mid16'])
    primary = 'pair8' if run==541 else 'mid8'
    if run>=542:
        primary = 'pair6' if run==542 else 'pair7'
        arms = ['full',primary]
    fixture = run if run>=541 else 538
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                compiler=subprocess.getoutput('g++ --version | head -1'),
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    trees = [json.loads(s) for s in Path('results/r537/trees.jsonl').read_text().splitlines()]
    tasks = [json.loads(s)['task'] for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
    start = time.perf_counter_ns()
    graphs = [compile_graph(t) for t in tasks]
    meta['compile_ns'] = time.perf_counter_ns()-start
    meta['thin_ns'] = {}
    inputs = requests(graphs,fixture)
    if run>=541:
        with tempfile.TemporaryDirectory() as tmp:
            build(root,Path(tmp)/'source',fixture)
    raw = ((root if run>=541 else Path('results/r538'))/'expected.bin').read_bytes()
    rows,outputs = [],{}
    with tempfile.TemporaryDirectory() as tmp,(root/'blocks.jsonl').open('x') as f:
        for arm in arms:
            start = time.perf_counter_ns()
            blob = pack(graphs,trees,arm)
            meta['thin_ns'][arm] = time.perf_counter_ns()-start
            (Path(tmp)/arm).write_bytes(blob+inputs)
        (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
        for seed in range(100*run+11,100*run+(52 if run>=542 else 32)):
            jobs = {}
            for a in random.Random(seed).sample(arms,len(arms)):
                proc = subprocess.run([exe,Path(tmp)/a,str(seed),'8'],capture_output=True,check=True)
                if a not in outputs:
                    outputs[a] = proc.stdout
                    (root/(a+'.bin')).write_bytes(proc.stdout)
                assert proc.stdout==outputs[a] and len(proc.stdout)==65536
                jobs[a] = list(map(int,proc.stderr.split()))
                assert jobs[a][2]==4*(256*sum(proc.stdout[::2])+sum(proc.stdout[1::2]))
            rows.append(jobs)
            print(json.dumps(dict(seed=seed,jobs=jobs)),file=f,flush=True)
    assert outputs['full']==bytes(x for j,x in enumerate(raw) if j%3!=2)
    report = summarize(raw,outputs,rows,primary)
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'])


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),*map(int,sys.argv[3:]))
