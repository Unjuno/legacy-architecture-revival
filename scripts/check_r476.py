"""Does the lookahead policy equal a dictionary of clean paths?"""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS, acquire, compile_policy

data = json.loads(Path(sys.argv[1]).read_text())
packed = compile_policy(data)
clean = {}
for i,(p,d) in enumerate(ORDERS):
    bits = ''
    for _ in range(9):
        x = data['queries'][bits]
        bits += str(int(tuple(x[k]*s for k,s in zip(p,d))>(0,0,0)))
    assert bits not in clean
    clean[bits] = i
for i in range(512):
    bits = format(i,'09b')
    assert data['actions'][i]==clean.get(bits,-1)
    for tie in (0,1,2):
        calls = []
        def ask(x):
            j = len(calls)
            calls.append(x)
            if j==9:
                assert x==(0,0,0)
                return tie
            assert list(x)==data['queries'][bits[:j]]
            return int(bits[j])*2
        result = acquire(packed,ask)
        assert len(calls)==10
        assert result==(ORDERS[clean[bits]] if bits in clean and tie==1 else None)
assert acquire(packed,lambda x: True) is None
for bad in (-2,48,False):
    try:
        compile_policy(dict(data,actions=[bad]*512))
    except ValueError:
        continue
    raise AssertionError('invalid action accepted')
print('PASS: 512 paths, 1536 tie cases, 48 clean matches, malformed inputs rejected')
