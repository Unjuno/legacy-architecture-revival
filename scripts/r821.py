"""Cross-batch materialization against fresh complete and truncated traversal."""
import tracemalloc
from r820 import Path,sys,json,measure,stream,build,acquire,truth
from experiments.faustus_minimal.source_masks import compile_sources

arms = ('eager','lazy','fresh','cached')


def cases():
    return stream(82101)


def builder(g,m):
    if m in ('eager','lazy'):
        return build(g,m)
    return compile_sources(g,acquire(),m=='cached')


def profile(root,cases=cases,arms=arms,builder=builder):
    with (root/'peaks.jsonl').open('x') as f:
        for key,g,jobs in cases():
            row = dict(key=key)
            expected = [truth(g,o,q) for o,q in jobs]
            for m in arms:
                tracemalloc.start()
                try:
                    run = builder(g,m)
                    out = [run(o,q) for o,q in jobs]
                    row[m] = tracemalloc.get_traced_memory()[1]
                    del run
                finally:
                    tracemalloc.stop()
                assert out==expected
            print(json.dumps(row),file=f)


if __name__=='__main__':
    root = Path(sys.argv[1])
    measure(root,cases,arms,builder,821)
    profile(root)
