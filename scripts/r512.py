"""Export and check per-size sparse maximum-score dictionaries."""
import json
from pathlib import Path
import struct
import subprocess
import os
import sys
from time import perf_counter_ns as now
from r504 import local

root = Path(sys.argv[1])
root.mkdir()
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
fits = range(50901,50904)
source = Path('results/r511')
tables = [dict((k,r) for k,*r in struct.iter_unpack('<I8H',(source/f'{seed}.table').read_bytes()))
          for seed in fits]
text = ''.join(' '.join(map(str,[k]+[v for t in tables for v in t[k]]))+'\n' for k in tables[0])
start = now()
output = subprocess.check_output([sys.argv[2]],input=text,text=True)
elapsed = now()-start
(root/'live.txt').write_text(output)
first,*lines = output.splitlines()
assert first=='2800472 735918'
live = {k:v for k,*v in (list(map(int,l.split())) for l in lines)}
assert live.keys()==tables[0].keys()


def pack(x):
    k = int(x[0])*2+int(x[1])
    for v in x[2:]:
        k = 8*k+int(v)
    return k


tasks = [json.loads(s) for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
features = [[pack(x) for x in local(list(map(tuple,t['task']['edges'])))] for t in tasks]
results = {}
for j,seed in enumerate(fits):
    start = now()
    columns = []
    for i in range(8):
        pairs = [(k,tables[j][k][i]) for k in live if live[k][8*j+i]]
        ranks = {r:index for index,r in enumerate(sorted(set(r for k,r in pairs)))}
        columns.append(sorted((pack([(k>>b)&15 for b in range(28,-1,-4)]),ranks[r]) for k,r in pairs))
    sizes = list(map(len,columns))
    results[seed] = dict(counts=sizes,bytes=16+4*sum(sizes))
    if max(sizes)>512:
        results[seed]['encodable'] = False
        continue
    blob = struct.pack('<8H',*(sum(sizes[:i+1]) for i in range(8)))
    blob += b''.join(struct.pack('<I',k*512+r) for col in columns for k,r in col)
    results[seed].update(encodable=True,encode_ns=now()-start)
    assert len(blob)==results[seed]['bytes']
    (root/f'{seed}.bin').write_bytes(blob)
    words = list(struct.unpack('<'+str(sum(sizes))+'I',blob[16:]))
    offset = 0
    for i,end in enumerate(struct.unpack('<8H',blob[:16])):
        col = {v>>9:v&511 for v in words[offset:end]}
        assert len(col)==sizes[i]
        for row,keys in zip(tasks,features,strict=True):
            scores = [col.get(k,-1) for k in keys]
            assert max(scores)>=0
            assert scores.index(max(scores))==row['picks'][f'multi{seed}'][i]
        offset = end
report = dict(revision=subprocess.getoutput('git rev-parse HEAD'),census_ns=elapsed,
              cpu=list(os.sched_getaffinity(0)),python=sys.version,
              hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
              MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),
              compiler=subprocess.getoutput('g++ --version | head -1'),results=results,
              status='PASS' if all(v['encodable'] and v['bytes']<=2824 for v in results.values()) else 'FAIL')
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
