"""Independent lexicographic winners by dense per-world scores."""
from pathlib import Path
import sys,json
import numpy as np
from r567 import groups,setup,report,train,synth,methods


def audit(root,number=567,arms=methods,trainer=train,draw=groups,summarize=report):
    ctx = setup()
    orders = np.asarray(ctx[0])
    assert len(set(ctx[0]))==2520 and all(sorted(o)==list(range(8)) for o in ctx[0])
    ranks = orders.argsort(axis=1)
    assert (ranks[:,::2]<ranks[:,1::2]).all()
    scores = ((np.arange(256)[:,None]>>np.arange(8))&1) @ (1<<(7-ranks)).T
    for x,row in enumerate(ctx[4]):
        bits = np.packbits(scores[x]>scores,axis=1,bitorder='little')
        assert row==[int.from_bytes(b,'little') for b in bits]
    data = list(draw(number))
    libs = {m:trainer(data[:128],ctx,m) for m in arms}
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    meta = json.loads((root/'meta.json').read_text())
    for r,(seed,j,g) in zip(rows,data[128:],strict=True):
        assert (r['seed'],r['j'],r['group'])==(seed,j,g)
        gold = np.array(g)[scores[g].argmax(axis=0)]
        def inspect(tree,idx):
            assert len(idx)
            if type(tree) is int:
                assert (gold[idx]==tree).all()
                return 0
            q,a,b = tree
            assert type(q) is int and 0<=q<24
            i,k = ctx[1][q]
            yes = ranks[idx,i]<ranks[idx,k]
            return len(idx)+inspect(a,idx[yes])+inspect(b,idx[~yes])
        jobs = r['jobs']
        for m in arms:
            lib,choose = libs[m]
            assert len(lib)==meta[m]['entries']
            if hasattr(choose,"counts"):
                assert choose.counts==meta[m]["counts"]
            job = jobs[m]
            assert synth(g,ctx,m,lib,choose=choose)==(job['tree'],job['hits'])
            assert inspect(job['tree'],np.arange(2520))==job['calls']
            if number==567:
                assert job['tree']==jobs['fresh']['tree']
    assert summarize(rows,meta,arms)==json.loads((root/'report.json').read_text())
    print(len(rows)*len(arms),'trees verified')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
