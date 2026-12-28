"""Generate binary answer patterns with neural counts and empirical dependence."""
import numpy as np
from r339 import predictions
from r368 import encode, forward, clock, m


def generate(trace,templates,net,mode):
    q,y = np.array(trace).T
    losses = (templates[:,q]!=y).sum(axis=1)
    samples = templates[np.argsort(losses,kind='stable')[:64]]
    if mode=='T':
        return samples
    p = forward(encode(trace),net)
    counts = np.rint(64*p).astype(int)
    rng = np.random.default_rng([378,len(trace),*q[:36]])
    priority = samples+rng.random(samples.shape)
    order = np.argsort(-priority,axis=0)
    result = np.zeros_like(samples)
    np.put_along_axis(result,order,(np.arange(64)[:,None]<counts).astype(np.uint8),axis=0)
    if mode=='S':
        result = rng.permuted(result,axis=0)
    return result


def choose(samples,order,reliability):
    # Group by predicted answers to this batch's already selected questions.
    labels = np.zeros(64,int)
    yes = samples.sum(axis=0,dtype=np.int64)
    base = yes*(64-yes)*reliability
    chosen = []
    for _ in range(6):
        group = (np.arange(labels.max()+1)[:,None]==labels).astype(np.int32)
        yes = group@samples
        gain = (yes*(group.sum(1)[:,None]-yes)).sum(0)*reliability
        scores = gain if gain[order].any() else base
        q = order.pop(int(np.argmax(scores[order])))
        chosen.append(q)
        labels = 2*labels+samples[:,q]
    return chosen


def policies(seed,meta):
    tick = clock()
    with np.load(f'results/r339/{seed-3900}.npz') as f:
        net = tuple(f.values())
    meta['load'].append(clock()-tick)
    tick = clock()
    with np.load(f'results/r327_retry/{seed-5100}.npz') as f:
        tables = np.column_stack((f['edges'],f['masks'])).astype(np.uint8)
    templates = np.ascontiguousarray(predictions(tables),dtype=np.uint8)
    meta.setdefault('templates_ns',[]).append(clock()-tick)
    assert templates.shape==(4096,511) and templates.max()==1
    tick = clock()
    lengths = np.array([len(x) for x in m.WORDS])
    meta.setdefault('length_ns',[]).append(clock()-tick)

    def marginal(trace,order,factors):
        p = forward(encode(trace),net).astype(float)
        scores = p*(1-p)*factors[lengths]
        return [order.pop(int(np.argmax(scores[order]))) for _ in range(6)]

    def selector(mode):
        def select(trace,order,factors):
            return choose(generate(trace,templates,net,mode),order,factors[lengths])
        return select

    return dict(N=marginal,**{a:selector(a) for a in 'JST'})
