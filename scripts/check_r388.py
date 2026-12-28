"""Replicate R387 and evaluate a bank-only replacement on identical traces."""
import gzip
import json
from pathlib import Path
import sys
from test_r310 import equivalent
from check_r387 import audit,check,report


def diagnostic(root,stats):
    with gzip.open('results/r385/tasks.jsonl.gz') as src:
        prior = {tuple(row['gold'][0]) for row in map(json.loads,src)}
    for s in stats.values():
        s.update(bank_exact=0,bank_gains=0,bank_losses=0,missing=0,loss_missing=0)
    with gzip.open(root/'tasks.jsonl.gz') as src, (root/'bank.jsonl').open('x') as dst:
        for row in map(json.loads,src):
            edges,mask = row['gold']
            assert tuple(edges) not in prior
            target = bytes(edges+[mask])
            pool = bytes.fromhex(row['pool'])
            # Minimal five-state tables use canonical BFS numbering.
            present = any(pool[i+1:i+12]==target for i in range(0,len(pool),12))
            item = dict(key=row['key'],present=present)
            for a,s in stats.items():
                z = next(t for t in row['runs'] if t['arm']==a)
                i = z['index']*12
                candidate = pool[i+1:i+12]
                ok = equivalent(target,candidate)
                assert ok==(candidate==target)
                lost = z['exact'] and not ok
                s['bank_exact']+=ok
                s['bank_losses']+=lost
                s['bank_gains']+=ok and not z['exact']
                s['missing']+=not present
                s['loss_missing']+=lost and not present
                item[a] = dict(exact=ok,index=z['index'],full=z['exact'])
            print(json.dumps(item),file=dst)


if __name__=='__main__':
    root = Path(sys.argv[1])
    runs = json.loads((root/'meta.json').read_text())['runs']
    assert len(runs)==27 and {(r['seed'],r['arm'],r['rep']) for r in runs}=={
        (seed,a,i) for seed in range(38801,38804) for a in 'BHS' for i in range(3)}
    stats = audit(root,fresh=True,shared=36,first_seed=38801)
    stats['H'].update(check(root,38801))
    diagnostic(root,stats)
    with (root/'audit.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
    summary = report(root,seed=388,rerank=True,time_ref='S',saving=.05)
    summary['saving_vs_S'] = summary.pop('saving')
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)
