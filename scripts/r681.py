"""Active voting reconstruction under a fixed erroneous assignment."""
from itertools import combinations
from pathlib import Path
import sys
from r680 import recover
from r665 import save

FULL = 65535


def repeat(raw):
    def ask(x):
        a = raw(x)
        return a if a==raw(x) else raw(x)
    return recover(ask)


def witness(a,b,avoid):
    for triple in combinations([i for i in range(16) if a>>i&1],3):
        x = sum(1<<i for i in triple)
        if x not in avoid and x&b!=x:
            return x
    raise AssertionError('no witness')


def complement(raw):
    known = {}
    class Conflict(Exception):
        pass

    def ask(x):
        if x not in known:
            y = FULL^x
            a,b = raw(x),raw(y)
            if a==b:
                raise Conflict(x)
            known[x],known[y] = a,b
        return known[x]
    try:
        return recover(ask)
    except Conflict as error:
        x, = error.args
    y = FULL^x

    def trusted(i):
        if i not in known:
            known[i] = raw(i)
            known[FULL^i] = not known[i]
        return known[i]

    answers = []
    for bit in (False,True):
        known[x],known[y] = bit,not bit
        answers.append(recover(trusted))
    a,b = answers
    if a==b:
        return a
    return a if trusted(witness(a,b,{x,y})) else b


def trial(policy,m,bad):
    trace = []
    def raw(x):
        trace.append(x)
        return ((m&x).bit_count()>=3) != (x in bad)
    output = policy(raw)
    return [output,len(trace),int(bool(bad.intersection(trace)))],trace


def census(m):
    controls = (repeat,complement)
    clean = [trial(p,m,set()) for p in controls]
    assert all(record[0]==m for record,_ in clean)
    locations = sorted(set().union(*(trace for _,trace in clean)))
    pairs = sorted({min(x,FULL^x) for x in locations})
    return dict(mask=m,clean=[r for r,_ in clean],
                single=[[x,*[trial(p,m,{x})[0] for p in controls]] for x in locations],
                paired=[[x,trial(complement,m,{x,FULL^x})[0]] for x in pairs])


if __name__=='__main__':
    save(Path(sys.argv[1]),[census(m) for m in range(65536) if m.bit_count()==5])
