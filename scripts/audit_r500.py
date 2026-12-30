"""Recompute the paired latency decision and verify archived compiler outputs."""
from pathlib import Path
import sys
import json
from math import comb
from statistics import median
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_lottery import compile_lottery

root = Path(sys.argv[1])
blocks = [json.loads(line) for line in (root/'blocks.jsonl').read_text().splitlines()]
assert [b['seed'] for b in blocks]==list(range(50001,50022))
assert (root/'485.bin').read_bytes()==Path('results/r486/policy.bin').read_bytes()
report = json.loads((root/'summary.json').read_text())
for arm in ('495','499','499full'):
    mix = json.loads(Path('results/r'+arm[:3]+'/mix.json').read_text())
    assert compile_lottery(mix,full=arm.endswith('full'))==(root/(arm+'.bin')).read_bytes()
    rows = [b['row'] for b in blocks]
    assert all(r['499'][k]==r['499full'][k] for k in ('good','wrong') for r in rows)
    ratios = sorted(r[arm]['ns']/r['485']['ns'] for r in rows)
    assert median(ratios)==report[arm]['ratio']['median']
    assert ratios[5:16:10]==report[arm]['ratio']['ci']
    if arm=='499':
        size = (root/'499.bin').stat().st_size
        status = 'FAIL' if size>4094 or ratios[5]>1.25 else 'PASS' if ratios[15]<=1.25 else 'UNCERTAIN'
        assert status==report['status']
print(status,1-2*sum(comb(21,k) for k in range(6))/2**21)
