"""Validate the R795 full-label benchmark."""
from check_r794 import analyze,peak_summary,Path,sys,json

arms = ('original','nested','flat','convert')


def check(rows):
    result = analyze(rows,79501,arms,795,1,.05)
    result['peak'] = peak_summary(rows,arms)
    lo,hi = result['total']['nested']['ci']
    result['status'] = 'PASS' if hi<=.9 else 'FAIL' if lo>.9 else 'UNCERTAIN'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = check(list(map(json.loads,(root/'runs.jsonl').read_text().splitlines())))
    print(report['status'],report['events'])
    for arm in arms:
        print(arm,report['total'][arm],report['peak'][arm]['mean'])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
