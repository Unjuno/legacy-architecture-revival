"""Separate native processes for cold scans at fixed trace length."""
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
with open('results/r300/tasks.jsonl') as src,(root/'runs.jsonl').open('x') as dst:
    for i,r in enumerate(map(json.loads,src)):
        if i%128>=12:
            continue
        trace = ' '.join(str(v) for pair in r['trace'] for v in pair).encode()
        order = '5R' if i%2 else 'R5'
        if not i%128:
            order += '46'
        for mode in order:
            result = subprocess.run([sys.argv[2],mode],input=trace,capture_output=True,check=True)
            setup,scan,peak,graphs,languages = map(int,result.stderr.split())
            entry = dict(key=r['key'],mode=mode,setup_ns=setup,scan_ns=scan,peak_KiB=peak,
                         graphs=graphs,languages=languages,rows=result.stdout.hex())
            print(json.dumps(entry),file=dst,flush=True)
            used = resource.getrusage(resource.RUSAGE_CHILDREN)
            assert used.ru_utime+used.ru_stime<600
