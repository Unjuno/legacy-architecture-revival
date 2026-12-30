"""Identical source masks at several FIFO capacities."""
from r824 import Path,sys,json,measure,profile,acquire,compile_sources,build,cases as panel

arms = ('early','unlimited','8','24','48')


def cases():
    return panel(82601)


def builder(g,m,audit=None):
    if m=='early':
        return build(g,'lazy')
    return compile_sources(g,acquire(),lazy=True,capacity=None if m=='unlimited' else int(m),audit=audit)


if __name__=='__main__':
    root = Path(sys.argv[1])
    measure(root,cases,arms,builder,826,(16,))
    profile(root,cases,arms,builder)
