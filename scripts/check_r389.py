"""Check native constructors against all bank losses and separate missing optima."""
import gzip
import json
from pathlib import Path
import sys
from test_r384 import audit
from r384_analysis import report


def check(root):
    runs = json.loads((root/'meta.json').read_text())['runs']
    assert len(runs)==27 and {(r['seed'],r['arm'],r['rep']) for r in runs}=={
        (seed,a,i) for seed in range(38901,38904) for a in 'BHS' for i in range(3)}
    stats = audit(root,fresh=True,first_seed=38901,shared=48,bank_only=True)
    seen = set()
    for n in (385,388):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    with gzip.open(root/'tasks.jsonl.gz') as src, (root/'changes.jsonl').open('x') as dst:
        for r in map(json.loads,src):
            edges,mask = r['gold']
            assert tuple(edges) not in seen
            z = {t['arm']:t for t in r['runs']}
            bank = bytes.fromhex(r['pool'])
            tables = {bank[i+1:i+12] for i in range(0,len(bank),12)}
            assert len(tables)==1024
            ref = z['B']
            present = bytes.fromhex(ref['model']) in tables
            if present:
                assert ref['model']==z['S']['model']
            entry = dict(key=r['key'],target_present=bytes(edges+[mask]) in tables,
                         full_present=present,full_exact=ref['exact'])
            for a in 'HS':
                row = z[a]
                assert row['cost']>=ref['cost']
                entry[a] = dict(changed=row['model']!=ref['model'],exact=row['exact'],
                                regret=row['cost']-ref['cost'])
            print(json.dumps(entry),file=dst)
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = check(root)
    with (root/'audit.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(report(root,seed=389,saving=.50),indent=2),file=out)
