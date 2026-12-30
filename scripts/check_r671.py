"""Decode all archived logits and check pooled and count replay."""
from pathlib import Path
import sys
import json
import math
from r665 import save
from check_r660 import compare


def read(p):
    return json.loads(Path(p).read_text())


def evaluate(run):
    rows = read('results/r660/run.json')['result']['rows']
    gold = [r['gold'] for r in rows]
    groups = [r['group'] for r in rows]
    result, pred = {}, {}
    for name,arm in run['arms'].items():
        choices = dict(free=[],predicted=[],ideal=[])
        for r,p,z in zip(rows,run['probs'],arm['logits'],strict=True):
            assert len(z)==16 and all(map(math.isfinite,z))
            assert len(p)==7 and min(p)>=0 and abs(sum(p)-1)<1e-8
            n = p.index(max(p))+1
            assert n==r['counts']['multi']
            ids = sorted(range(217),key=lambda i:-r['scores'][i])[:16]
            rank = [ids[i] for i in sorted(range(16),key=lambda i:-z[i])]
            choices['free'].append(sorted(i for i,t in zip(ids,z) if t>0))
            choices['predicted'].append(sorted(rank[:n]))
            choices['ideal'].append(sorted(rank[:len(r['gold'])]))
        pred[name] = choices['free']
        result[name] = {k:sum(a==b for a,b in zip(v,gold)) for k,v in choices.items()}
    assert pred['pooled']==read('results/r667/run.json')['arms']['co']
    result['primary'] = compare(pred['hard'],pred['pooled'],gold,groups,.01)
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = evaluate(read(root/'run.json'))
    save(root/'report.json',result)
    print(result)
