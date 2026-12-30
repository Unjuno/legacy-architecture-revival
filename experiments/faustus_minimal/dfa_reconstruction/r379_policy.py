"""Rerank intact training or catalogue rows before equal-mass coverage."""
from types import SimpleNamespace
import numpy as np
from r339 import predictions,scan
from r368 import encode,forward,clock,m
from r378_policy import choose


def policies(seed,meta,lib):
    tick = clock()
    with np.load(f'results/r339/{seed-4000}.npz') as src:
        net = tuple(src.values())
    meta['load'].append(clock()-tick)
    tick = clock()
    with np.load(f'results/r327_retry/{seed-5200}.npz') as src:
        tables = np.column_stack((src['edges'],src['masks'])).astype(np.uint8)
    tables = tables[np.lexsort(tables.T[::-1])]
    training = predictions(tables)
    meta.setdefault('templates_ns',[]).append(clock()-tick)
    tick = clock()
    lengths = np.array([len(x) for x in m.WORDS])
    meta.setdefault('length_ns',[]).append(clock()-tick)

    def selector(mode):
        pool = None
        def select(trace,order,factors):
            nonlocal pool
            ids,y = np.array(trace).T
            if len(trace)==36:
                if mode=='T':
                    loss = (training[:,ids]!=y).sum(1)
                    pool = training[np.argsort(loss,kind='stable')[:1024]]
                else:
                    bank = scan(SimpleNamespace(decode323=lib.decode364),trace)[:,1:]
                    pool = predictions(bank)
                    pool = pool[np.lexsort(bank.T[::-1])]
            loss = (pool[:,ids]!=y).sum(1)
            if mode=='L':
                prob = forward(encode(trace),net).astype(float)
                coeff = 2*prob-1
                coeff[ids] = 0
                rank = np.lexsort((-(pool@coeff),loss))
            else:
                rank = np.argsort(loss,kind='stable')
            return choose(pool[rank[:64]],order,factors[lengths])
        return select

    return {a:selector(a) for a in 'CTL'}
