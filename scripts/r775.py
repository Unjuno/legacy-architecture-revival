"""Replace suffix recursion with exact probe-set intersections."""
from r774 import (now, prior, signature, prepare, sample, solve, compile_panel,
                  Path, sys, json, Random)
from r769 import cuts


def history():
    seen = prior()
    for path in Path('results/r774').glob('*_*.json'):
        block = json.loads(path.read_text())
        seen.update(signature(ids) for ids in block['rejected'])
        seen.update(signature(t['ids']) for t in block['tasks'])
    assert len(seen)==15836
    return seen


def make_suffix(support):
    bits = [sum(1<<i for i in row) for row in support]

    def last(left):
        candidates = (1<<126)-1
        while left and candidates:
            bit = left & -left
            candidates &= bits[bit.bit_length()-1]
            left ^= bit
        return (candidates&-candidates).bit_length()-1

    def finish(left,slots,needed):
        if slots==1:
            i = last(left)
            return None if i<0 else [i]
        p = next(p for p in needed if left>>p&1)
        for i in support[p]:
            rest = left & ~cuts[i]
            if not rest:
                return [i]
            j = last(rest)
            if j>=0:
                return [i,j]
        return None
    return finish


def run(path):
    seen = history()
    t = now()
    support = prepare()
    t1 = now()
    finish = make_suffix(support)
    setup = [t1-t,now()-t1]
    with path.open('x') as f:
        for size in (8,10):
            for seed in range(7751,7754):
                rng = Random(seed+size*10000)
                for ids in sample(rng,size,100,seen):
                    rows = {}
                    for rep in range(5):
                        modes = [0,1,2]
                        rng.shuffle(modes)
                        for k in modes:
                            suffix = (k,finish) if k else None
                            start = now()
                            panel = solve(ids,support,True,suffix=suffix)
                            mid = now()
                            table = compile_panel(ids,panel)
                            end = now()
                            assert (panel is None)==(table is None)
                            rec = rows.setdefault(k,dict(panel=panel,table=table,ns=[]))
                            assert rec['panel']==panel
                            rec['ns'].append([mid-start,end-mid])
                    print(json.dumps(dict(ids=ids,seed=seed,rows=rows,setup_ns=setup)),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
