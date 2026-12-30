"""Audit seed timing ratios and conditional training amortization."""
import json
from math import ceil
from pathlib import Path
import sys
import numpy as np
from r665 import save


def check(root):
    rows = []
    for seed in range(71901,71906):
        prior = json.loads(Path(f'results/r719/{seed}.json').read_text())
        raw = json.loads((root/f'{seed}.json').read_text())
        t = np.array(raw['times'])
        assert t.shape==(150,3,3) and t.min()>0
        common,offsets,match,pack = raw['setup']
        setup = np.array([common,common+offsets+match,sum(raw['setup'])])
        online = np.median(t,2)
        total = online+setup/150
        means = total.mean(0)
        saving = (online[:,0]-online[:,2]).mean()
        extra = sum(prior['offline'])+offsets+match+pack
        rows.append(dict(seed=seed,means=means.tolist(),ratio=means[2]/means[0],
                         median=np.median(total,0).tolist(),low=total.min(0).tolist(),
                         high=total.max(0).tolist(),parity=ceil(extra/saving) if saving>0 else None))
    ratios = [r['ratio'] for r in rows]
    status = 'PASS' if max(ratios)<=.9 else 'FAIL' if min(ratios)>.9 else 'UNCERTAIN'
    print(status,ratios,[r['parity'] for r in rows],np.mean([r['means'] for r in rows],0))
    save(root/'report.json',dict(status=status,rows=rows))


if __name__=='__main__':
    check(Path(sys.argv[1]))
