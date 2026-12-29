"""Offline two-layer version-space compiler. No oracle labels in the compiler."""
from itertools import combinations
from pathlib import Path
import random
import resource
from struct import Struct
import sys
from time import perf_counter_ns as now
from r665 import save

NODE = Struct('<HII')
NONE = (1<<32)-1


def build(seed,root,budget=32,width=128,*,slots=16):
    node = NODE if slots<=16 else Struct("<III")
    start = now()
    rules = [sum(1<<i for i in c) for c in combinations(range(slots),5)]
    pool = random.Random(seed).sample([x for x in range(1<<(slots-1)) if x.bit_count()==slots//2],128)
    if width>128:
        rest = [x for x in range(1<<(slots-1)) if x.bit_count()==slots//2 and x not in set(pool)]
        pool.extend(random.Random(seed+100).sample(rest,width-128))
    hits = [sum(1<<j for j,m in enumerate(rules) if (m&x).bit_count()>=3) for x in pool]
    table = bytearray()
    failures = []

    def emit(a,b,left,q):
        union = a|b
        if not union:
            return NONE
        offset = len(table)
        if union.bit_count()==1:
            table.extend(node.pack(rules[union.bit_length()-1],NONE,NONE))
            return offset//node.size
        na,nb = a.bit_count(),b.bit_count()
        total = (q+1)*na+nb
        best = total
        chosen = None
        if q:
            for i in left:
                t = hits[i]
                pos = (q-1)*(a&t).bit_count()+(b&t).bit_count()+na
                worst = max(pos,total-pos)
                if worst<best:
                    best,chosen = worst,i
                    if best==(total+1)//2:
                        break
        if chosen is None:
            failures.append([q,na,nb])
            return NONE
        table.extend(bytes(node.size))
        t = hits[chosen]
        rest = tuple(i for i in left if i!=chosen)
        no = emit(a&~t,(b&~t)|(a&t),rest,q-1)
        yes = emit(a&t,(b&t)|(a&~t),rest,q-1)
        node.pack_into(table,offset,pool[chosen],no,yes)
        return offset//node.size

    entry = emit((1<<len(rules))-1,0,tuple(range(len(pool))),budget)
    elapsed = now()-start
    with (root/f'{seed}.bin').open('xb') as f:
        f.write(table)
    save(root/f'{seed}.json',dict(seed=seed,entry=entry,pool=pool,failures=failures,
        ns=elapsed,size=len(table),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
    print(seed,len(table),len(failures),elapsed)


if __name__=='__main__':
    build(int(sys.argv[1]),Path(sys.argv[2]),*map(int,sys.argv[3:]))
