"""Nested cardinality routing for the R667 graph decoder."""
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from r668 import inputs, top, model, read, save, cosine, feature

SEEDS = (67101, 67102, 67103)


def routed(ids, v, bank, sizes, probs):
    features = np.stack([np.stack(feature(ids, v, cosine(bank[sizes==k].T.astype(float))), axis=2)
                         for k in range(1,8)], axis=1)
    hard = features[np.arange(len(ids)),probs.argmax(1)]
    soft = np.einsum('ij,ijkl->ikl',probs,features)
    return hard, soft, features


def fit(pair, private):
    fold, y = pair['fold'], pair['y']
    assert np.array_equal(y, private['y'])
    rows = read('results/r660/run.json')['result']['rows']
    cross = private['cross']
    s = np.vstack([cross,[r['scores'] for r in rows]])
    folds = np.r_[fold, np.full(len(rows),5)]
    sizes = np.r_[y.sum(1), [len(r['gold']) for r in rows]]
    ids = np.empty((len(s),16),int)
    probs = np.empty((len(s),7))
    pooled = np.empty((len(s),16,8))
    arms = {key:np.empty((len(s),16,2)) for key in ['hard','soft','oracle',*map(str,SEEDS)]}
    times = []
    for j in range(6):
        start = now()
        keep, test = fold!=j, folds==j
        inner = cross.copy()
        if j<5:
            for k in range(5):
                if k!=j:
                    inner[fold==k] = pair[f'f{j}{k}']
        count = model().fit(top(inner[keep]), y[keep].sum(1))
        assert count.classes_.tolist()==list(range(1,8))
        probs[test] = count.predict_proba(top(s[test]))
        mid = now()
        bank = y[keep]
        ids[test], pooled[test] = inputs(s[test],bank)
        v = pooled[test,:,0]
        stop = now()
        hard,soft,all_f = routed(ids[test],v,bank,bank.sum(1),probs[test])
        arms['hard'][test],arms['soft'][test] = hard,soft
        arms['oracle'][test] = all_f[np.arange(test.sum()),sizes[test]-1]
        times.append([mid-start,stop-mid,now()-stop])
        for seed in SEEDS:
            perm = np.random.default_rng(seed+10*j).permutation(bank.sum(1))
            arms[str(seed)][test] = routed(ids[test],v,bank,perm,probs[test])[0]
    n = len(y)
    assert (probs[n:].argmax(1)+1).tolist()==[r['counts']['multi'] for r in rows]
    target = np.take_along_axis(y,ids[:n],axis=1).ravel()
    result = dict(fold_ns=times,probs=probs[n:].tolist(),arms={})
    for name,extra in {'pooled':pooled[:,:,6:],**arms}.items():
        start = now()
        f = np.concatenate((pooled[:,:,:6],extra),axis=2)
        clf = model().fit(f[:n].reshape(-1,8),target)
        assert clf[-1].n_iter_[0]<1000
        mid = now()
        logits = clf.decision_function(f[n:].reshape(-1,8)).reshape(-1,16)
        result['arms'][name] = dict(ns=[mid-start,now()-mid],logits=logits.tolist())
    return result


if __name__=='__main__':
    with np.load(sys.argv[1]) as pair, np.load(sys.argv[2]) as private:
        save(Path(sys.argv[3]),fit(pair,private))
