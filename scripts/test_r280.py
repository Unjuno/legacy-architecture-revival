"""Rebuild reference with Python scoring and recompute all exit decisions."""
import ctypes as ct
import sys
from pathlib import Path
import numpy as np
from test_r277 import excluded, five_targets, records
from r273 import build, callback, library
from r260 import scan
from r254 import word_votes


def check(lib,r,gold):
    arms = r['arms']
    e,x = build(lib,None,r['key'],gold,'direct')
    trace = e['trace']+e['extra']
    assert trace==arms['0']['trace'] and x['table']==arms['0']['table']
    pool = scan(lib,trace[:40])
    votes = word_votes(pool)
    qs,ys = np.asarray(trace[:48]).T
    errors = (votes[:,qs]!=ys).cumsum(1)
    assert np.array_equal(errors[:,39],pool[:,0])
    boundary = int(errors[:,39].max())
    for gap in gaps:
        result = arms[str(gap)]
        checks = []
        for n in stages:
            loss = errors[:,n-1]
            a,b = sorted(loss)[:2]
            checks.append([n,a,b,boundary])
            if a+gap<=b and a+gap<=boundary:
                assert result['exit_at']==n and result['trace']==trace[:n]
                assert result['table']==pool[loss.argmin(),1:].tobytes().hex()
                break
        else:
            assert result['exit_at'] is None and result['trace']==trace
            assert result['table']==x['table']
        assert checks==result['checks']


assert sys.argv[3:] in ([],['--r281'],['--r282'])
if sys.argv[3:]==['--r282']:
    start,size,gaps,stages,prior = 28301,256,(),(),('r280','r281','r282')
elif sys.argv[3:]:
    start,size,gaps,stages,prior = 28101,1024,(2,),(44,),('r280',)
else:
    start,size,gaps,stages,prior = 28001,512,(2,4),(40,44,48),()
lib = library(sys.argv[2])
lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
seen = excluded()
if start==28301:
    for p in Path('results/r176').glob('1760?.jsonl'):
        seen.update(tuple(r['gold'][0]) for r in records(p) if r['target'] is None)
    for cycle in (178,179,180,183):
        seen.update(tuple(r['gold'][0]) for r in records(f'results/r{cycle}/tasks.jsonl'))
for name in ('r240','r242','r249/tasks','r260','r261','r262','r263','r273','r276','r277','r278','r279',*prior):
    seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/runs.jsonl'))
for name in ('r265','r267','r269','r270'):
    seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/screen.jsonl'))
rows = records(Path(sys.argv[1])/'runs.jsonl')
for seed in range(start,start+3):
    stream = five_targets(seed,seen)
    for i in range(size):
        gold = next(stream)
        r = next(rows)
        assert r['key']==seed*10000+i and r['gold']==[list(gold[0]),gold[1]]
        if sys.argv[3:]==['--r281']:
            assert list(r['arms'])==(['2','0'] if (seed+i)%2 else ['0','2'])
        check(lib,r,gold)
assert next(rows,None) is None
print('Verified',3*size*(1+len(gaps)),'routes')
