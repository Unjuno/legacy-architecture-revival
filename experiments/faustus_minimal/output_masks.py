"""Compile sorted triples into output bitsets for variable graph inputs."""
from itertools import combinations

EDGES = tuple(combinations(range(12),2))
INDEX = {e:i for i,e in enumerate(EDGES)}


def compile_bank(queries):
    cross = [0]*len(EDGES)
    repeated = [0]*12
    for j,(a,b,c) in enumerate(queries):
        bit = 1<<j
        if a!=b:
            cross[INDEX[a,b]] |= bit
        if b!=c:
            cross[INDEX[b,c]] |= bit
        if a==b or b==c:
            repeated[b] |= bit
        else:
            cross[INDEX[a,c]] |= bit
    return cross,repeated


def evaluate(x,q,ks,bank):
    cross,repeated = bank
    degree = [0]*12
    out = 0
    for bit,(u,v),mask in zip(x,EDGES,cross):
        if bit:
            degree[u] += 1
            degree[v] += 1
            out |= mask
    for d,k,mask in zip(degree,ks,repeated):
        if d>=k:
            out |= mask
    return out


def patch_bank(bank,previous,current):
    """Mutate a private bank for trusted same-length ordered triple lists."""
    if len(previous)!=len(current):
        raise ValueError('query count changed')
    cross,repeated = bank
    for j,(old,new) in enumerate(zip(previous,current)):
        if old==new:
            continue
        bit = 1<<j
        # Toggle old memberships off, then new ones on, including overlaps.
        for a,b,c in (old,new):
            if a!=b:
                cross[INDEX[a,b]] ^= bit
            if b!=c:
                cross[INDEX[b,c]] ^= bit
            if a==b or b==c:
                repeated[b] ^= bit
            else:
                cross[INDEX[a,c]] ^= bit
