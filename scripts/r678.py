"""Recover a strict five-vote majority from chosen membership queries."""
from pathlib import Path
import sys
from time import perf_counter_ns as now
from r665 import save


def recover(d,ask):
    low, high = 0,d
    while high-low>1:
        mid = (low+high)//2
        if ask((1<<mid)-1):
            high = mid
        else:
            low = mid
    a,b = (1<<low)-1,(1<<high)-1
    answer = a^b
    for left,side in [(True,range(low)),(False,range(high,d))]:
        remaining = list(side)
        for _ in range(2):
            group = remaining
            while len(group)>1:
                half = len(group)//2
                test = sum(1<<i for i in group[:half])
                hit = not ask(b^test) if left else ask(a|test)
                group = group[:half] if hit else group[half:]
            pos, = group
            answer |= 1<<pos
            remaining.remove(pos)
    return answer


def trial(d,m):
    log = {}
    def ask(x):
        if x not in log:
            log[x] = int((x&m).bit_count()>=3)
        return log[x]
    start = now()
    output = recover(d,ask)
    return dict(mask=m,output=output,ns=now()-start,queries=list(map(list,log.items())))


if __name__=='__main__':
    root = Path(sys.argv[1])
    for d in (10,12,14,16):
        save(root/f'{d}.json',[trial(d,m) for m in range(1<<d) if m.bit_count()==5])
