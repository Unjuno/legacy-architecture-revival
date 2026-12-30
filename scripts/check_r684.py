"""Verify heap layout, every timed query transcript and setup crossover."""
import json
from pathlib import Path
import random
from statistics import median
import struct
import sys
from r665 import save
from r684 import BANK


def read(path):
    return json.loads(path.read_text())


def verify(root,s):
    data = (root/f'{s}.heap').read_bytes()
    assert len(data)==524288
    words = struct.unpack('<262144H',data)
    source = list(struct.iter_unpack('<HII',(BANK/f'{s}.bin').read_bytes()))
    pending = [(0,1)]
    visited = set()
    while pending:
        i,j = pending.pop()
        assert i not in visited
        visited.add(i)
        x,l,r = source[i]
        assert words[j]==x
        if x.bit_count()==8:
            pending.extend([(l,j*2),(r,j*2+1)])
        else:
            assert x.bit_count()==5 and l==r==4294967295
    assert len(visited)==len(source)==sum(bool(v) for v in words)
    heap,pool = [read(root/f'{s}-{name}.json') for name in ('heap','pool')]
    assert read(root/f'{s}.pool')==read(BANK/f'{s}.json')['pool']
    masks = [m for m in range(65536) if m.bit_count()==5]
    random.Random(s+200).shuffle(masks)
    for i,(a,b,m) in enumerate(zip(heap['rows'],pool['rows'],masks,strict=True)):
        assert a[0]==b[0]==m and a[2]==b[2] and len(a[2])<=17
        j = 1
        for k,x in enumerate(a[2]):
            assert words[j]==x
            j = j*2+(((x&m).bit_count()>=3) != (i%2==1 and k==0))
        assert words[j]==m
    costs = read(root/f'{s}.cost')
    def timing(r):
        vals = [v[1] for v in r['rows']]
        return [min(vals),median(vals),max(vals)]
    a,b = timing(heap),timing(pool)
    overhead = sum(costs.values())+heap['setup']-pool['setup']
    return dict(seed=s,heap_ns=a,online_ns=b,speed=b[1]/a[1],
                crossover=max(1,int(overhead//(b[1]-a[1]))+1) if b[1]>a[1] else None,
                rss=[heap['rss'],pool['rss']],size=[heap['size'],pool['size']])


if __name__=='__main__':
    root = Path(sys.argv[1])
    runs = [verify(root,s) for s in range(68201,68204)]
    speeds = [r['speed'] for r in runs]
    report = dict(runs=runs,status='PASS' if min(speeds)>=2 else 'FAIL' if max(speeds)<2 else 'UNCERTAIN')
    save(root/'report.json',report)
    print(report)
