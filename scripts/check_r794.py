"""Summarize matched times and diagnostic allocation peaks."""
from check_r792 import analyze,Path,sys,json,np

arms = ('stream','retained','batch','tuple','direct')


def check(rows):
    report = analyze(rows,79401,arms,794,1,.05)
    lo,hi = report['total']['direct']['ci']
    report['status'] = 'PASS' if hi<=.85 else 'FAIL' if lo>.85 else 'UNCERTAIN'
    report['vs_tuple'] = analyze(rows,79401,('tuple','direct','stream','retained','batch'),794,1,.05)['total']['direct']
    report['peak'] = peak_summary(rows,arms)
    return report


def peak_summary(rows,arms):
    peaks = {}
    for arm in arms:
        x = np.array([r['peak'][arm] for r in rows])
        peaks[arm] = dict(mean=x.mean(),median=np.median(x),span=[int(x.min()),int(x.max())])
    return peaks


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = check(list(map(json.loads,(root/'runs.jsonl').read_text().splitlines())))
    print(report['status'],report['events'])
    for arm in arms:
        print(arm,report['total'][arm],report['peak'][arm]['mean'])
    print(report['vs_tuple'])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
