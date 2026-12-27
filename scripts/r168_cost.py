"""Descriptive CPU-host wall time scenarios, excluding common stages."""
from pathlib import Path
import json
import sys
from statistics import mean

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
out = {}
for seed in range(16801,16804):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    runtime = mean(r[a]['run_ns'] for a in 'BP' for r in rows)
    block = out[seed] = {}
    for a in 'BP':
        memory = json.loads((root/f'{a}{seed}.memory').read_text())
        isolated = list(map(json.loads,(root/f'{a}{seed}.jsonl').read_text().splitlines()))
        assert len(isolated)==256
        build = mean(r[a]['build_ns'] for r in rows)
        offline = meta[a]['convert_ns'] + meta[a]['save_ns']
        load = memory['load_ns']
        block[a] = dict(isolated_total_us=mean(r[a]['build_ns']+r[a]['run_ns'] for r in isolated)/1000,
                        paired_build_us=build/1000,
                        setup_ms=(offline+load)/1e6,
                        projected_ms={n:(offline+load+n*(build+runtime))/1e6 for n in (1,100,10000)})
print(json.dumps(out,indent=2))
