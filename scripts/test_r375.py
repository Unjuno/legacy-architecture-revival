"""Check every timed trace against R374 and independently evaluate outputs."""
import gzip
import json
import random
from pathlib import Path
import sys
from test_r310 import run, equivalent


def check(root):
    with gzip.open('results/r374/tasks.jsonl.gz','rt') as src:
        data = list(map(json.loads,src))
    rng = random.Random(375)
    targets = [r for i in range(0,384,16) for r in rng.sample(data[i:i+16],4)]
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        for row,r in zip(map(json.loads,src),targets,strict=True):
            assert row['key']==r['key']
            trials = {(a,d,i) for a in 'AM' for d in [0,110,350,3000] for i in range(3)}
            t,b = r['gold']
            gold = t+[b]
            stream = random.Random(row['key']+974000000)
            test = [''.join(stream.choices('ab',k=70)) for _ in range(128)]
            for a in 'AM':
                model = bytes.fromhex(r[a]['model'])
                assert equivalent(model,gold)==r[a]['exact']
                assert bytes(run(model,x) for x in test).hex()==r[a]['labels']
            for z in row['samples']:
                a,d = z['a'],z['delay_us']
                trials.remove((a,d,z['rep']))
                assert z['sizes']==[36]+([1]*12 if a=='A' else [6,6])
                assert len(z['sizes'])==len(z['wait_ns'])
                assert min(z['wait_ns'])>=d*1000
                assert sum(z['wait_ns'])<=z['supply']
                assert z['total']==z['supply']+z['build']+z['execute']
                assert all(z[k]==r[a][k] for k in ['trace','model','cost','labels'])
            assert not trials
    print('Verified 2304 replays, 192 language products and 24576 scalar predictions')


if __name__=='__main__':
    check(Path(sys.argv[1]))
