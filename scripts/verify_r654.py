"""Reconcile R654–658 answers and compare optimization trajectories offline."""
from pathlib import Path
import json
from itertools import combinations

root = Path(__file__).resolve().parents[1]/'results'


def read(i,name='report'):
    return json.loads((root/f'r{i}'/(name+'.json')).read_text())


def verify():
    a,b = read(654,'runs'),read(656,'runs')
    for k in ('groups','gold','bank'):
        assert a[k]==b[k]
    assert a['runs']['additive']['choices']==b['runs']['additive']['choices']
    assert a['meta']['valid']==b['meta']['valid']
    masks = [m for n in (1,2,3) for m in combinations(range(8),n)]
    for i,raw in [(654,a),(656,b)]:
        ref = read(i)
        for name,r in raw['runs'].items():
            correct = [set(g)=={row[j] for j in masks[m]} for row,g,m in
                       zip(raw['bank'],raw['gold'],r['choices'],strict=True)]
            assert sum(correct)==ref[name]['exact']
            if name=='additive':
                assert correct==read(655)['hits']['full_full']
    for r in read(657)['report']['arms'].values():
        assert sum(set(v)==set(g) for v,g in zip(r['ids'],a['gold'],strict=True))==r['summary']['exact']
    dev = read(658)
    for name,ans in dev['answers'].items():
        correct = [row==g for row,g in zip(ans,dev['gold'],strict=True)]
        assert [sum(correct),sum(v for v,f in zip(correct,dev['no_shared_triple'],strict=True) if f)]==dev['summary']['counts'][name]
    return {name:dict(loss=[r['loss'],b['runs'][name]['loss']],
                      agreement=sum(i==j for i,j in zip(r['choices'],b['runs'][name]['choices'],strict=True)))
            for name,r in a['runs'].items() if name!='additive'}


if __name__=='__main__':
    result = verify()
    path = root/'r656/comparison.json'
    if path.exists():
        assert result==read(656,'comparison')
    else:
        with path.open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    print('Verified discrete outputs from R654 through R658')
