"""Check archived precision parity, sampled decisions and block measurements."""
from pathlib import Path
import json
import statistics
import struct

src = Path('results/r516')
tasks = [json.loads(s) for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
assert len(tasks)==512
for fit in range(50901,50904):
    original = Path(f'results/r511/{fit}.bin').read_bytes()
    assert (src/f'{fit}.bin').read_bytes()==struct.pack('<353f',*struct.unpack('<353d',original))
    lines = (src/f'{fit}.txt').read_text().splitlines()
    scores = [list(map(int,line.split())) for line in lines]
    ref = list(struct.iter_unpack('<I8H',Path(f'results/r511/{fit}.table').read_bytes()))
    assert len(scores)==len(ref)==693
    for i in range(8):
        rank = {v:j for j,v in enumerate(sorted({r[i] for r in scores}))}
        assert all(rank[x[i]]==y[i+1] for x,y in zip(scores,ref))
    assert json.loads((src/f'{fit}.json').read_text())==[t['picks'][f'multi{fit}'] for t in tasks]
gold = Path('results/r517/gold.bin').read_bytes()
assert len(gold)==32768
sums = {}
for name in ['multi50901','multi50902','multi50903','switch']:
    data = Path(f'results/r517/{name}.bin').read_bytes()
    assert len(data)==17*4096
    for j,t in enumerate(tasks):
        for k,p in enumerate(t['picks'][name]):
            pos = 17*(8*j+k)
            assert data[pos:pos+8].hex()==t['payloads'][p+1] and data[pos+8]==p
    winners = bytes(v for j,v in enumerate(data) if j%17>=9)
    sums[name] = {str(r):4*sum(sum(winners[i::8]) for i in range(r)) for r in (1,8)}
    print(name, [sum(a==b for a,b in zip(gold[::step],winners[::step])) for step in (8,1)])
for n in (517,518):
    folder = Path(f'results/r{n}')
    rows = [json.loads(s) for s in (folder/'blocks.jsonl').read_text().splitlines()]
    report = json.loads((folder/'report.json').read_text())
    assert len(rows)==21
    for i,row in enumerate(rows):
        assert row['seed']==100*n+1+i and row['fit']==50901+i%3
        for r,times in row['times'].items():
            for arm,v in times.items():
                assert v[2]==sums['switch' if arm=='switch' else 'multi'+str(row['fit'])][r]
    for r in ('1','8'):
        times = [row['times'][r] for row in rows]
        for arm in times[0]:
            if n==517:
                assert report[r]['ns'][arm]==statistics.median(t[arm][0] for t in times)/16384
                assert report[r]['peak_kib'][arm]==statistics.median(t[arm][1] for t in times)
            base = 'levels' if n==517 else '4'
            if arm==base:
                continue
            ratios = sorted(t[arm][0]/t[base][0] for t in times)
            assert [ratios[i] for i in (0,5,10,15,20)]==(report[r]['ratios'][arm] if n==517 else report[r])
    print(n,'audit passed')
