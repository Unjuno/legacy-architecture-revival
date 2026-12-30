"""Audit every assignment, enumerate chain errors and run representative programs."""
from itertools import combinations,product
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from evaluate_r632 import inventories,gen,r628,arms,calibrator


def execute(keys,truth,y,d):
    table = dict(zip(keys,y,strict=True))
    run = r628.frame.executor(table,gen.REL)
    nodes = [f'qv{i}' for i in range(d+1)]
    positive = negative = 0
    for chain in product(range(6),repeat=d):
        facts = []
        for j,i in enumerate(chain):
            h,t = nodes[j:j+2]
            facts.append(dict(head=h,tail=t,text=keys[i].format(head=h,tail=t)))
        seq = [gen.REL[truth[i]] for i in chain]
        variants = [seq]+[seq[:j]+[r]+seq[j+1:] for j in range(d) for r in gen.REL if r!=seq[j]]
        queries = [dict(start=nodes[0],target=nodes[-1],relations=v) for v in variants]
        _,answers = run(dict(facts=facts,queries=queries))
        positive += answers[0]
        negative += sum(answers[1:])
    return (positive/6**d+1-negative/(6**d*3*d))/2


def audit(root):
    def read(file):
        return list(map(json.loads,(root/file).read_text().splitlines()))
    net = calibrator()
    rows = iter(read('rows.jsonl'))
    probes = read('probes.jsonl')[::2]
    sequences = np.array(list(product(range(4),repeat=6)))
    diversity = np.array([len(set(s)) for s in sequences])
    paths = [np.array(list(product(range(6),repeat=d))) for d in range(2,5)]
    seen = {}
    stats = {}
    for (seed,_,gold),p in zip(inventories(),probes,strict=True):
        assert p['seed']==seed and not p['nonce']
        for keys in combinations(sorted(gold),6):
            row = next(rows)
            truth = [gold[k] for k in keys]
            assert row['seed']==seed and row['keys']==list(keys) and row['truth']==truth
            x = np.array([p['scores'][k] for k in keys])
            assert np.all(x>0) and np.allclose(x.sum(axis=1),1)
            z = net.predict_log_proba(np.log(x))
            ll = z[np.arange(6),sequences].sum(axis=1)
            active = set(truth)
            group = 'missing' if len(active)==3 else 'full'
            assert len(active) in (3,4)
            valid = np.isin(sequences,list(active)).all(axis=1)&(diversity==len(active))
            best = dict(raw=None,linear=ll.max(),mandatory=ll[diversity==4].max(),
                        soft=(ll+diversity).max(),support=ll[valid].max())
            for name in arms:
                r = row['arms'][name]
                y = r['y']
                if name=='raw':
                    assert y==x.argmax(axis=1).tolist()
                else:
                    score = z[np.arange(6),y].sum()+(len(set(y)) if name=='soft' else 0)
                    assert abs(score-best[name])<1e-8
                if name=='support':
                    assert set(y)==active
                if name=='mandatory':
                    assert len(set(y))==4 and r['errors']>=4-len(active)
                errors = np.array(y)!=truth
                assert int(errors.sum())==r['errors']
                for d,path in enumerate(paths,2):
                    bad = errors[path].sum(axis=1)
                    acc = (1+np.mean(bad==0)-np.mean(bad==1)/(3*d))/2
                    assert np.isclose(acc,r['accuracy'][d-2])
                    key = (r['errors'],d)
                    if key not in seen:
                        seen[key] = execute(keys,truth,y,d)
                    assert np.isclose(acc,seen[key])
                stats.setdefault(group,{}).setdefault(name,{}).setdefault(seed,[]).append(
                    [np.mean(r['accuracy']),r['errors'],*r['accuracy'],*r['ns']])
    assert next(rows,None) is None
    report = dict(executor_checks=len(seen),probe_ms=np.percentile([p['ns']/1e6 for p in probes],[0,50,100]).tolist())
    for g,methods in stats.items():
        report[g] = {}
        for k,blocks in methods.items():
            x = np.array(list(blocks.values()))
            assert x.shape==(12,4 if g=='missing' else 24,7)
            report[g][k] = dict(accuracy=x[:,:,0].mean(),errors=int(x[:,:,1].sum()),
                  depths=x[:,:,2:5].mean(axis=(0,1)).tolist(),blocks=x[:,:,0].mean(axis=1).tolist(),
                  ns=np.percentile(x[:,:,5:],[0,50,100],axis=(0,1)).tolist())
        d = np.array(report[g]['mandatory']['blocks'])-report[g]['linear']['blocks']
        radius = t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
        lo,hi = d.mean()-radius,d.mean()+radius
        report[g]['contrast'] = dict(delta=d.mean(),interval=[lo,hi],status='descriptive' if g=='full'
                else 'UNCERTAIN' if radius==0 else 'PASS' if lo>=-.01 else 'FAIL' if hi<-.01 else 'UNCERTAIN')
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        with path.open('x') as out:
            print(json.dumps(report,indent=2),file=out)
    for group in ('missing','full'):
        for k,r in report[group].items():
            print(group,k,r.get('accuracy',r),r.get('errors'))
    print(report['executor_checks'],report['probe_ms'])
