"""Compile all pairwise word comparisons into order masks."""
import sys
from pathlib import Path
from r564 import orders,run


def table():
    scores = [[sum((x>>i&1)<<(5-j) for j,i in enumerate(o)) for o in orders] for x in range(64)]
    return [[sum(1<<k for k,(a,b) in enumerate(zip(u,v)) if a>b) for v in scores] for u in scores]


def winners(g,masks):
    y = [None]*90
    for x in g:
        live = (1<<90)-1
        for v in g:
            if x!=v:
                live &= masks[x][v]
        while live:
            bit = live&-live
            y[bit.bit_length()-1] = x
            live ^= bit
    return y


def prepare():
    masks = table()
    return lambda g:winners(g,masks)


if __name__=='__main__':
    run(Path(sys.argv[1]),565,prepare)
