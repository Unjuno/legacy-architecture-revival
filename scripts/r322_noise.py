"""Post hoc final-reply sensitivity, conditional on the first 48 replies."""
import json
from pathlib import Path
import sys
import numpy as np
from test_r310 import run,equivalent

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
out = {}
for a in 'TR':
    clean = wrong = risk = flips = 0
    for r in rows:
        arm = r['arms'][a]
        if not arm['extra']:
            clean += arm['exact']
            wrong += arm['exact']
            continue
        edges,b = r['gold']
        gold = edges+[b]
        bank = np.frombuffer(bytes.fromhex(r['bank']),np.uint8).reshape(-1,12)
        loss = bank[:,0].astype(int)
        def pred(q):
            state = np.zeros(len(bank),int)
            for bit in bin(q+1)[3:]:
                state = bank[np.arange(len(bank)),1+2*state+int(bit)]
            return (bank[:,11]>>state)&1
        for q,y in r['C']['steps']:
            loss += pred(q)!=y
        q,y = arm['extra']
        truth = run(gold,bin(q+1)[3:].translate(str.maketrans('01','ab')))
        flips += int(y!=truth)
        tied = np.flatnonzero(loss==loss.min())
        votes = pred(q)
        def chosen(v):
            return bytes(bank[min(tied,key=lambda j:votes[j]!=v),1:])
        assert chosen(y).hex()==arm['model']
        clean += equivalent(chosen(truth),gold)
        incorrect = equivalent(chosen(1-truth),gold)
        wrong += incorrect
        risk += int(r['arms']['N']['exact'] and not incorrect)
    out[a] = dict(clean=clean,wrong=wrong,flips=flips,risk=risk,expected=(19*clean+wrong)/20)
print(json.dumps(out,indent=2))
