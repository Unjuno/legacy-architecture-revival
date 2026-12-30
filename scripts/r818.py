"""Paired deployment of eager and lazy columns with identical routing."""
from r817 import (Path,sys,json,np,frozen,mixed,route,old,answer_columns,acquire,
                  allocation,measure)

arms = ('filtered','dense','lazy','pool_filtered','pool_dense','pool_lazy')


def stream():
    return mixed(81801,96)


def choose(m,g,o,q,table):
    decision = route('pooled',g,o,q,table)
    return m.removeprefix('pool_') if decision=='filtered' else decision


def execute(m,g,o,q,table):
    if m.startswith('pool_'):
        m = choose(m,g,o,q,table)
    if m in ('dense','lazy'):
        return answer_columns(g,o,q,acquire(),True,m=='lazy')
    return old(m,g,o,q,table)


if __name__=='__main__':
    root = Path(sys.argv[1])
    measure(root,frozen,stream,execute,arms,818)
    allocation(root,stream,arms,frozen(),execute)
