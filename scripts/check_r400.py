"""Verify all checkpoint outputs, then estimate paired conditional gaps."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from check_r397 import inputs,rows,equivalent,greedy


def check(root):
    training = [r for n in (385,388,389,390,392) for r in rows(Path(f'results/r{n}'))]
    evaluation = rows(root)
    data = training+evaluation
    assert len(training)==1920 and len(evaluation)==384
    assert len({tuple(r['gold'][0]) for r in data})==2304
    raw,marginal = map(np.array,zip(*(inputs(r,'B' if i<1920 else 'H') for i,r in enumerate(data))))
    meta = json.loads((root/'fits.json').read_text())
    scale = np.linalg.norm(marginal[:1920])/np.linalg.norm(raw[:1920])
    assert abs(scale-meta['scale'])<1e-12
    weights = np.array([r['w'] for r in data])/5000.
    exact = {}
    with gzip.open(root/'predictions.jsonl.gz') as src:
        for fit in meta['fits']:
            name,a = fit['name'],fit['arm']
            with np.load(root/f'{name}.npz') as net:
                w,v,b,c = net.values()
            x = np.column_stack([raw*(scale if a=='E' else 0),weights,marginal])
            logits = np.maximum(0,x@w+b)@v+c
            flags = []
            for i,(r,p) in enumerate(zip(data,1/(1+np.exp(-logits)),strict=True)):
                label,split,key,table = json.loads(next(src))
                assert (label,split,key)==(name,'train' if i<1920 else 'test',r['key'])
                t = bytes.fromhex(table)
                assert t==greedy(p)
                gold = bytes(r['gold'][0]+[r['gold'][1]])
                ok = equivalent(t,gold)
                assert ok==(t==gold)
                flags.append(ok)
            exact[a,fit['epoch'],fit['seed']] = flags
        assert not src.read()
    assert len(exact)==18
    idx = np.random.default_rng(400).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    result = dict(curves={})
    train,test = {},{}
    for a in 'ME':
        for epoch in (10,40,100):
            values = np.array([exact[a,epoch,s] for s in range(39701,39704)])
            tr,te = values[:,:1920],values[:,1920:]
            train[a,epoch] = tr.mean()
            test[a,epoch] = te.mean(0)
            result['curves'][a+str(epoch)] = dict(train=tr.sum(1).tolist(),test=te.sum(1).tolist(),
                train_rate=tr.mean(),test_rate=te.mean(),gap=tr.mean()-te.mean())
    loss = test['M',40]-test['E',40]
    for name,diff in [('gap_increase',loss+train['E',40]-train['M',40]),
                      ('test_loss',loss),('late_gain',test['E',100]-test['E',40])]:
        draws = diff.reshape(24,16).mean(1)[idx].mean((1,2))
        lo,hi = np.quantile(draws,[.008,.992])
        result[name] = dict(delta=diff.mean(),lo=lo,hi=hi,status='UNCERTAIN' if lo==hi else
                            'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN')
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    summary = check(root)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)
