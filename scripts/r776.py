"""A reusable pair-of-probes index for the last two slots."""
from itertools import combinations
import tracemalloc
from r769 import cuts
from r775 import now, sys, json, Path, Random, prepare, solve, make_suffix, compile_panel


def index_pairs(support):
    pairs = list(combinations(range(126),2))
    contain = [0]*126
    for j,(a,b) in enumerate(pairs):
        contain[a] |= 1<<j
        contain[b] |= 1<<j
    covers = []
    for row in support:
        mask = 0
        for i in row:
            mask |= contain[i]
        covers.append(mask)
    return pairs,covers


def finish_factory(pairs,covers):
    def finish(left,slots,needed):
        assert slots==2
        original = left
        options = (1<<len(pairs))-1
        while left and options:
            bit = left&-left
            options &= covers[bit.bit_length()-1]
            left ^= bit
        if not options:
            return None
        pair = pairs[(options&-options).bit_length()-1]
        # A redundant member could already be in the prefix. Let solve pad.
        for i in pair:
            if not original & ~cuts[i]:
                return [i]
        return list(pair)
    return finish


def size(obj,seen):
    if id(obj) in seen:
        return 0
    seen.add(id(obj))
    return sys.getsizeof(obj)+(sum(size(v,seen) for v in obj) if isinstance(obj,(list,tuple)) else 0)


def run(root):
    support = prepare()
    start = now()
    one = make_suffix(support)
    mid = now()
    pairs,covers = index_pairs(support)
    two = finish_factory(pairs,covers)
    end = now()
    resources = dict(one_ns=mid-start,index_ns=end-mid,bytes=size((pairs,covers),set()))
    tracemalloc.start()
    copy = index_pairs(support)
    resources['current_peak'] = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert copy==(pairs,covers)
    del copy
    with (root/'setup.json').open('x') as f:
        print(json.dumps(resources),file=f)
    suffixes = [None,(1,one),(2,one),(2,two)]
    rng = Random(776)
    with (root/'runs.jsonl').open('x') as f:
        for line in Path('results/r775/runs.jsonl').read_text().splitlines():
            r = json.loads(line)
            ids = r['ids']
            rows = {}
            for rep in range(5):
                order = list(range(4))
                rng.shuffle(order)
                for k in order:
                    start = now()
                    panel = solve(ids,support,True,suffix=suffixes[k])
                    table = compile_panel(ids,panel)
                    dt = now()-start
                    assert (table is not None)==(r['rows']['0']['table'] is not None)
                    rec = rows.setdefault(k,dict(panel=panel,ns=[]))
                    rec['ns'].append(dt)
            print(json.dumps(dict(ids=ids,rows=rows)),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
