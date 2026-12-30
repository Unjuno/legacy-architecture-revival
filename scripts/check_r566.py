"""Verify cached tree quality and replay lookup and cost accounting."""
import json,sys
from pathlib import Path
from check_r564 import versions,worlds,inspect,optimum,restore
from r564 import groups,report,generate,build,maps
from r565 import prepare

root = Path(sys.argv[1])
assert (root/'canonical.json').read_bytes()==Path('results/r564/canonical.json').read_bytes()
libs = {m:({bytes.fromhex(k):v for k,v in json.loads((root/(m+'.json')).read_text()).items()},maps())
        for m in ['greedy','canonical']}
assert libs['greedy'][0].keys()==libs['canonical'][0].keys()
for key,tree in libs['greedy'][0].items():
    assert generate(key)==tree
for line in Path('results/r560/runs.jsonl').read_text().splitlines():
    (key,slots,_),g = min(versions(json.loads(line)['group']))
    inspect(restore(libs['greedy'][0][bytes.fromhex(key)],slots),worlds,g)
encoder = prepare()
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
methods = ['greedy','canonical','entropy']
for r,(seed,j,g) in zip(rows,groups(566),strict=True):
    assert (r['seed'],r['j'],r['group'])==(seed,j,g)
    jobs = r['jobs']
    key,_,y = min(versions(g))[0]
    for m in methods:
        job = jobs[m]
        assert build(g,m,libs,encoder)==(job['tree'],job['hit'])
        assert job['calls']==inspect(job['tree'],worlds,g)[1]
        if m!='entropy':
            assert job['hit']==(bytes.fromhex(key) in libs[m][0])
    if jobs['canonical']['hit']:
        assert jobs['canonical']['calls']==optimum(y)
meta = json.loads((root/'meta.json').read_text())
assert dict(local=report(rows,meta,methods),primary=report(rows,meta,methods,1000000))==json.loads((root/'report.json').read_text())
print('1536 verified')
