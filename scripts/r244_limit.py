"""Exploratory ceiling if only unresolved execution can be accelerated."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
out = {}
for arm in ('stop','tie','probe'):
    audit = json.loads((root/arm/'audit.json').read_text())
    total = audit['all']['mean_us']['J']*audit['all']['n']
    fixed = audit['majority']['mean_us']['J']*audit['majority']['n']
    out[arm] = dict(majority_share=fixed/total,zero_unresolved_speed=total/fixed,
                    compiled_gain_pp=100*(audit['accuracy']['C']-audit['accuracy']['D']))
with (root/'limit.json').open('x') as f:
    json.dump(out,f,indent=2)
