"""Audit by permuting input words rather than reindexing worlds."""
import json,sys
from pathlib import Path
from itertools import permutations
from check_r563 import pattern,restore,inspect,worlds,optimum
from r564 import groups,report


def versions(g):
    for p in permutations(range(3)):
        h = [sum(((x>>(2*i))&3)<<(2*p[i]) for i in range(3)) for x in g]
        yield pattern(h),h


def check(root):
    methods = ['direct','canonical']
    libs = {m:json.loads((root/(m+'.json')).read_text()) for m in methods}
    keys = {m:set() for m in methods}
    for line in Path('results/r560/runs.jsonl').read_text().splitlines():
        variants = list(versions(json.loads(line)['group']))
        for m,((key,slots,y),h) in zip(methods,[variants[0],min(variants)]):
            if key not in keys[m]:
                tree = restore(libs[m][key],slots)
                assert inspect(tree,worlds,h)[1]==optimum(y)
                keys[m].add(key)
    assert all(keys[m]==set(libs[m]) for m in methods)
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for r,(seed,j,g) in zip(rows,groups(),strict=True):
        assert (r['seed'],r['j'],r['group'])==(seed,j,g)
        variants = list(versions(g))
        best = optimum(variants[0][0][2])
        jobs = r['jobs']
        assert set(jobs)==set(methods+['entropy'])
        for m,job in jobs.items():
            assert inspect(job['tree'],worlds,g)[1]==job['calls']>=best
            if m=='entropy':
                continue
            key = (variants[0] if m=='direct' else min(variants))[0][0]
            assert job['hit']==(key in keys[m])
            if job['hit']:
                assert job['calls']==best
            else:
                assert job['tree']==jobs['entropy']['tree']
        assert not jobs['direct']['hit'] or jobs['canonical']['hit']
    meta = json.loads((root/'meta.json').read_text())
    assert report(rows,meta,methods+['entropy'])==json.loads((root/'report.json').read_text())
    print(len(rows)*3,'verified')


if __name__=='__main__':
    check(Path(sys.argv[1]))
