"""Replay the source regressor on held-out groups and audit all answers."""
from pathlib import Path
from statistics import median
import json,sys
from sklearn.tree import DecisionTreeRegressor
from check_r575 import verify
from r582 import fits,features,select,summary,draw,builder,ask_one,grid,arms

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
train = list(map(json.loads,Path('results/r581/runs.jsonl').read_text().splitlines()))
index = grid.index(90)
times = [[list(zip(*r[m]['times']))[index] for m in arms] for r in train]
assert sum(sum(a)+sum(b) for a,b in times)==meta['label_ns']
for i,m in enumerate(fits+['stump']):
    depth = 1 if m=='stump' else 3
    model = DecisionTreeRegressor(random_state=58221+i,min_samples_leaf=16,max_depth=depth)
    model.fit([features(r['group']) for r in train],[median(a)-median(b) for a,b in times])
    def validate(node,limit):
        if type(node) is str:
            assert node in arms
            return
        assert limit>0 and type(node) is list and len(node)==4
        slot,cut,left,right = node
        assert type(slot) is int and 0<=slot<19 and type(cut) is float and 0<=cut<10000
        validate(left,limit-1)
        validate(right,limit-1)
    tree = meta['models'][m]['tree']
    validate(tree,depth)
    for r,p in zip(rows,model.predict([features(r['group']) for r in rows]),strict=True):
        assert r[m]['choice']==select(tree,r['group'])==('packed' if p>0 else 'cached')

groups = ((seed,j,g,ranks) for _,seed,data in draw(582) for j,(g,ranks) in enumerate(data))
for row,(seed,j,g,ranks) in zip(rows,groups,strict=True):
    assert (row['seed'],row['j'],row['group'])==(seed,j,g)
    for m in arms+fits+['stump']:
        assert len(row[m]['ns'])==5 and min(row[m]['ns'])>0
    for m in arms:
        assert row[m]['choice']==m
        fn = builder(m,g,8)
        for a,r in zip(row[m]['answers'],ranks,strict=True):
            assert list(ask_one(fn,r))==a
            verify(g,r,a)
assert summary(rows,meta)==json.loads((root/'report.json').read_text())
print('1024 selector decisions and 46080 source transcripts verified')
