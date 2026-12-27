"""Paired cold-to-warm sequences with identical native output buffers."""
import json
import os
from pathlib import Path
import resource
import subprocess
import sys

root = Path(sys.argv[1])
root.mkdir()
cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0,{cpu})
meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
            affinity=cpu,compiler=subprocess.getoutput('g++ -dumpfullversion'),
            revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version)
(root/'meta.json').write_text(json.dumps(meta,indent=2))
with open('results/r300/tasks.jsonl') as src:
    rows = list(map(json.loads,src))
with (root/'runs.jsonl').open('x') as dst:
    for i in range(24):
        start = (i//8)*128+12*(1+i%8)
        group = rows[start:start+12]
        data = ' '.join(str(v) for r in group for pair in r['trace'] for v in pair).encode()
        order = ('QPC','PCQ','CQP','PQC','CPQ','QCP')[i%6]
        rec = dict(order=order,keys=[r['key'] for r in group])
        results = []
        for mode in order:
            proc = subprocess.run([sys.argv[2],mode],input=data,capture_output=True,check=True)
            peak,setup,*times = map(int,proc.stderr.split())
            assert len(times)==12 and min(times)>0
            rec[mode] = dict(peak_KiB=peak,setup_ns=setup,scan_ns=times)
            results.append(proc.stdout)
            used = resource.getrusage(resource.RUSAGE_CHILDREN)
            assert used.ru_utime+used.ru_stime<600
        assert len(results[0])==147456 and results[0]==results[1]==results[2]==Path(f"results/r304/{i:02}.bin").read_bytes()
        print(json.dumps(rec),file=dst,flush=True)
