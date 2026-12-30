"""Dense question replay, product equivalence and batch accounting."""
import gzip
import json
from pathlib import Path
import sys
from test_r371 import verify, check


def check_target(gold):
    # Distinguish each state pair by searching for a separating suffix.
    t,mask = gold
    reachable = {0}
    for _ in range(4):
        reachable.update([t[2*i+k] for i in reachable for k in (0,1)])
    assert reachable==set(range(5))
    for i in range(5):
        for j in range(i):
            pairs = [(i,j)]
            for u,v in pairs:
                if ((mask>>u)^(mask>>v))&1:
                    break
                for k in (0,1):
                    dest = (t[2*u+k],t[2*v+k])
                    if dest not in pairs:
                        pairs.append(dest)
            else:
                raise AssertionError('equivalent target states')


def audit(root,so,cycle=376):
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        for i,r in enumerate(map(json.loads,src)):
            check_target(r['gold'])
            assert ('cal' in r)==(i%16==0)
            for a in {376:'AM',377:'MBNH',378:'MNJST',379:'MCTL'}[cycle]:
                expected = [36]+([1]*12 if a=='A' else [6,6])
                assert len(r[a]['samples'])==3
                for rep,z in enumerate(r[a]['samples']):
                    assert z['a']==a and z['rep']==rep and z['delay_us']==3000
                    assert z['sizes']==expected and len(z['wait_ns'])==len(expected)
                    assert min(z['wait_ns'])>=3000000 and sum(z['wait_ns'])<=z['supply']
                    assert z['total']==z['supply']+z['build']+z['execute']
    verify(root,cycle)
    check(root,so,cycle)


if __name__=='__main__':
    audit(Path(sys.argv[1]),sys.argv[2])
