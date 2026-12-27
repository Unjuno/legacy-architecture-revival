"""Independent narrow student reconstruction from serialized teacher alone."""
import json
from pathlib import Path
import random
import sys


def predict(t,word):
    state = 0
    for bit in word:
        state = t[state*2+bit]
    return (t[10]>>state)&1


def student(key,bank):
    n = int.from_bytes(bank[:2],'little')
    if n==0:
        assert len(bank)==13
        return bank[2:]
    assert 1<=n<=16 and len(bank)==10+19*n
    tables = [bank[i:i+11] for i in range(10,len(bank),19)]
    weights = [int.from_bytes(bank[i+11:i+19],'little') for i in range(10,len(bank),19)]
    assert min(weights)>0 and sum(weights)==int.from_bytes(bank[2:10],'little')
    bits = random.Random(key+400000000).choices([0,1],k=256*70)
    words = [bits[i:i+70] for i in range(0,len(bits),70)]
    masks = [sum(predict(t,w)<<j for j,w in enumerate(words)) for t in tables]
    risk = [sum(weight*(x^y).bit_count() for weight,y in zip(weights,masks)) for x in masks]
    return tables[risk.index(min(risk))]


if __name__=="__main__":
    root = Path(sys.argv[1])
    rows = list(map(json.loads,(root/'inputs.jsonl').open()))
    assert len(rows)==768
    for r in rows:
        key = r['key']
        table = student(key,bytes.fromhex(r['model']['j']))
        assert table.hex()==r['model']['w']
        raw = random.Random(key+500000000).choices([0,1],k=64*70)
        assert bytes(predict(table,raw[i:i+70]) for i in range(0,len(raw),70)).hex()==r['labels']['w']
    print('Verified 768 narrow students from serialized votes')
