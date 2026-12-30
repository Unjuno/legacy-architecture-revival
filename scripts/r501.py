"""Cross-check native probes then benchmark direct, neural and tabulated actions."""
from pathlib import Path
import json
import os
import random
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_lottery import acquire_lottery, UNITS
from experiments.faustus_minimal.priority_policy import ORDERS

root = Path(sys.argv[1])
exe = sys.argv[2]
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
direct = Path('results/r500/499.bin')
mix = json.loads(Path('results/r499/mix.json').read_text())


class Ticket:
    def randrange(self,n):
        assert n==UNITS
        return self.value


def reference():
    result = bytearray()
    ticket = Ticket()
    blob = direct.read_bytes()
    for b in range(1024):
        start = 0
        for mass in [w[b//16] for _,w,_ in mix]+[UNITS]:
            stop = min(start+mass,UNITS)
            if start<stop:
                for ticket.value in (start,stop-1):
                    bits = iter([2*int(x) for x in format(b,'010b')]+[1])
                    def ask(q):
                        result.append(13+9*q[0]+3*q[1]+q[2])
                        return next(bits)
                    a = acquire_lottery(blob,ask,ticket)
                    result.append(1+ORDERS.index(a) if a else 0)
            start = stop
    return result


expected = reference()
assert subprocess.check_output([exe,direct,'check'])==expected
meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
            host=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
            MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),
            compiler=subprocess.getoutput('g++ --version | head -1'),
            cpu=list(os.sched_getaffinity(0)),paths=len(expected)//12,compile_ns={})
models = []
for fit in (501,502,503):
    model = root/f'{fit}.bin'
    table = root/f'{fit}.table'
    proc = subprocess.run([exe,model,'compile'],check=True,capture_output=True)
    assert proc.stdout==direct.read_bytes()
    meta['compile_ns'][fit] = int(proc.stderr)
    with table.open('xb') as f:
        f.write(proc.stdout)
    assert subprocess.check_output([exe,model,'check'])==expected
    models.append(dict(direct=direct,online=model,table=table))
(root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
keys = 'ns load_ns peak_kib good wrong downstream checksum'.split()
rows = []
with (root/'blocks.jsonl').open('x') as f:
    for i,seed in enumerate(range(50101,50122)):
        paths = models[i%3]
        block = {}
        for arm in random.Random(seed+200000).sample(list(paths),3):
            values = subprocess.check_output([exe,paths[arm],str(seed)]).split()
            block[arm] = dict(zip(keys,map(int,values),strict=True))
        print(json.dumps(dict(seed=seed,fit=501+i%3,block=block)),file=f,flush=True)
        assert all(len({r[k] for r in block.values()})==1 for k in keys[3:])
        rows.append(block)


def stats(seq):
    a = sorted(seq)
    return dict(median=a[10],interval=[a[5],a[15]],limits=[a[0],a[-1]])


report = {}
for arm,path in models[0].items():
    report[arm] = dict(bytes=path.stat().st_size,**{
        k:stats(r[arm][k] for r in rows) for k in keys[:3]})
ratio = stats(r['online']['ns']/r['table']['ns'] for r in rows)
lo,hi = ratio['interval']
small = (report['table']['bytes']<=report['online']['bytes'] and
         report['table']['peak_kib']['median']<=report['online']['peak_kib']['median'])
report.update(ratio=ratio,status='FAIL' if not small or hi<2 else 'PASS' if lo>=2 else 'UNCERTAIN')
(root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
