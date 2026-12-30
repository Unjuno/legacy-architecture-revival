"""Count residual index calls under crossed capacity and ordering controls."""
from r778 import Path,json,sys,prepare,setup,solve,compile_panel,cuts
from r769 import pairs


def measure(ids,support,finish,capacity,sort):
    calls = 0
    def complete(left,slots,needed):
        nonlocal calls
        assert slots==3
        pivot = next(p for p in needed if left>>p&1)
        options = {}
        for i in support[pivot]:
            options.setdefault(left&~cuts[i],i)
        order = sorted(options,key=int.bit_count) if sort else options
        for residual in order:
            i = options[residual]
            if not residual:
                return [i]
            if capacity:
                # Residual graph is a union of cliques. Degree four implies
                # at least five keys share a code with only two slots left.
                degree = {}
                bits = residual
                while bits:
                    bit = bits&-bits
                    for v in pairs[bit.bit_length()-1]:
                        degree[v] = degree.get(v,0)+1
                    bits ^= bit
                if max(degree.values())>=4:
                    continue
            calls += 1
            pair = finish(residual,2,needed)
            if pair is not None:
                return [i]+pair
        return None
    panel = solve(ids,support,True,suffix=(3,complete))
    return calls,panel


def run(root):
    support = prepare()
    _,finish = setup('compact',support)
    totals = {True:[0]*4,False:[0]*4}
    with (root/'counts.jsonl').open('x') as out:
        for x,y in zip(*(Path(f'results/r{n}/runs.jsonl').read_text().splitlines()
                         for n in (777,778)),strict=True):
            a,b = json.loads(x),json.loads(y)
            ids = a['ids']
            assert ids==b['ids']
            expected = a['rows']['compact']['panel']
            ok = expected is not None
            counts = []
            for k in range(4):
                count,panel = measure(ids,support,finish,k&1,k&2)
                assert (compile_panel(ids,panel) is not None)==ok
                if k==0:
                    assert panel==b['rows']['2']['panel']
                if k==3:
                    assert panel==expected
                totals[ok][k] += count
                counts.append(count)
            if not ok:
                assert counts[:2]==counts[2:]
            print(json.dumps(dict(ids=ids,valid=ok,calls=counts)),file=out)
    a,b,*_ = totals[False]
    report = dict(valid=totals[True],invalid=totals[False],fraction=1-b/a,
                  status='PASS' if 2*b<=a else 'FAIL')
    print(report)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
