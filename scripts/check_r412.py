"""Run both independent R410 checks and R411 unpruned gate verification."""
import json
from pathlib import Path
import sys
import check_r410 as baseline
import check_r411 as gate
from check_r404 import rows


def save(folder,stats):
    with (folder/'summary.json').open('x') as dst:
        print(json.dumps(stats,indent=2),file=dst)


def main(root,library):
    panel = baseline.verify(root,library,compact=True,panel412=True)
    refs = list(rows(root/'tasks.jsonl.gz'))
    assert len({tuple(r['gold'][0]) for r in refs})==384
    prior = list(baseline.check(root,refs))
    stats = baseline.report(prior)
    stats['panel'] = panel
    baseline.costs(root,refs,prior,stats)
    save(root,stats)

    folder = root/'gated'
    data = [gate.verify(*args) for args in zip(refs,rows(root/'policies.jsonl.gz'),prior,
                                               rows(folder/'tasks.jsonl.gz'),strict=True)]
    with (folder/'audit.jsonl').open('x') as dst:
        for item in data:
            print(json.dumps(item),file=dst)
    summary = gate.report(refs,data,root)
    skipped = [r for r in data if r['eligible'] and not r['ask']]
    summary['skipped'] = dict(tasks=len(skipped),
        forgone=sum(max(0,r['A']-r['C']) for r in skipped),
        avoided=sum(max(0,r['C']-r['A']) for r in skipped))
    decisions = [summary[k]['status'] for k in ('saved','delta')]
    summary['status'] = ('FAIL' if 'FAIL' in decisions else 'PASS'
                         if decisions==['PASS','PASS'] else 'UNCERTAIN')
    save(folder,summary)


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
