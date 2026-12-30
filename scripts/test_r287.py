"""Regenerate ASCII labels by integer simulation of each serialized vote."""
import json
import random
import sys
from pathlib import Path
from test_r250 import predict, student


def read(p):
    with p.open() as f:
        yield from map(json.loads,f)


def voters(bank):
    n = int.from_bytes(bank[:2],'little')
    if not n:
        assert len(bank)==13
        return [(bank[2:],1)]
    assert 1<=n<=16 and len(bank)==10+19*n
    result = [(bank[i:i+11],int.from_bytes(bank[i+11:i+19],'little'))
              for i in range(10,len(bank),19)]
    assert sum(w for _,w in result)==int.from_bytes(bank[2:10],'little')
    return result


def vote(group,word):
    margin = sum(w*(2*predict(t,word)-1) for t,w in group)
    return int(margin>0) if margin else predict(group[0][0],word)


root = Path(sys.argv[1])
sources = [read(Path('results/r286')/k/'inputs.jsonl') for k in 'BX']
for i,(r,b,x) in enumerate(zip(read(root/'inputs.jsonl'),*sources,strict=True)):
    assert b['key']==x['key']==r['key']==(38701+i//768)*1000+i%768
    t,a = b['gold']
    bits = random.Random(r['key']+500000000).choices([0,1],k=4480)
    words = [bits[j:j+70] for j in range(0,4480,70)]
    assert bytes(predict(t+[a],w) for w in words).hex()==r['truth']
    for src,k,c in [(b,'J','c'),(x,'j','w')]:
        bank = bytes.fromhex(r['model'][k])
        assert src['model']['j']==bank.hex()
        group = voters(bank)
        table = student(r['key'],bank)
        assert table.hex()==r['model'][c]==src['model']['c']
        assert bytes(vote(group,w) for w in words).hex()==r['labels'][k]
        assert bytes(predict(table,w) for w in words).hex()==r['labels'][c]
assert i==2303
print('Verified both banks, compiled tables and labels on all 2304 tasks')
