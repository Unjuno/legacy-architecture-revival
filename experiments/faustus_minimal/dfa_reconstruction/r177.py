"""Supply observations only to the decoder, then evaluate the saved decisions."""
import sys, json, subprocess, resource, platform
from pathlib import Path
import numpy as np
import r110_family_generalization as m

out = Path(sys.argv[1])
out.mkdir()
rows = [r for p in sorted(Path('results/r176').glob('1760?.jsonl'))
        for r in map(json.loads,p.open()) if r['target'] is None]
assert len(rows)==384
data = ''.join(f'{q} {y}\n' for r in rows for q,y in r['trace'])
raw = subprocess.check_output([sys.argv[2]],input=data,text=True)
(out/'search.txt').write_text(raw)
print(platform.python_version(), np.__version__, m.cpu_model_name(),
      resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, 'KiB child peak')
