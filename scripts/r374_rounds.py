"""Conditional break-even under additive per-round latency, not measured I/O."""
import json
from pathlib import Path
import sys


def report(root):
    arms = json.loads((root/'summary.json').read_text())['arms']
    adaptive,mid = [arms[k]['total_ns']/384 for k in 'AM']
    out = {}
    for common in (0,1,36):
        for fraction in (1,.9,.5):
            slope = fraction*(common+12)-(common+2)
            gap = mid-fraction*adaptive
            out[f'common_{common}_ratio_{fraction}'] = (
                max(0,gap/slope) if slope>0 else None)
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
