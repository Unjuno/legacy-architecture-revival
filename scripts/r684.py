"""Compile heap and benchmark it against an online version-space policy."""
from array import array
import json
from pathlib import Path
import random
import resource
import struct
import sys
from time import perf_counter_ns as now
from r665 import save

BANK = Path('results/r683/128')


def convert(root,seed):
    meta = json.loads((BANK/f'{seed}.json').read_text())
    save(root/f'{seed}.pool',meta['pool'])
    start = now()
    data = (BANK/f'{seed}.bin').read_bytes()
    heap = array('H',[0])*(1<<18)
    def put(i,j):
        v,l,r = struct.unpack_from('<HII',data,10*i)
        assert not heap[j]
        heap[j] = v
        if v.bit_count()==8:
            put(l,2*j)
            put(r,2*j+1)
    put(0,1)
    if sys.byteorder!='little':
        heap.byteswap()
    raw = heap.tobytes()
    elapsed = now()-start
    with (root/f'{seed}.heap').open('xb') as f:
        f.write(raw)
    save(root/f'{seed}.cost',dict(convert=elapsed,compile=meta['ns']))


def lookup(path):
    heap = array('H')
    heap.frombytes(path.read_bytes())
    if sys.byteorder!='little':
        heap.byteswap()
    def solve(ask):
        j = 1
        while heap[j].bit_count()==8:
            j = 2*j+ask(heap[j])
        return heap[j]
    return solve


def online(path):
    pool = json.loads(path.read_text())
    rules = [m for m in range(65536) if m.bit_count()==5]
    sets = [(x,sum(1<<i for i,m in enumerate(rules) if (x&m).bit_count()>=3)) for x in pool]
    initial = (1<<len(rules))-1
    def solve(ask):
        a,b = initial,0
        used = set()
        for q in range(17,0,-1):
            if (a|b).bit_count()==1:
                break
            total = (q+1)*a.bit_count()+b.bit_count()
            best = total
            for x,t in sets:
                if x in used:
                    continue
                positive = q*(a&t).bit_count()+(a&~t).bit_count()+(b&t).bit_count()
                cost = max(positive,total-positive)
                if cost<best:
                    best,choice = cost,(x,t)
                    if 2*best-total<=1:
                        break
            x,t = choice
            used.add(x)
            if not ask(x):
                t = ~t
            a,b = a&t,(b&t)|(a&~t)
        assert (a|b).bit_count()==1
        return rules[(a|b).bit_length()-1]
    return solve


def benchmark(root,seed,arm):
    masks = [m for m in range(65536) if m.bit_count()==5]
    random.Random(seed+200).shuffle(masks)
    path = root/f'{seed}.{arm}'
    start = now()
    solve = (lookup if arm=='heap' else online)(path)
    setup = now()-start
    rows = []
    for i in range(-1,len(masks)):
        m = masks[i]
        trace = []
        def ask(x):
            trace.append(x)
            return ((x&m).bit_count()>=3) != (i%2==1 and x==trace[0])
        start = now()
        p = solve(ask)
        assert p.bit_count()==5 and 0<p<65536
        elapsed = now()-start
        assert p==m
        if i>=0:
            rows.append([p,elapsed,trace])
    save(root/f'{seed}-{arm}.json',dict(setup=setup,size=path.stat().st_size,
            rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rows=rows))


if __name__=='__main__':
    root,seed,arm = Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    if arm=='convert':
        convert(root,seed)
    else:
        benchmark(root,seed,arm)
