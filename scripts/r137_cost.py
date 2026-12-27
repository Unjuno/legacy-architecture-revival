"""Post hoc cost scenarios. One build, repeated batches of 64 strings."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.stats import binomtest

r139 = sys.argv[-1] == "--r139"
r138 = sys.argv[2:] == ['--r138']
root = Path(sys.argv[1])
audit = json.loads((root/'audit.json').read_text())
summary = {}
first_seed = 13901 if r139 else 13801 if r138 else 13701
for seed in range(first_seed,first_seed+3):
    block = audit[str(seed)]
    data = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert len(data)==512
    failures = [r['key'] for r in data if r['48']['exact'] and not r['gap']['exact']]
    assert len(failures)==block['losses']
    np.testing.assert_allclose(binomtest(len(failures),512).proportion_ci(),block['risk_ci'],atol=1e-10)
    out = summary[seed] = dict(regression_keys=failures)
    for arm in ('gap','48'):
        build,run = np.mean([[r[arm]['build_ns'],r[arm]['run_ns']] for r in data],axis=0)/1e6
        out[arm] = dict(mean_build_ms=build,mean_64_ms=run,
                        total_ms={n:build+n*run for n in (1,100,10000)},
                        stopped_before_cap=sum(len(r[arm]['trace'])<48 for r in data))
    common = (out["gap"]["mean_64_ms"]+out["48"]["mean_64_ms"])/2
    out["shared_runtime_saving_fraction"] = {n:1-(out["gap"]["mean_build_ms"]+n*common)/(out["48"]["mean_build_ms"]+n*common) for n in (1,100,10000)}
    np.testing.assert_allclose(out['gap']['mean_build_ms']/out['48']['mean_build_ms'],block['ratio'])
print(json.dumps(summary,indent=2))
