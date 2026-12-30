"""Paired confirmation on previously unused vocabulary orbits."""
from r769 import (maps, json, Path, sys, Random, build, fit, data, static_ns, now)
from r770 import prepare, solve


def prior():
    seen = set()
    for seed in range(7691,7694):
        tr = json.loads(Path(f'results/r769/train{seed}.json').read_text())
        tasks = tr['ids']+[json.loads(s)['ids'] for s in
                           Path(f'results/r769/test{seed}.jsonl').read_text().splitlines()]
        for ids in tasks:
            seen.add(min(tuple(sorted(p[i] for i in ids)) for p in maps))
    assert len(seen)==1836
    return seen


def run(path):
    seen = prior()
    start = now()
    support = prepare()
    index_ns = now()-start

    def rare(ids):
        return solve(ids,support,True)

    with path.open('x') as f:
        for seed in range(7691,7694):
            tr = json.loads(Path(f'results/r769/train{seed}.json').read_text())
            weights,labels,_ = fit(tr['ids'])
            assert labels == tr['labels']
            for j,ids in enumerate(data(seed+10010,100,seen)):
                rows = {}
                for rep in range(3):
                    order = ['exact','rare','assist','direct','full']
                    Random(seed*1000+j*3+rep).shuffle(order)
                    for name in order:
                        r = build(ids,name,0,weights,rare)
                        if rep==0:
                            rows[name] = r
                            r['ns'] = [r['ns']]
                        else:
                            assert rows[name]['table']==r['table']
                            rows[name]['ns'].append(r['ns'])
                assert len({r['panel'] is None for r in rows.values()})==1
                print(json.dumps(dict(ids=ids,seed=seed,j=j,rows=rows,
                                      index_ns=index_ns,static_ns=static_ns)),file=f)
    assert len(seen)==2136


if __name__=='__main__':
    run(Path(sys.argv[1]))
