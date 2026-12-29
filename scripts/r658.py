"""Frozen transfer of R657. No test split, fitting or selection on development."""
from pathlib import Path
import json
import sys
import numpy as np
from r657 import prepare,geometry,fit,predict,compare,ROOT
from r637 import records
from evaluate_r638 import sparse,ridge


def program(cache):
    train,_,names,y,cross,prior = prepare(cache)
    ids,x = geometry(cross)
    hits = np.take_along_axis(y,ids,axis=1)
    valid = hits.sum(axis=1)==y.sum(axis=1)
    model = fit(x[valid],hits[valid],y.sum(axis=1)[valid])

    def emit(score):
        bank,q = geometry(score)
        order,n,w,b = predict(model,q)
        raw = np.tile(np.arange(3),(len(q),1))
        return {key:[sorted(v[o[:k]].tolist()) for v,o,k in zip(bank,sel,length)]
                for key,sel,length in [('base',raw,np.rint(score.sum(axis=1)).clip(1,3).astype(int)),
                   ('valid_size',raw,b.argmax(axis=1)+1),('valid',order,n)]}
    r = json.loads((ROOT/'results/r657/report.json').read_text())['report']
    predicted = emit(prior)
    for arm in ('valid','valid_size'):
        assert predicted[arm]==r['arms'][arm]['ids']
    return train,names,y,emit


def study(cache):
    train,names,y,emit = program(cache)
    source = records(cache)
    texts = {r['norm'] for r in source}
    sets = {frozenset(r['triples']) for r in source}
    raw = records(cache,'R658_sources.json')
    dev = [r for r in raw if r['norm'] not in texts and frozenset(r['triples']) not in sets]
    assert dev
    x,z,_ = sparse(train,dev)
    scores,_ = ridge((x@x.T).toarray(),(z@x.T).toarray(),y)
    answers = emit(scores)
    triples = {t for r in train for t in r['triples']}
    subjects = {r['subject'] for r in train}
    fresh = np.array([triples.isdisjoint(r['triples']) for r in dev])
    groups = [r['subject'] for r in dev]
    unique,ids = np.unique(groups,return_inverse=True)
    vocab = names+sorted({v for r in dev for v in r['labels']}-set(names))
    gold = [sorted(vocab.index(v) for v in r['labels']) for r in dev]
    hits = {arm:np.array([v==g for v,g in zip(pred,gold,strict=True)],int) for arm,pred in answers.items()}
    d = hits['valid']-hits['base']
    stats = compare([d],groups)
    lo,hi = stats['interval']
    stats['status'] = 'UNCERTAIN' if len(unique)<30 or len(dev)<100 or lo==hi else (
        'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN')
    stats.update(total=len(raw),eligible=len(dev),subjects=len(unique),seen_subject=sum(s in subjects for s in groups),
                 no_shared_triple=int(fresh.sum()),gains=int((d==1).sum()),losses=int((d==-1).sum()),
                 counts={k:[int(v.sum()),int(v[fresh].sum())] for k,v in hits.items()})
    return dict(summary=stats,ids=[r['id'] for r in dev],groups=ids.tolist(),gold=gold,
                no_shared_triple=fresh.tolist(),answers=answers)


if __name__=='__main__':
    cache,path = map(Path,sys.argv[1:])
    report = study(cache)
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        with path.open('x') as f:
            print(json.dumps(report),file=f)
    print(report['summary'])
