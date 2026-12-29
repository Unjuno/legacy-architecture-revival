"""Exhaust pair truth and audit every packed tree."""
from pathlib import Path
import sys,json
from check_r564 import versions,inspect,worlds,optimum
from r564 import groups,report,orders,labels
from r565 import table,winners


def check(root):
    masks = table()
    for k,o in enumerate(orders):
        ranks = [tuple(x>>i&1 for i in o) for x in range(64)]
        for x in range(64):
            for y in range(64):
                assert masks[x][y]>>k&1 == (ranks[x]>ranks[y])
    for m in ['canonical','scalar']:
        assert (root/(m+'.json')).read_bytes()==Path('results/r564/canonical.json').read_bytes()
    lib = json.loads((root/'canonical.json').read_text())
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for r,(seed,j,g) in zip(rows,groups(565),strict=True):
        assert (r['seed'],r['j'],r['group'])==(seed,j,g)
        assert winners(g,masks)==labels(g)
        jobs = r['jobs']
        assert jobs['canonical']['tree']==jobs['scalar']['tree']
        key,_,y = min(versions(g))[0]
        for m,job in jobs.items():
            assert job['calls']==inspect(job['tree'],worlds,g)[1]
            assert job['hit']==(m!='entropy' and key in lib)
        if key in lib:
            assert jobs['canonical']['calls']==optimum(y)
        else:
            assert jobs['canonical']['tree']==jobs['entropy']['tree']
    meta = json.loads((root/'meta.json').read_text())
    assert report(rows,meta,['entropy','canonical','scalar'])==json.loads((root/'report.json').read_text())
    print('368640 bits, 1536 trees verified')


if __name__=='__main__':
    check(Path(sys.argv[1]))
