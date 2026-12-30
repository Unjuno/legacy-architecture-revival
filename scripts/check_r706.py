"""Audit outcomes and compare paired acquisition utilities."""
from pathlib import Path
import numpy as np
import json
import sys
from r665 import save


def check(root):
    rows = []
    for s in range(70501,70506):
        for episode in json.loads((root/f'{s}.json').read_text()):
            rows.append([episode[k] for k in ('miss','alarm','middle','severe','inverted','low','mixed','weak','reverse')])
    x = np.array(rows)
    assert x.shape==(500,9,20,4) and np.isin(x,[-1,0,1]).all()
    for i in (0,2):
        assert (x[...,i]>=0).all() and (x[...,i+1][x[...,i]==1]==1).all()
    report = {}
    for name,v in [('known',x[:,:5]),('off_grid',x[:,5:])]:
        report[name] = {key:[int((v[...,j]==k).sum()) for k in (1,-1,0)]
                        for j,key in enumerate(('verify','fallback','restricted_verify','restricted_fallback'))}
    assert report['known']['verify']==json.loads(Path('results/r705/report.json').read_text())['known']['verify_new']['counts']
    draws = np.random.default_rng(70699).integers(100,size=(10000,5,100))
    def interval(v):
        samples = v.mean((1,2)).reshape(5,100)[np.arange(5)[:,None],draws].mean((1,2))
        return np.percentile(samples,[1.25,98.75]).tolist()
    a,b = interval(x[:,:5,:,1]-x[:,:5,:,0])
    c,d = interval(x[:,:5,:,1]<0)
    report.update(gain=[a,b],error=[c,d],status='PASS' if a>=.02 and d<=.05 else
                  'FAIL' if b<.02 or c>.05 else 'UNCERTAIN')
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    save(root/'report.json',result)
    print(result)
