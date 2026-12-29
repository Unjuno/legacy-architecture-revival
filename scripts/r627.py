"""Post-hoc matched probe replacement with no additional teacher calls."""
import json
import random
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
import r624
import r626
from check_r621 import follows


def lines(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def study(module,initial,alternates,start,archive):
    rows = []
    for i,alt in enumerate(alternates):
        seed = start+i
        order = module.keys.copy()
        random.Random(seed+20000).shuffle(order)
        chosen = sorted(order,key=lambda k:initial[k]==alt[k])[:2]
        cases = list(module.stories(seed))
        def run(table):
            execute = module.frame.executor(table,module.gen.REL)
            correct = []
            for s in cases:
                labels,answers = execute(s)
                assert answers==[follows(s,labels,q) for q in s['queries']]
                correct.extend([answers[0],not answers[1]])
            return correct
        reviewed = run(initial | {k:module.gold[k] for k in chosen})
        blind = run(initial | {k:alt[k] for k in chosen})
        if archive:
            ref = archive[i]['rows']['target']
            assert chosen==ref['review']
            assert reviewed==[v==(j%2==0) for j,v in enumerate(ref['answers'])]
        rows.append(dict(seed=seed,chosen=chosen,reviewed=reviewed,blind=blind,all_nonce=run(alt)))
    assert len(rows)==12
    x = {k:np.array([row[k] for row in rows],int) for k in ('reviewed','blind','all_nonce')}
    changes = x['reviewed']-x['blind']
    d = changes.mean(axis=1)
    radius = t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
    lo,hi = d.mean()-radius,d.mean()+radius
    summary = dict(accuracy={k:v.mean() for k,v in x.items()},gains=int((changes>0).sum()),
                   losses=int((changes<0).sum()),delta=d.mean(),interval=[lo,hi],
                   status='UNCERTAIN' if radius==0 else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN')
    return dict(summary=summary,rows=rows)


if __name__=='__main__':
    root = r624.ROOT/'results'
    old = json.loads((root/'r624/meta.json').read_text())['votes']
    alt = [r['bank'] for r in lines(root/'r625/votes.jsonl') if r['i']==1]
    tables = [r['table'] for r in lines(root/'r626/probes.jsonl')]
    report = dict(r624=study(r624,old,alt,62401,None),
                  r626=study(r626,tables[0],tables[1:],62601,lines(root/'r626/rows.jsonl')))
    path = Path(sys.argv[1])
    if path.exists():
        assert report==json.loads(path.read_text())
    else:
        with path.open('x') as out:
            print(json.dumps(report),file=out)
    for k,v in report.items():
        print(k,v['summary'])
