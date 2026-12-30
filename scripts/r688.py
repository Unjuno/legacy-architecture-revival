"""Capacity obstruction search with permutations within history cells."""
from itertools import product
from pathlib import Path
import sys
from r665 import save

RULES = [m for m in range(16384) if m.bit_count()==5]
ALL = (1<<len(RULES))-1


def bank():
    # Bit-parallel strict majority for all 2002 rules.
    slots = [sum(1<<j for j,m in enumerate(RULES) if m>>i&1) for i in range(14)]
    for x in range(8192):
        one = two = three = 0
        for i,col in enumerate(slots):
            if x>>i&1:
                three |= two&col
                two |= one&col
                one |= col
        yield three


def split(a,b,q,t):
    return [(q*(a&s).bit_count()+((b&s)|(a&~s)).bit_count(),a&s,(b&s)|(a&~s),v)
            for v,s in enumerate((~t,t))]


def search():
    hits = list(bank())
    proof = {}
    def feasible(a,b,path):
        q = 15-len(path)
        if q==10:
            return True
        if len(proof)>=20000:
            raise RuntimeError('prefix cap')
        history = [x for x,_ in path]
        cells = {}
        for i in range(14):
            key = tuple(x>>i&1 for x in history)
            cells.setdefault(key,[0]).append(1<<i)
        choices = [[sum(bits[:n]) for n in range(1,len(bits)+1)] for bits in cells.values()]
        candidates = []
        for x in sorted({min(sum(p),16383^sum(p)) for p in product(*choices)}-set(history)):
            children = sorted(split(a,b,q,hits[x]),reverse=True)
            if children[0][0]<=1<<(q-1):
                candidates.append((children[0][0],x,children))
        record = dict(path=list(map(list,path)),choices=len(candidates),blocked=[])
        proof[str(path)] = record
        for _,x,children in sorted(candidates):
            for _,aa,bb,v in children:
                if not feasible(aa,bb,path+[(x,v)]):
                    record['blocked'].append([x,v])
                    break
            else:
                return True
        return False
    _,a,b,_ = split(ALL,0,15,hits[127])[0]
    try:
        status = 'UNCERTAIN' if feasible(a,b,[(127,0)]) else 'OBSTRUCTION'
    except RuntimeError:
        status = 'CAPPED'
    return dict(status=status,records=list(proof.values()))


if __name__=='__main__':
    result = search()
    print(result['status'],len(result['records']))
    save(Path(sys.argv[1]),result)
