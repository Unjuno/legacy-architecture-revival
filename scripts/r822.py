"""Matched marginal targets with fourfold or zero cross-batch repetition."""
from r820 import Path,sys,random,stream,measure,build,acquire
from r821 import compile_sources,profile

arms = ('eager','lazy','cached','cached_lazy')


def cases():
    for key,g,jobs in stream(82201):
        seed = key[0]
        nodes = random.Random(seed).sample(range(96),96)
        labels = sorted(l for _,l in jobs[0][1])
        for period in ((4,16) if seed%2 else (16,4)):
            requests = []
            for i,(o,q) in enumerate(jobs):
                offset = 6*(i%period)
                targets = dict(zip(labels,nodes[offset:offset+6],strict=True))
                requests.append((o,[(targets[l],l) for _,l in q]))
            yield (*key,period),g,requests


def builder(g,m):
    if m in ('eager','lazy'):
        return build(g,m)
    return compile_sources(g,acquire(),lazy=m=='cached_lazy')


if __name__=='__main__':
    root = Path(sys.argv[1])
    measure(root,cases,arms,builder,822,(16,))
    profile(root,cases,arms,builder)
