"""Independent threshold minimization and transcript audit."""
from pathlib import Path
import json,sys
from statistics import median
from check_r575 import verify
from r583 import arms,draw,grid,summary,decide,reconstruct

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
train = list(map(json.loads,Path('results/r581/runs.jsonl').read_text().splitlines()))


def node_count(answers):
    paths = {tuple(log[:k]) for _,log in answers[:16] for k in range(len(log)+1)}
    return len(paths)


a,b = grid.index(16),grid.index(90)
costs = []
for r in train:
    t,u = r['packed']['times'],r['cached']['times']
    costs.append((node_count(r['packed']['answers']),90*median(list(zip(*t))[b]),
                  90*median(list(zip(*t))[a])+74*median(list(zip(*u))[b])))
threshold = min(range(max(n for n,_,_ in costs)+1),key=lambda k:sum(x if n<=k else y for n,x,y in costs))
assert threshold==meta['threshold']
assert meta['label_ns']==sum(v[b] for r in train for m in arms[:2] for v in r[m]['times'])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
groups = ((seed,j,g,ranks) for _,seed,data in draw(583) for j,(g,ranks) in enumerate(data))
for row,(seed,j,g,ranks) in zip(rows,groups,strict=True):
    assert (row['seed'],row['j'],row['group'])==(seed,j,g)
    n = node_count(row['packed']['answers'])
    for m in arms:
        expected = m=='always' or (m=='learned' and n>threshold) or (m=='rule' and n>128)
        assert row[m]['change']==expected
        assert len(row[m]['ns'])==5 and min(row[m]['ns'])>0
        answers,change = decide(g,ranks,m,threshold)
        assert change==expected and [[x,y] for x,y in answers]==reconstruct(row,m)
        if m in arms[:2]:
            for r,answer in zip(ranks,answers,strict=True):
                verify(g,r,answer)
assert summary(rows,meta)==json.loads((root/'report.json').read_text())
print('46080 source transcripts and 1280 decisions verified')
