"""Fresh-process width benchmark. One bit per possible five-slot voting rule."""
from itertools import combinations
from pathlib import Path
import random
import resource
import sys
from time import perf_counter_ns as now
import numpy as np
from r665 import save


def tasks(d,seed):
    rng = random.Random(seed*100+d)
    for _ in range(128):
        mask = sum(1<<i for i in rng.sample(range(d),5))
        ids = rng.sample(range(1<<d),32)
        yield mask,ids,[int((x&mask).bit_count()>=3) for x in ids]


def packed(row):
    return int.from_bytes(np.packbits(row,bitorder='little'),'little')


def vote(x,slots):
    one = two = three = 0
    while x:
        bit = x&-x
        col = slots[bit.bit_length()-1]
        three |= two&col
        two |= one&col
        one |= col
        x ^= bit
    return three


def compile_rules(d,method):
    domain = 1<<d
    rules = np.array(sorted(sum(1<<i for i in c) for c in combinations(range(d),5)),np.uint16)
    n = len(rules)
    assert domain*n <= 2**31
    if method=='factored':
        slots = [packed((rules&(1<<i))!=0) for i in range(d)]
        logical = d*((n+7)//8)
    else:
        counts = np.array([i.bit_count() for i in range(domain)],np.uint8)
        if method=='lazy':
            logical = counts.nbytes
        else:
            table = np.empty((domain,n),bool) if method=='scan' else []
            for i in range(0,domain,256):
                inputs = np.arange(i,i+256,dtype=np.uint16)
                rows = counts[inputs[:,None]&rules]>=3
                if method=='scan':
                    table[i:i+256] = rows
                else:
                    table.extend(map(packed,rows))
            logical = domain*(n if method=='scan' else (n+7)//8)

    def select(ids,labels):
        if method in ('scan','lazy'):
            x = np.asarray(ids,np.uint16)
            truth = table[x] if method=='scan' else counts[x[:,None]&rules]>=3
            ok = (truth==np.asarray(labels,bool)[:,None]).all(0)
            idx = int(ok.argmax())
            if not ok[idx]:
                raise ValueError('inconsistent')
        else:
            alive = (1<<n)-1
            for x,y in zip(ids,labels,strict=True):
                hit = table[x] if method=='packed' else vote(x,slots)
                alive &= hit if y else ~hit
            if not alive:
                raise ValueError('inconsistent')
            idx = (alive&-alive).bit_length()-1
        mask = int(rules[idx])
        assert mask.bit_count()==5 and mask<domain
        return mask
    return select,logical+rules.nbytes


def run(d,method,seed):
    examples = list(tasks(d,seed))
    start = now()
    select,size = compile_rules(d,method)
    cold = now()-start
    select(*examples[0][1:])
    rows = []
    for mask,ids,y in examples:
        start = now()
        pick = select(ids,y)
        rows.append([pick,now()-start])
    return dict(d=d,method=method,seed=seed,logical=size,cold=cold,rows=rows,
                peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__=='__main__':
    root,d,method,seed = sys.argv[1:]
    save(Path(root)/f'{d}-{method}-{seed}.json',run(int(d),method,int(seed)))
