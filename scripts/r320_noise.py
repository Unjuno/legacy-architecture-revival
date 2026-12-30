"""Post hoc integration over the final reply only, holding the first 48 fixed."""
import json
from pathlib import Path
import sys
import numpy as np
from test_r310 import equivalent,run


def word(q):
    return bin(q+1)[3:].translate(str.maketrans('01','ab'))


rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
out = {}
for a in 'TR':
    clean = flipped = repeats = wrong = lost = 0
    for r in rows:
        arm = r['arms'][a]
        if not arm['extra']:
            clean += int(arm['exact'])
            flipped += int(arm['exact'])
            continue
        edges,mask = r['gold']
        gold = edges+[mask]
        q,y = arm['extra']
        history = r['trace']+[s[:2] for s in r['N']['steps']]
        repeats += int(q in [x for x,_ in history])
        target = run(gold,word(q))
        wrong += int(y!=target)
        bank = np.frombuffer(bytes.fromhex(r['bank']),np.uint8).reshape(-1,12)[:r['n'],1:]
        def loss(t):
            return sum(run(t,word(x))!=v for x,v in history)
        costs = [loss(t) for t in bank]
        minimum = min(costs)
        tied = [bytes(t) for t,c in zip(bank,costs) if c==minimum]
        assert len(tied)==r['ties']
        def select(v):
            return min(tied,key=lambda t:run(t,word(q))!=v)
        assert select(y).hex()==arm['model']
        clean += int(equivalent(select(target),gold))
        flipped += int(equivalent(select(1-target),gold))
        lost += int(r['arms']['N']['exact'] and not equivalent(select(1-target),gold))
    out[a] = dict(repeats=repeats,wrong=wrong,clean_exact=clean,flipped_exact=flipped,
                  expected_exact=.95*clean+.05*flipped,at_risk=lost)
print(json.dumps(out,indent=2))
