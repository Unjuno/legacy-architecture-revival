"""Compile exactly the R675 index with packed truth-table rows."""
from pathlib import Path
import sys
import numpy as np
from r675 import compile_index, run, save


def packed():
    domain = np.arange(1024,dtype=np.uint16)
    counts = np.array([i.bit_count() for i in range(1024)],dtype=np.uint8)
    rules = domain[counts==5]
    truth = counts[domain[:,None]&rules]>=3
    rows = np.packbits(truth,axis=1,bitorder='little')
    return tuple(map(int,rules)),tuple(int.from_bytes(row,'little') for row in rows)


if __name__=='__main__':
    assert packed()==compile_index()
    for seed in range(67301,67306):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed,packed,300))
