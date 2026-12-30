"""Partial query compilation and exact online continuation for R685."""
from pathlib import Path
from itertools import combinations
from time import perf_counter_ns as now
import json
import random
import resource
import struct
import sys
from r665 import save

ROOT = Path('results')


def read(p):
    return json.loads(p.read_text())


def prepare(pool):
    rules = [sum(1<<i for i in c) for c in combinations(range(20),5)]
    hits = []
    for x in pool:
        data = bytearray(len(rules)//8)
        for i,m in enumerate(rules):
            if (x&m).bit_count()>=3:
                data[i//8] |= 1<<(i%8)
        hits.append(int.from_bytes(data,'little'))
    return rules,hits


def split(a,b,q,hits,used):
    n = a.bit_count()
    total = (q+1)*n+b.bit_count()
    best = total
    choice = None
    for i,t in enumerate(hits):
        if i in used:
            continue
        pos = (q-1)*(a&t).bit_count()+(b&t).bit_count()+n
        cost = max(pos,total-pos)
        if cost<best:
            best,choice = cost,i
            if best==(total+1)//2:
                break
    assert choice is not None
    return choice


def compile_prefix(depth,hits,initial):
    data = bytearray(1<<depth)
    def emit(j,a,b,q,used):
        if j>=len(data) or (a|b).bit_count()==1:
            return
        i = split(a,b,q,hits,used)
        data[j] = i
        t = hits[i]
        emit(j*2,a&~t,(b&~t)|(a&t),q-1,used|{i})
        emit(j*2+1,a&t,(b&t)|(a&~t),q-1,used|{i})
    emit(1,initial,0,19,set())
    return bytes(data)


def hybrid(pool,depth,lazy=False):
    start = now()
    rules,hits = prepare(pool)
    initial = (1<<len(rules))-1
    mid = now()
    prefix = bytearray([255])*(1<<depth) if lazy else compile_prefix(depth,hits,initial)
    end = now()
    def solve(ask):
        a,b,j,used = initial,0,1,set()
        for q in range(19,0,-1):
            if (a|b).bit_count()==1:
                break
            i = prefix[j] if j<len(prefix) else split(a,b,q,hits,used)
            if i==255:
                i = split(a,b,q,hits,used)
                prefix[j] = i
            used.add(i)
            bit = ask(pool[i])
            j = 2*j+bit
            t = hits[i] if bit else ~hits[i]
            a,b = a&t,(b&t)|(a&~t)
        assert (a|b).bit_count()==1
        return rules[(a|b).bit_length()-1]
    size = 512+len(rules)*20+len(prefix)
    return solve,prefix,size,[mid-start,end-mid]


def dag_solver(data):
    pool = struct.unpack_from('<128I',data)
    def solve(ask):
        node = (len(data)-512)//7-1
        while node<1<<23:
            pos = 512+node*7
            offset = pos+1+3*ask(pool[data[pos]])
            node = int.from_bytes(data[offset:offset+3],'little')
        return node^(1<<23)
    return solve


def run(root,seed,arm):
    key = f'20-19-{seed}'
    rng = random.Random(seed+700)
    tasks = rng.sample([m for m in range(1<<20) if m.bit_count()==5],256)
    start = now()
    if arm=='dag':
        data = (root/f'{seed}.dag').read_bytes()
        solve = dag_solver(data)
        load = now()-start
        size = len(data)
        costs = [read(ROOT/'r685'/f'{key}.json')['ns'],read(ROOT/'r686'/f'{key}.json')['ns'][1]]
    else:
        pool = read(ROOT/'r685'/f'{key}.json')['pool']
        load = now()-start
        solve,prefix,size,costs = hybrid(pool,int(arm))
        with (root/f'{seed}-{arm}.prefix').open('xb') as f:
            f.write(prefix)
    rows = []
    for j,m in enumerate([tasks[0]]+tasks):
        flip = (0,1,5,10)[(j-1)%4]
        trace = []
        def ask(x):
            trace.append(x)
            return ((x&m).bit_count()>=3)!=(len(trace)==flip)
        t = now()
        p = solve(ask)
        assert p==m and len(trace)<=19
        elapsed = now()-t
        if j:
            rows.append([p,elapsed,trace])
    save(root/f'{seed}-{arm}.json',dict(size=size,load=load,costs=costs,rows=rows,
            peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))


if __name__=='__main__':
    run(Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
