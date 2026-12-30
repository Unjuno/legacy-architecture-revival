"""Replay winners by survivor filtering and verify each optimal split."""
from pathlib import Path
import json
import sys
import numpy as np
from r551 import draw,report

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
for index,row in enumerate(rows):
    assert (row['seed'],row['trial'])==(55101+index//256,index%256)
    chains,d,group,qs,ranks = draw(row['seed'],row['trial'])
    order = ranks.argsort(axis=1)
    preferred = ((group[None,:]>>np.arange(24)[:,None])&1)==(d[:,None]>0)
    live = np.ones((512,64),dtype=bool)
    for column in order.T:
        good = live & preferred[column]
        live = np.where(good.any(axis=1)[:,None],good,live)
    assert (live.sum(axis=1)==1).all()
    winners = live.argmax(axis=1)
    a,b = np.array(qs).T
    side = ranks[:,a]<ranks[:,b]
    for name,ix in [('first7',range(7)),('moment7',row['keep']),('all28',range(28)),
                    ('all256',range(256)),('skip',range(256))]:
        ids = list(ix)
        assert max(ids)<256
        hist = np.bincount(winners[ids],minlength=64)
        yes = np.bincount((np.arange(len(qs))*128+64*side[ids]+winners[ids,None]).ravel(),
                          minlength=len(qs)*128).reshape(len(qs),2,64)
        gains = yes.max(axis=2).sum(axis=1)
        pick = 0 if name=='skip' else int(np.argmax(np.r_[hist.max(),gains]))
        if pick:
            no_w,yes_w = yes[pick-1].argmax(axis=1)
            hits = gains[pick-1]
        else:
            no_w = yes_w = hist.argmax()
            hits = hist.max()
        test = np.where(side[256:,pick-1],yes_w,no_w)
        assert row['actions'][name]==[pick,yes_w,no_w,hits,(test==winners[256:]).sum()]
assert report(rows)==json.loads((root/'report.json').read_text())
print('Verified 524288 winners, 5120 selected actions and their held-out hit counts')
