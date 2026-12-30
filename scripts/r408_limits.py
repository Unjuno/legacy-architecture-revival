"""Post hoc taskwise upper bound for coordinatewise monotone scores."""
import json
from pathlib import Path
import sys
import numpy as np
from check_r396 import rows,votes


def classify(ref):
    gold = bytes(ref['gold'][0]+[ref['gold'][1]])
    bank = np.frombuffer(bytes.fromhex(ref['pool']),np.uint8).reshape(1024,12)[:,1:]
    q,y = np.array(next(z['trace'] for z in ref['runs'] if z['arm']=='H')).T
    wrong = votes(bank)[q]!=y[:,None]
    loss = np.array([ref['w'][int(i+1).bit_length()-1] for i in q])@wrong
    best = loss.argmin()
    if bytes(bank[best])==gold:
        return 'correct'
    keep = np.flatnonzero(loss<=loss.min()+max(ref['w']))
    indices = [best]+[i for i in keep if i!=best]
    features = np.stack([wrong[q<127].sum(0),wrong[q>=127].sum(0),loss],1)
    for j,i in enumerate(indices):
        if bytes(bank[i])==gold:
            earlier = features[indices[:j]]
            if (earlier==features[i]).all(1).any():
                return 'collision'
            if (earlier<=features[i]).all(1).any():
                return 'dominated'
            return 'unresolved'
    return 'absent'


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'limits.jsonl').open('x') as out:
        for ref in rows(Path('results/r404')):
            print(json.dumps(dict(key=ref['key'],reason=classify(ref))),file=out)
