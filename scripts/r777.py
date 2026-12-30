"""Fresh end-to-end builds and setup costs, with offset-coded pairs."""
from bisect import bisect_right
import gc
import resource
import subprocess
import tracemalloc
from r776 import index_pairs, finish_factory
from r775 import (Path, sys, json, now, Random, prepare, history, signature, sample,
                  solve, compile_panel, make_suffix)
from r769 import cuts, static_ns

modes = ['rare','one','indexed','compact','ordered']


def prior():
    seen = history()
    for line in Path('results/r775/runs.jsonl').read_text().splitlines():
        seen.add(signature(json.loads(line)['ids']))
    assert len(seen)==16436
    return seen


def offsets():
    return tuple(a*(251-a)//2 for a in range(126))


def decode(starts,k):
    i = bisect_right(starts,k)-1
    return i,i+1+k-starts[i]


def compact_index(support):
    starts = offsets()
    contain = [0]*126
    for a in range(125):
        contain[a] |= ((1<<(125-a))-1)<<starts[a]
        for b in range(a+1,126):
            contain[b] |= 1<<(starts[a]+b-a-1)
    covers = []
    for row in support:
        mask = 0
        for i in row:
            mask |= contain[i]
        covers.append(mask)
    return starts,covers


def compact_factory(starts,covers,ordered):
    def finish(left,slots,needed):
        assert slots==2
        original = left
        options = (1<<starts[-1])-1
        if ordered:
            for j in needed:
                if left>>j&1:
                    options &= covers[j]
                    if not options:
                        return None
        else:
            while left and options:
                bit = left&-left
                options &= covers[bit.bit_length()-1]
                left ^= bit
            if not options:
                return None
        pair = decode(starts,(options&-options).bit_length()-1)
        for i in pair:
            if not original & ~cuts[i]:
                return [i]
        return list(pair)
    return finish


def setup(name,support):
    if name=='rare':
        return None
    if name=='one':
        return 1,make_suffix(support)
    if name=='indexed':
        return 2,finish_factory(*index_pairs(support))
    return 2,compact_factory(*compact_index(support),name=='ordered')


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def memory(name):
    support = prepare()
    gc.collect()
    before = rss()
    tracemalloc.start()
    suffix = setup(name,support)
    gc.collect()
    retained,peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert (suffix is None)==(name=='rare')
    return dict(retained=retained,peak=peak,rss_before_kib=before,rss_after_kib=rss())


def benchmark(root):
    rng = Random(777)
    times = {m:[] for m in modes+['support']}
    for _ in range(11):
        start = now()
        support = prepare()
        times['support'].append(now()-start)
        suffix = {}
        for m in rng.sample(modes,len(modes)):
            start = now()
            suffix[m] = setup(m,support)
            times[m].append(now()-start)
        del suffix,support
    mem = {m:[json.loads(subprocess.check_output([sys.executable,__file__,'--memory',m]))
              for _ in range(3)] for m in modes}
    with (root/'setup.json').open('x') as f:
        print(json.dumps(dict(static_ns=static_ns,times=times,memory=mem)),file=f)
    support = prepare()
    suffix = {m:setup(m,support) for m in modes}
    seen = prior()
    with (root/'runs.jsonl').open('x') as f:
        for size in (8,10):
            for seed in range(7771,7776):
                rng = Random(10000*size+seed)
                for ids in sample(rng,size,100,seen):
                    rows = {}
                    for _ in range(5):
                        for m in rng.sample(modes,len(modes)):
                            start = now()
                            panel = solve(ids,support,True,suffix=suffix[m])
                            built = now()
                            table = compile_panel(ids,panel)
                            end = now()
                            assert (panel is None)==(table is None)
                            row = rows.setdefault(m,dict(panel=panel,ns=[]))
                            assert panel==row['panel']
                            row['ns'].append([built-start,end-built])
                    print(json.dumps(dict(ids=ids,seed=seed,rows=rows)),file=f)


if __name__=='__main__':
    if sys.argv[1]=='--memory':
        print(json.dumps(memory(sys.argv[2])))
    else:
        benchmark(Path(sys.argv[1]))
