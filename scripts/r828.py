"""Full session latency, then independent live allocation peak pass."""
import gc
import tracemalloc
from r826 import Path,sys,json,measure,panel,acquire,compile_sources
from r820 import truth

arms = ('list','tuple','bytes')


def cases():
    return panel(82801)


def builder(g,m):
    return compile_sources(g,acquire(),lazy=True,layout=None if m=='list' else m)


def profile(root,source,methods,build):
    with (root/'peaks.jsonl').open('x') as f:
        for i,(key,g,jobs) in enumerate(source()):
            row = dict(key=key)
            expected = [truth(g,o,q) for o,q in jobs]
            j = i%len(methods)
            for m in methods[j:]+methods[:j]:
                gc.collect()
                gc.disable()
                tracemalloc.start()
                try:
                    run = build(g,m)
                    built = tracemalloc.get_traced_memory()[0]
                    out = [run(o,q) for o,q in jobs]
                    row[m] = [built,*tracemalloc.get_traced_memory()]
                    del run
                finally:
                    tracemalloc.stop()
                    gc.enable()
                assert out==expected
            print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    root = Path(sys.argv[1])
    measure(root,cases,arms,builder,828,(16,))
    profile(root,cases,arms,builder)
