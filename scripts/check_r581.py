"""Verify cold-run structure, all comparison proofs and prefix bytes."""
import sys,json
from pathlib import Path
from check_r575 import verify
from check_r578_bytes import measure
from r581 import data,grid,arms,summary,builder,ask_one

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
for row,(seed,j,g,ranks) in zip(rows,data(581),strict=True):
    assert (row['seed'],row['j'],row['group'])==(seed,j,g)
    assert len(set(map(tuple,ranks)))==180
    for m in arms:
        fn = builder(m,g,8)
        job = row[m]
        assert len(job['times'])==5
        for times in job['times']:
            assert len(times)==len(grid) and min(times)>0 and sorted(set(times))==times
        for i,(r,a) in enumerate(zip(ranks,job['answers'],strict=True),1):
            assert sorted(r)==list(range(16)) and all(r[k]<r[k+1] for k in range(0,16,2))
            assert list(ask_one(fn,r))==a
            verify(g,r,a)
            if i in grid:
                assert job['bytes'][grid.index(i)]==(measure(fn.root) if m=='packed' else 0)
assert summary(rows)==json.loads((root/'report.json').read_text())
print('92160 transcripts verified')
