"""Pinned, paired block measurements in fresh Python processes."""
import json
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys
from time import perf_counter_ns as clock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS, compile_policy, acquire
from experiments.faustus_minimal.priority_lottery import compile_lottery, acquire_lottery

root = Path(sys.argv[1])
arms = ['485','495','499','499full']
cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0,{cpu})


def hwm():
    return int(next(x.split()[1] for x in Path('/proc/self/status').read_text().splitlines()
                    if x.startswith('VmHWM:')))


def worker(arm,seed):
    path = root/(arm+'.bin')
    if seed==0:
        filename = 'r485/l1m1.json' if arm=='485' else 'r'+arm[:3]+'/mix.json'
        t = clock()
        source = json.loads((Path('results')/filename).read_bytes())
        blob = (compile_policy(source,depth=10) if arm=='485'
                else compile_lottery(source,full=arm.endswith('full')))
        elapsed = clock()-t
        with path.open('xb') as f:
            f.write(blob)
        return dict(bytes=len(blob),compile_ns=elapsed,peak_kib=hwm())
    before = hwm()
    t = clock()
    blob = path.read_bytes()
    load = clock()-t
    data = random.Random(seed)
    tickets = random.Random(seed+100000)
    cases = [(data.choice(ORDERS),sum((data.randrange(20)==0)<<i for i in range(11)))
             for _ in range(8704)]
    deterministic = arm=='485'

    def run(batch):
        good = wrong = 0
        for order,mask in batch:
            (a,b,c),(x,y,z) = order
            def ask(q):
                nonlocal mask
                v = q[a]*x or q[b]*y or q[c]*z
                result = 1-v if mask&1 else 1+v
                mask >>= 1
                return result
            answer = (acquire(blob,ask,depth=10) if deterministic
                      else acquire_lottery(blob,ask,tickets))
            if answer:
                if answer==order:
                    good += 1
                else:
                    wrong += 1
        return good,wrong

    run(cases[:512])
    batch = cases[512:]
    t = clock()
    good,wrong = run(batch)
    ns = clock()-t
    return dict(ns=ns,load_ns=load,before_kib=before,peak_kib=hwm(),good=good,wrong=wrong)


def call(arm,seed):
    return json.loads(subprocess.check_output([sys.executable,'-S',__file__,str(root),arm,str(seed)]))


def summary(values):
    s = sorted(values)
    return dict(min=s[0],median=s[10],max=s[-1],ci=[s[5],s[15]])


def run():
    root.mkdir()
    subprocess.run([sys.executable,'-S','scripts/check_r500.py'],check=True,
                   stdout=(root/'checks.txt').open('x'))
    meta = dict(cpu=cpu,python=sys.version,revision=subprocess.getoutput('git rev-parse HEAD'),
                host=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
                build={a:call(a,0) for a in arms})
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    blocks = []
    with (root/'blocks.jsonl').open('x') as f:
        for seed in range(50001,50022):
            order = random.Random(seed+200000).sample(arms,len(arms))
            row = {a:call(a,seed) for a in order}
            print(json.dumps(dict(seed=seed,row=row)),file=f,flush=True)
            assert all(row['499'][k]==row['499full'][k] for k in ('good','wrong'))
            blocks.append(row)
    out = {}
    for a in arms:
        out[a] = dict(ns=summary([b[a]['ns']/8192 for b in blocks]),
                      per_second=summary([8192e9/b[a]['ns'] for b in blocks]),
                      peak_kib=summary([b[a]['peak_kib'] for b in blocks]),
                      ratio=summary([b[a]['ns']/b['485']['ns'] for b in blocks]))
    lo,hi = out['499']['ratio']['ci']
    out['status'] = ('FAIL' if lo>1.25 or meta['build']['499']['bytes']>4094
                     else 'PASS' if hi<=1.25 else 'UNCERTAIN')
    (root/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if len(sys.argv)==4:
    print(json.dumps(worker(sys.argv[2],int(sys.argv[3]))))
else:
    run()
