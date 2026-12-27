"""Refit each block's first eight tasks separately from the other 248."""
from pathlib import Path
import sys
import json
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r173 import fit

for seed in range(17301,17304):
    rows = list(map(json.loads,Path(f'results/r170/{seed-300}.jsonl').read_text().splitlines()[:8]))
    stored = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()[:8]))
    weights,loss = fit(rows,seed)
    assert np.array_equal(weights,[r['weights'] for r in stored])
    assert np.allclose(loss,[r['mse'] for r in stored],rtol=0,atol=1e-12)
    print(seed,'eight float32 models reproduced exactly')
