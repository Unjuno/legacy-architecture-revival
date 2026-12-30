"""FIFO keyed by target and path shape under the same payload ceiling."""
from r824 import (Path,sys,json,arms as prior,cases as panel,factory,train,measure,profile,
                  compile_sources,acquire)

arms = (*prior,'fifo')


def cases():
    return panel(82501)


def fifo(g,audit=None):
    return compile_sources(g,acquire(),lazy=True,capacity=24,audit=audit)


if __name__=='__main__':
    root = Path(sys.argv[1])
    other = factory(train(root))
    def builder(g,m):
        return fifo(g) if m=='fifo' else other(g,m)
    measure(root,cases,arms,builder,825,(16,))
    profile(root,cases,arms,builder)
