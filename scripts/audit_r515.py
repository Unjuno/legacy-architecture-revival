"""Reconstruct R513 directory from bytes and audit R514/R515 block summaries."""
import json
from pathlib import Path
from statistics import median
import struct

src = Path('results/r513')
levels = [list(map(int,s.split())) for s in (src/'levels.txt').read_text().splitlines()]
assert len(levels)==693
for i in range(3):
    data = (src/f'{50901+i}.bin').read_bytes()
    n, = struct.unpack_from('<H',data)
    masks = data[352:352+n]
    start = 352+n
    values = int.from_bytes(data[start+2*((n+15)//16):],'little')
    pos = 0
    actual = []
    for block in range(35):
        prefix,flags = struct.unpack_from('<HQ',data,2+10*block)
        assert prefix==len(actual)
        for _ in range(flags.bit_count()):
            j = len(actual)
            if j%16==0:
                assert struct.unpack_from('<H',data,start+2*(j//16))[0]==pos
            row = []
            for k in range(8):
                if masks[j]>>k&1:
                    row.append((values&127)+1)
                    values >>= 7
                    pos += 1
                else:
                    row.append(0)
            actual.append(tuple(row))
    expected = [tuple(r[1+i*8:9+i*8]) for r in levels]
    assert sorted(actual)==sorted(r for r in expected if any(r))
    assert n==len(actual) and not values and len(data)+144<=2824
for run in (514,515):
    root = Path(f'results/r{run}')
    report = json.loads((root/'report.json').read_text())
    rows = [json.loads(s) for s in (root/'blocks.jsonl').read_text().splitlines()]
    assert [r['seed'] for r in rows]==list(range(run*100+1,run*100+22))
    def col(j,k):
        return [r['results'][str(j)][k] for r in rows]
    def ratio(j,k):
        a = sorted(x/y for x,y in zip(col(j,0),col(k,0)))
        return [a[i] for i in (0,5,10,15,20)]
    assert ratio(0,1)==report['ratio']
    assert col(0,2)==col(1,2)
    if run==515:
        assert ratio(3,4)==report['scan_ratio'] and ratio(4,1)==report['scan_over_word']
        assert all(col(j,2)==col(j+3,2) for j in range(3))
    for j,t in enumerate(report['ns']):
        assert median(col(j,0))/16384==t
        assert median(col(j,1))==report['peak_kib'][j]
    assert report['peak_kib'][1]>report['peak_kib'][0] and report['resource']=='FAIL'
    print(run,'PASS replay of recorded resource failure')
