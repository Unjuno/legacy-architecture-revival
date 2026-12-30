"""Counterfactual supervision and independent live policy reference."""
from pathlib import Path
import json
import random
import struct
import subprocess
import sys
import time
import warnings
import numpy as np
import sklearn
from sklearn.neural_network import MLPRegressor
from r540 import pack
from fixture_r538 import compile_graph

fits = range(54521,54524)


def features(groups,h,records,truth):
    bits = (np.array(groups)[:,:,None]>>np.arange(8))&1
    codes = np.array([list(r[:8]) for r in records])
    wins = ((bits[:,:,codes//2]==(codes&1))@(128>>np.arange(8))).argmax(axis=1)
    votes = (wins[:,:,None]==np.arange(64)).astype(np.int16)
    answers = np.array([int.from_bytes(r[8:],'little') for r in records])
    yes = ((answers[:,None]>>np.arange(14))&1).astype(np.int16)
    yes = np.column_stack([np.zeros(len(records),np.int16),yes])
    count = yes.sum(axis=0)
    forward = votes.transpose(0,2,1)@yes
    reverse = votes.sum(axis=1)[:,:,None]-forward
    a,b = forward.max(axis=1),reverse.max(axis=1)
    n = len(records)
    swap = (2*count>n)|((2*count==n)&(a>b))
    key = n*512+np.minimum(count,n-count)*64+np.where(swap,b,a)*8+np.where(swap,a,b)
    action = np.where((h>>np.arange(-1,14).clip(0))&1,forward.argmax(axis=1),reverse.argmax(axis=1))
    action[:,0] = reverse[:,:,0].argmax(axis=1)
    predicted = np.take_along_axis(np.array(groups),action,axis=1)
    true = np.frombuffer(truth[:8],dtype=np.uint8)
    top = ((bits[:,:,true//2]==(true&1))@(128>>np.arange(8))).argmax(axis=1)
    return key,predicted,np.array(groups)[np.arange(8),top],b[:,0]==n


def dataset(graphs,trees,first):
    cases,keys,actions,gold,skip = bytearray(),[],[],[],[]
    seen = set()
    from r540 import thin
    for seed in range(first,first+4):
        rng = random.Random(seed)
        for _ in range(1024):
            i = rng.randrange(512)
            _,m,records = graphs[i]
            j = rng.randrange(len(m))
            h = m[j]
            q,yes,no = trees[i]['tree']
            mask = (1<<q)|(1<<(yes if h>>q&1 else no)[0])
            kept = thin([r for r,v in zip(records,m) if not ((h^v)&mask)],'pair7',None)
            groups = [rng.sample(range(256),64) for _ in range(8)]
            seen.update((i,bytes(sorted(g))) for g in groups)
            cases.extend(struct.pack('<HH',i,h)+bytes(sum(groups,[])))
            k,w,g,s = features(groups,h,kept,records[j])
            keys.append(k)
            actions.append(w)
            gold.append(g)
            skip.append(s)
    return cases,np.vstack(keys),np.vstack(actions),np.concatenate(gold),np.concatenate(skip),seen


def run(root,source):
    root.mkdir(exist_ok=True)
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),numpy=np.__version__,
                sklearn=sklearn.__version__,python=sys.version,fits={})
    tasks = [json.loads(s)['task'] for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
    trees = list(map(json.loads,Path('results/r537/trees.jsonl').read_text().splitlines()))
    start = time.perf_counter()
    graphs = [compile_graph(t) for t in tasks]
    blob = pack(graphs,trees,'pair7')
    meta['build_s'] = time.perf_counter()-start
    start = time.perf_counter()
    _,keys,w,g,_,seen = dataset(graphs,trees,54501)
    totals = np.bincount(keys.ravel(),minlength=4096)
    hits = np.bincount(keys[w==g[:,None]],minlength=4096)
    np.save(root/'counts.npy',np.stack([totals,hits]))
    meta['train_data_s'] = time.perf_counter()-start
    x = ((np.arange(4096)[:,None]>>[9,6,3,0])&7).astype(float)/7
    keep = totals>0
    scores = {'classical':x[:,2]*7+x[:,3]*7}
    scores['classical'] = scores['classical'].round()
    for seed in fits:
        start = time.perf_counter()
        model = MLPRegressor(hidden_layer_sizes=(16,),solver='lbfgs',max_iter=500,random_state=seed)
        with warnings.catch_warnings(record=True) as log:
            model.fit(x[keep],hits[keep]/totals[keep],sample_weight=totals[keep])
        fit = time.perf_counter()-start
        start = time.perf_counter()
        a,b,c,d = [v.astype('<f4') for v in (*model.coefs_,*model.intercepts_)]
        np.concatenate([a.ravel(),b.ravel(),c,d]).tofile(root/f'{seed}.net')
        z = np.broadcast_to(c,(4096,16)).copy()
        for col,weights in zip(x.astype('f').T,a):
            z += col[:,None]*weights
        out = np.full(4096,d[0],dtype='f')
        for v in (np.maximum(z,0)*b.T).T:
            out += v
        assert np.isfinite(out).all()
        out.tofile(root/f'{seed}.table')
        scores[str(seed)] = out
        meta['fits'][seed] = dict(fit_s=fit,compile_s=time.perf_counter()-start,
                                  iterations=model.n_iter_,warnings=[str(v.message) for v in log])
    cases,keys,w,g,skip,test = dataset(graphs,trees,54505)
    assert not seen&test
    meta['unseen_keys'] = int((totals[keys]==0).sum())
    with source.open('xb') as f:
        f.write(blob+cases)
    g.astype('u1').tofile(root/'gold.bin')
    for name,v in scores.items():
        q = v[keys].argmax(axis=1)
        q[skip] = 0
        np.column_stack([q,w[np.arange(len(q)),q]]).astype('u1').tofile(root/f'{name}.bin')
    (root/'train.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(meta)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
