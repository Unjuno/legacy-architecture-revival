"""Audit all four layouts and verify complete paired timing records."""
import gzip
import json
from pathlib import Path
import subprocess
import sys


def verify(root,folder):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open('results/r381/tasks.jsonl.gz','rt') as src:
        base = list(map(json.loads,src))
    prefix = [q for q,y in base[0]['F']['trace'][:24]]
    assert all([q for q,y in r['F']['trace'][:24]]==prefix for r in base)
    assert len(base)==384
    layouts = {}
    for arm in 'FNPD':
        raw = subprocess.check_output([folder/('check'+arm)],input=' '.join(map(str,prefix)),text=True)
        count,size = map(int,raw.split())
        assert count==160675*511
        runs = [v for v in meta['runs'] if v['arm']==arm]
        assert sorted((v['seed'],v['rep']) for v in runs)==[(s,i) for s in range(38101,38104) for i in range(3)]
        assert all(v['catalogue_bytes']==size and v['graphs']==160675 for v in runs)
        layouts[arm] = dict(endpoint_checks=count,catalogue_bytes=size)
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        for row,ref in zip(map(json.loads,src),base,strict=True):
            assert row['key']==ref['key']
            assert sorted((z['arm'],z['rep']) for z in row['runs'])==[(a,i) for a in 'DFNP' for i in range(3)]
            for z in row['runs']:
                assert z['total']==sum(z[k] for k in ('retrieval','selection','build','execute'))
    return layouts


if __name__=='__main__':
    print(json.dumps(verify(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
