"""Find complete two-batch triple identification witnesses."""
from functools import lru_cache
import random
from r744 import BAGS, KEYS, Counter, compile_triple, Path, sys, save

MASKS = [sum(1<<i for i,key in enumerate(KEYS) if Counter(key)<=Counter(b)) for b in BAGS]
FULL = (1<<35)-1


def split(cells,mask):
    return tuple(p for c in cells for p in (c&~mask,c&mask) if p)


@lru_cache(None)
def separate(cell,budget=4):
    unique = {}
    for i,m in enumerate(MASKS):
        v = min(cell&m,cell&~m)
        if v:
            unique.setdefault(v,i)
    probes = sorted(unique,key=lambda v:abs(2*v.bit_count()-cell.bit_count()))

    def search(cells,depth,start):
        if len(cells)==cell.bit_count():
            return [0]*depth
        if max(c.bit_count() for c in cells)>2**depth:
            return None
        for j in range(start,len(probes)):
            nxt = split(cells,probes[j])
            if len(nxt)>len(cells):
                rest = search(nxt,depth-1,j+1)
                if rest is not None:
                    return [unique[probes[j]]]+rest
        return None
    return search((cell,),budget,0)


def run():
    rng = random.Random(74501)
    starts = {}
    for _ in range(20000):
        first = rng.sample(range(126),4)
        cells = (FULL,)
        for i in first:
            cells = split(cells,MASKS[i])
        starts.setdefault(tuple(sorted(cells)),first)
    ranked = sorted(starts,key=lambda cs:(max(c.bit_count() for c in cs),-len(cs)))
    for trial,cells in enumerate(ranked[:300],1):
        if any(separate(c) is None for c in sorted(cells,key=int.bit_count,reverse=True)):
            continue
        first = starts[cells]
        second,codes = {},[]
        for k in range(35):
            rule = compile_triple(k)
            def answers(ids):
                return ''.join(str(int(bool(rule(BAGS[i])))) for i in ids)
            bits = answers(first)
            choice = separate(next(c for c in cells if (c>>k)&1))
            assert second.setdefault(bits,choice)==choice
            codes.append(bits+answers(choice))
        assert len(set(codes))==35
        return dict(status='PASS',trial=trial,first=first,second=second,codes=codes)
    return dict(status='UNCERTAIN',searched=min(len(starts),300))


if __name__=='__main__':
    report = run()
    print(report['status'],report.get('trial'),report.get('first'))
    save(Path(sys.argv[1])/'report.json',report)
