"""Check R519/R520 archives with R517 winner IDs and raw timing ranks."""
import json
from pathlib import Path
import sys

for run in map(int,sys.argv[1:]):
    assert run in (519,520,524)
    root = Path(f'results/r{run}')
    report = json.loads((root/'report.json').read_text())
    blocks = [json.loads(s) for s in (root/'blocks.jsonl').read_text().splitlines()]
    assert len(blocks)==21
    for i,b in enumerate(blocks):
        assert b['seed']==100*run+i+1 and b['fit']==50901+i%3
        assert len(b['jobs'])==24
        for name in ('switch','multi'+str(b['fit'])):
            data = Path(f'results/r517/{name}.bin').read_bytes()
            for r in (1,2,4,8):
                expected = 4*sum(sum(data[j::17]) for j in range(9,9+r))
                for arm in (['switch'] if name=='switch' else ['float','levels']):
                    for mode in (0,1):
                        ns,peak,check = b['jobs'][f'{mode}-{arm}-{r}']
                        assert check==expected and min(ns,peak)>0
    for r in ('1','2','4','8'):
        def series(mode,arm,col=0):
            return [b['jobs'][f'{mode}-{arm}-{r}'][col] for b in blocks]
        def ratios(a,b):
            s = sorted(x/y for x,y in zip(a,b))
            return [s[i] for i in (0,5,10,15,20)]
        for arm in ('float','levels','switch'):
            row = report[r][arm]
            assert row['ratio']==ratios(series(0,arm),series(1,arm))
            for j in (0,1):
                assert row['ns'][j]==sorted(series(j,arm))[10]/16384
                assert row['peak'][j]==sorted(series(j,arm,1))[10]
        assert report[r]['float_over_levels']==ratios(series(1,'float'),series(1,'levels'))
    _,lo,mid,hi,_ = report['8']['float']['ratio']
    assert report['status']==('PASS' if lo>=1.25 else 'FAIL' if hi<1.25 else 'UNCERTAIN')
    print(run,'verified',report['status'],lo,mid,hi)
