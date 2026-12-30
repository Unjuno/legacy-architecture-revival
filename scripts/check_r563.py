"""Validate library identities, full world behavior and set-DP cost."""
from functools import cache
from pathlib import Path
import sys,json
from check_r561 import inspect,worlds
from check_r560 import splits,all_ids
from r560 import orders
from r563 import groups,report


def pattern(g):
    y = [max(g,key=lambda x:tuple(x>>i&1 for i in o)) for o in worlds]
    seq = [y[worlds.index(o)] for o in orders]
    slots = list(dict.fromkeys(seq))
    return bytes(slots.index(x) for x in seq).hex(),slots,y


def restore(tree,slots):
    if isinstance(tree,list):
        q,a,b = tree
        return [q,restore(a,slots),restore(b,slots)]
    assert type(tree) is int and 0<=tree<len(slots)
    return slots[tree]


def optimum(y):
    @cache
    def dp(s):
        if len({y[i] for i in s})==1:
            return 0
        return len(s)+min(dp(a)+dp(b) for a,b in splits(s))
    result = dp(all_ids)
    dp.cache_clear()
    return result


if __name__=="__main__":
    root = Path(sys.argv[1])
    libs = {m:json.loads((root/(m+'.json')).read_text()) for m in ['library','greedy_cache']}
    keys = set()
    for line in Path('results/r560/runs.jsonl').read_text().splitlines():
        g = json.loads(line)['group']
        key,slots,y = pattern(g)
        if key not in keys:
            for m,lib in libs.items():
                _,calls = inspect(restore(lib[key],slots),worlds,g)
                if m=='library':
                    assert calls==optimum(y)
            keys.add(key)
    assert all(set(lib)==keys for lib in libs.values())
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for r,(seed,j,g) in zip(rows,groups(),strict=True):
        assert (r['seed'],r['j'],r['group'])==(seed,j,g)
        key,slots,y = pattern(g)
        assert (key in keys)==r['hit']
        jobs = r['jobs']
        for m,job in jobs.items():
            assert inspect(job['tree'],worlds,g)[1]==job['calls']
            if m in libs:
                assert job['tree']==(restore(libs[m][key],slots) if r['hit'] else jobs['entropy']['tree'])
        assert jobs['exact']['calls']==optimum(y)
        assert jobs['greedy_cache']['tree']==jobs['entropy']['tree']
        if r['hit']:
            assert jobs['library']['calls']==jobs['exact']['calls']
    assert report(rows)==json.loads((root/'report.json').read_text())
    print(len(keys),'templates per library and',4*len(rows),'trees verified')
