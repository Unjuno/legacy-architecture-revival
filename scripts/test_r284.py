"""Check all top-16 prefixes via full word expansion and stable tie order."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r254 import word_votes
from r260 import scan
from r273 import library
from r251_exact import run
from r249_deploy import order

root = Path(sys.argv[1])
lib = library(sys.argv[2])
with ExitStack() as stack,open('results/r282_retry/runs.jsonl') as src:
    files = [stack.enter_context((root/str(n)/'inputs.jsonl').open()) for n in range(40,49)]
    for i,lines in enumerate(zip(src,*files,strict=True)):
        task,*records = map(json.loads,lines)
        trace = task['arms']['0']['trace']
        pool = scan(lib,trace[:40])
        questions,answers = np.asarray(trace[:48]).T
        errors = (word_votes(pool)[:,questions]!=answers).cumsum(1)
        assert np.array_equal(errors[:,39],pool[:,0])
        gold = bytes([*task['gold'][0],task['gold'][1]])
        raw,_ = order(records[0]['key'],0,'gjdc')
        words = raw.decode().translate(str.maketrans('ab','01'))
        truth = bytes(run(gold,words[j:j+70]) for j in range(0,len(words),70)).hex()
        for n,r in enumerate(records,40):
            assert r['key_source']==task['key'] and r['truth']==truth
            loss = errors[:,n-1]
            ids = np.lexsort((np.arange(len(loss)),loss))[:16]
            top = pool[ids]
            top[:,0] = loss[ids]
            assert r['final']==top.tobytes().hex()
            assert r['model']['d']==top[0,1:].tobytes().hex()
    assert i==767
print('Verified 6912 shortlists and common evaluation labels')
