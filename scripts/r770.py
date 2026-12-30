"""Exact distinguishing panel via constrained set cover."""
from r769 import (now, pairs, cuts, masks, index, Path, sys, json, Random,
                  compile_panel, all_ids, greedy)
from itertools import combinations
from statistics import median


def prepare():
    return [tuple(i for i,c in enumerate(cuts) if c>>p&1) for p in range(len(pairs))]


def solve(ids, support, rare, *, first_only=False, suffix=None):
    needed = sorted([index[p] for p in combinations(ids,2)],key=lambda p:len(support[p]))
    unresolved = sum(1<<p for p in needed)
    initial = sum(1<<i for i in ids)

    def search(left, cells, slots):
        if not left:
            return []
        if slots==0:
            return None
        if suffix is not None and slots <= suffix[0]:
            return suffix[1](left,slots,needed)
        limit = 1<<(slots-1)
        pool = support[next(p for p in needed if left>>p&1)] if rare else all_ids
        choices = {}
        for i in pool:
            gain = cuts[i]&left
            if gain and gain not in choices:
                choices[gain] = i
        for gain in sorted(choices,key=int.bit_count,reverse=True):
            if gain.bit_count()*slots < left.bit_count() and not rare:
                break
            i = choices[gain]
            m = masks[i]
            parts = []
            for cell in cells:
                u = cell&m
                v = cell^u
                if u.bit_count()>limit or v.bit_count()>limit:
                    break
                if u.bit_count()>1:
                    parts.append(u)
                if v.bit_count()>1:
                    parts.append(v)
            else:
                rest = search(left^gain,parts,slots-1)
                if rest is not None:
                    return [i]+rest
                if first_only:
                    break
        return None

    ans = search(unresolved,[initial],4)
    return None if ans is None else (ans+[i for i in all_ids if i not in ans])[:4]


if __name__=='__main__':
    start = now()
    support = prepare()
    prep = now()-start
    with Path(sys.argv[1]).open('x') as f:
        for seed in range(7691,7694):
            for j,line in enumerate(Path(f'results/r769/test{seed}.jsonl').read_text().splitlines()):
                row = json.loads(line)
                ids = row['ids']
                out = dict(seed=seed,j=j,index_ns=prep)
                for rep in range(3):
                    order = ['original','capacity','rare']
                    Random(seed*1000+j*3+rep).shuffle(order)
                    for name in order:
                        start = now()
                        panel = (greedy(ids,all_ids,True) if name=='original'
                                 else solve(ids,support,name=='rare'))
                        table = compile_panel(ids,panel)
                        dt = now()-start
                        assert (table is not None)==row['rows']['exact']['first']
                        rec = out.setdefault(name,dict(panel=panel,ns=[]))
                        rec['ns'].append(dt)
                print(json.dumps(out),file=f,flush=True)
