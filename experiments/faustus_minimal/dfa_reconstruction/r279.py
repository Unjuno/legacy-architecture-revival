"""Factorial study of functional labels and candidate disagreement."""
import json
from pathlib import Path
import sys
import numpy as np
from r254 import word_votes
from r277 import clock, main, readout

sys.path.insert(0,'scripts')
from r251_exact import count

ARMS = ('basic_coord','basic_func','full_coord','full_func')


def matrix(pool,loss,full):
    gap = np.asarray(loss)-min(loss)
    x = np.eye(4)[gap.clip(max=3)]
    if full:
        votes = word_votes(pool).astype(float)
        diff = np.abs(votes[:,None]-votes).mean(2)
        p = 19.**(-gap)
        d = np.column_stack((diff.mean(1),diff@(p/p.sum())))
        x = np.column_stack((x,d,(x[:,:,None]*d[:,None]).reshape(16,8)))
    return x-x.mean(0)


def train():
    xs,ys = [],[]
    times = np.zeros(4,dtype=np.int64)
    start = clock()
    for name in ('r273','r276'):
        with open('results/'+name+'/runs.jsonl') as src:
            for r in map(json.loads,src):
                e = r['evidence']
                pool = np.frombuffer(bytes.fromhex(e['final']),np.uint8).reshape(16,12)
                t = bytes([*r['gold'][0],r['gold'][1]])
                a = clock()
                xs.append(matrix(pool,e['loss'],True))
                b = clock()
                tables = [row[1:].tobytes() for row in pool]
                coord = [(sum(i==j for i,j in zip(s[:10],t[:10]))+
                          5-(s[-1]^t[-1]).bit_count())/15 for s in tables]
                c = clock()
                func = [count(s,t,70)/2**70 for s in tables]
                end = clock()
                times += [a-start,b-a,c-b,end-c]
                start = end
                y = np.column_stack((coord,func))
                ys.append(y-y.mean(0))
    x,y = np.vstack(xs),np.vstack(ys)
    assert x.shape==(49152,14)
    weights = {}
    for prefix,size in [('basic',4),('full',14)]:
        z = x[:,:size]
        w = np.linalg.solve(z.T@z+np.eye(size),z.T@y)
        for i,suffix in enumerate(('coord','func')):
            weights[prefix+'_'+suffix] = w[:,i].tolist()
    return dict(weights=weights,ns=[*times.tolist(),clock()-start])


def run(root,path,extra):
    learned = None if sys.argv[4:] else train()

    def decode(e,w,arm):
        if arm not in ARMS:
            return readout(e,w,arm)
        pool = np.frombuffer(bytes.fromhex(e['final']),np.uint8).reshape(16,12)
        scores = matrix(pool,e['loss'],arm.startswith('full'))@learned['weights'][arm]
        return pool[scores.argmax(),1:].tobytes()

    main(root,path,extra,seed0=27901,prior=('r277','r278'),additional=ARMS,decoder=decode)
    if learned:
        (root/'fit.json').write_text(json.dumps(learned,indent=2))


if __name__=='__main__':
    assert len(sys.argv)==4 or sys.argv[4:]==['--classical']
    run(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
