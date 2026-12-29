"""Compile R513 levels to a direct-access byte array with a shared bitmap."""
import json
from math import comb
import os
from pathlib import Path
import struct
import subprocess
import sys
from time import perf_counter_ns as now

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
(root/'levels.txt').write_text(output)
levels = {k:v for k,*v in (list(map(int,s.split())) for s in output.splitlines())}
live = {k:v for k,*v in (list(map(int,s.split())) for s in
                         Path('results/r512/live.txt').read_text().splitlines()[1:])}
assert levels.keys()==live.keys()==tables[0].keys()
assert all([int(x>0) for x in levels[k]]==live[k] for k in levels)


def address(key):
    gap,rel,a,b,c,d,e,f = [(key>>j)&15 for j in range(28,-1,-4)]
    if rel:
        assert c==a-b and f==d-e and gap==c+f
        assert max(b,e,c-2,f-2)<6 and min(c,f)>=2
        return 924+((b*6+e)*6+c-2)*6+f-2
    # Put the larger exclusive predecessor set first. Gap determines
    # whether its exclusive successor set is also the larger one.
    if gap!=abs(c-f):
        assert gap==c+f
        f = -f
    parts = [b,e,(a-b+c)//2,(a-b-c)//2,(d-e+f)//2,(d-e-f)//2]
    assert min(parts)>=0 and sum(parts)<=6
    return sum(comb(sum(parts[:j+1])+j,j+1) for j in range(6))


ids = {address(k):v for k,v in levels.items()}
assert len(ids)==693
results = {}
for j,seed in enumerate(fits):
    start = now()
    masks = bytearray()
    offsets = bytearray()
    directory = bytearray()
    packed = 0
    n = 0
    for block in range(35):
        prefix = len(masks)
        bitmap = 0
        for i in range(64):
            v = ids.get(64*block+i)
            if not v:
                continue
            col = v[8*j:8*j+8]
            if not any(col):
                continue
            bitmap |= 1<<i
            if len(masks)%16==0:
                offsets.extend(struct.pack('<H',n))
            masks.append(sum(1<<a for a,w in enumerate(col) if w))
            for w in col:
                if w:
                    assert 1<=w<=128
                    packed |= (w-1)<<(7*n)
                    n+=1
        directory.extend(struct.pack('<HQ',prefix,bitmap))
    blob = (struct.pack('<H',len(masks))+directory+masks+offsets+
            packed.to_bytes((7*n+7)//8,'little')+b'\0')
    results[seed] = dict(ns=now()-start,bytes=len(blob),shared_keys=len(masks),
                         checkpoints=len(offsets),values=n)
    (root/f'{seed}.bin').write_bytes(blob)
report = dict(revision=subprocess.getoutput('git rev-parse HEAD'),census_ns=elapsed,
              cpu=list(os.sched_getaffinity(0)),python=sys.version,
              hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
              MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),
              compiler=subprocess.getoutput('g++ --version | head -1'),results=results)
(root/'meta.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
