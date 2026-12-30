"""Unpruned posterior integration and exact comparisons to audited R410 outputs."""
import json
from pathlib import Path
import sys
import numpy as np
from check_r404 import rows
from check_r396 import votes

PANEL = Path('results/r410')


def verify(ref,old,prior,row):
    key = ref['key']
    assert key==old['key']==prior['key']==row['key'] and len(row['runs'])==9
    bank = np.frombuffer(bytes.fromhex(ref['pool']),np.uint8).reshape(1024,12)[:,1:]
    q,y = np.array(next(z['trace'] for z in ref['runs'] if z['arm']=='H')).T
    pred = votes(bank)
    loss = np.array([ref['w'][int(i+1).bit_length()-1] for i in q])@(pred[q]!=y[:,None])
    ids = np.flatnonzero(loss<=loss.min()+max(ref['w']))
    assert len(ids)==prior['count']
    unused = sorted(set(range(511))-set(q))
    err = np.where(np.array(unused)<127,1,9)
    p = pred[unused][:,ids]
    mass = np.exp((loss.min()-loss[ids])/1000.)
    mass /= mass.sum()
    value = sum((np.where(p==z,100-err[:,None],err[:,None])*mass).max(1) for z in (0,1))/100
    gain = np.round(value.max(),12)-mass.max()
    bound = max(0,.99*sorted(mass)[-2]-.01*mass.max()) if len(ids)>1 else 0
    assert gain<=bound+1e-12
    ask = bool(gain>=.05)
    item = dict(key=key,gain=float(gain),bound=float(bound),ask=ask,eligible=len(ids)>1,
                C=prior['C'],A=prior['A'],G=prior['A'] if ask else prior['C'])
    for a in 'CAG':
        source = ('A' if ask else 'C') if a=='G' else a
        trials = sorted((z for z in row['runs'] if z[0]==a),key=lambda z:z[1])
        saved = sorted((z for z in old['runs'] if z[0]==source),key=lambda z:z[1])
        assert len(trials)==3
        for z,h in zip(trials,saved,strict=True):
            assert z[1:5]==h[1:5] and z[7]==h[7] and 0<z[5]<=z[6]<=z[9]-z[8]
        item[a+'_total'] = [z[9] for z in trials]
        item[a+'_long'] = prior[source+'_long']
        item[a+'_actual'] = prior['A_actual'] if source=='A' else [prior['C']]*3
    return item


def report(refs,data,panel=PANEL):
    assert len(data)==384
    c,a,g,eligible,ask = [np.array([r[k] for r in data]) for k in ('C','A','G','eligible','ask')]
    ix = np.random.default_rng(411).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    def sample(x):
        return x.reshape(24,16).sum(1)[ix].sum((1,2))
    def interval(x,minimum):
        lo,hi = np.quantile(x,[.0125,.9875])
        return dict(lo=lo,hi=hi,status='UNCERTAIN' if lo==hi else 'PASS' if lo>=minimum else
                    'FAIL' if hi<minimum else 'UNCERTAIN')
    assert sample(eligible).min()>0
    stats = dict(early=sum(r['eligible'] and r['bound']<.05 for r in data),
                 saved=interval(1-sample(ask)/sample(eligible),.5),
                 delta=interval(sample(g-a)/384,-.01),
                 thinning=float(c.sum()+ask.sum()/eligible.sum()*(a-c).sum()))
    workers = json.loads((panel/'meta.json').read_text())['runs']
    shared = [sum(r['cal_ns'] for r in refs)+sum(z['setup_ns'] for z in workers if z['arm']=='H' and z['rep']==i)
              +sum(z['retrieval']+z['selection'] for r in refs for z in r['runs'] if z['arm']=='H' and z['rep']==i)
              for i in range(3)]
    for arm,n in [('C',0),('A',int(eligible.sum())),('G',int(ask.sum()))]:
        ns = np.array(shared)+np.sum([r[arm+'_total'] for r in data],axis=0)
        realized = np.array([r[arm+'_actual'] for r in data])
        stats[arm] = dict(asked=n,expected=float(sum(r[arm] for r in data)),
                          actual=realized.sum(0).tolist(),wins=(realized>c[:,None]).sum(0).tolist(),
                          losses=(realized<c[:,None]).sum(0).tolist(),
                          long=np.sum([r[arm+'_long'] for r in data],axis=0).tolist(),
                          total_ns=ns.tolist(),seconds={ms:np.median(ns)/1e9+(3*384+n)*ms/1000
                                                       for ms in (0,3,30)})
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    refs = list(rows(PANEL/'tasks.jsonl.gz'))
    with (PANEL/'audit.jsonl').open() as src, (root/'audit.jsonl').open('x') as dst:
        data = [verify(*args) for args in zip(refs,rows(PANEL/'policies.jsonl.gz'),map(json.loads,src),
                                               rows(root/'tasks.jsonl.gz'),strict=True)]
        for item in data:
            print(json.dumps(item),file=dst)
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(report(refs,data),indent=2),file=dst)
