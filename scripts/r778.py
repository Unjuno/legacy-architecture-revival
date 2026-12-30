"""Compare doing the last three steps as a lazy exact cover."""
from r777 import (gc, prepare, setup, cuts, solve, compile_panel, modes, sys, json,
                  Path, Random, now, subprocess)


def shortcut(finish,support,dedup):
    def complete(left,slots,needed):
        assert slots==3
        pivot = next(p for p in needed if left>>p&1)
        seen = set() if dedup else None
        for i in support[pivot]:
            residual = left & ~cuts[i]
            if not residual:
                return [i]
            if dedup:
                if residual in seen:
                    continue
                seen.add(residual)
            pair = finish(residual,2,needed)
            if pair is not None:
                return [i]+pair
        return None
    return complete


def current():
    for line in Path('/proc/self/smaps_rollup').read_text().splitlines():
        if line.startswith('Rss:'):
            return int(line.split()[1])
    raise RuntimeError('RSS unavailable')


def process(name):
    support = prepare()
    current()
    gc.collect()
    before = current()
    idx = setup(name,support)
    gc.collect()
    after = current()
    assert (idx is None)==(name=='rare')
    return [before,after]


def run(root):
    ram = {m:[json.loads(subprocess.check_output([sys.executable,__file__,'--rss',m]))
              for _ in range(3)] for m in modes}
    with (root/'rss_kib.json').open('x') as f:
        print(json.dumps(ram),file=f)
    support = prepare()
    base = setup('compact',support)
    arms = [base]+[(3,shortcut(base[1],support,flag)) for flag in (False,True)]
    rng = Random(778)
    with (root/'runs.jsonl').open('x') as f:
        for line in Path('results/r777/runs.jsonl').read_text().splitlines():
            ref = json.loads(line)
            ids = ref['ids']
            rows = {}
            for rep in range(5):
                for k in rng.sample(range(3),3):
                    start = now()
                    panel = solve(ids,support,True,suffix=arms[k])
                    table = compile_panel(ids,panel)
                    dt = now()-start
                    assert (table is not None)==(ref['rows']['indexed']['panel'] is not None)
                    rec = rows.setdefault(k,dict(panel=panel,ns=[]))
                    assert panel==rec['panel']
                    rec['ns'].append(dt)
            print(json.dumps(dict(ids=ids,rows=rows)),file=f)


if __name__=='__main__':
    if sys.argv[1]=='--rss':
        print(json.dumps(process(sys.argv[2])))
    else:
        run(Path(sys.argv[1]))
