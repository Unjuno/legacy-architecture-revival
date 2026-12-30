"""Apply an offline-inclusive cap to measured menus without quality selection."""
import json
from fractions import Fraction
from r737 import METHODS, N, Path, sys, save


def audit():
    cap = json.loads(Path('results/r734/report.json').read_text())['cap_ns']
    assert cap==7650746
    rows = json.loads(Path('results/r737/report.json').read_text())['records']
    assert len(rows)==5
    result = {}
    for reuse in (1,100,1000):
        cases = []
        for row in rows:
            choices = []
            for m in METHODS:
                offline = row['training'] if m=='learned' else 0
                costs = [reuse*row['arms'][f'{m}_{n}']['ns'][1]+offline for n in N]
                pick = max((n for n,c in zip(N,costs) if c<=reuse*cap),default=0)
                choices.append(dict(n=pick,total_ns=costs[N.index(pick)] if pick else None))
            scores = [Fraction(row['arms'][f"{m}_{c['n']}"]['mean']) if c['n'] else None
                      for m,c in zip(METHODS,choices)]
            gain = scores[2]-max(scores[:2]) if None not in scores else None
            cases.append(dict(choices=choices,scores=[float(s) if s is not None else None for s in scores],
                              gain=float(gain) if gain is not None else None,
                              passes=gain is not None and gain>=Fraction(1,200)))
        count = sum(c['passes'] for c in cases)
        missing = any(None in c['scores'][:2] for c in cases)
        status = 'UNCERTAIN' if missing else 'PASS' if count==5 else 'FAIL' if not count else 'UNCERTAIN'
        print(reuse,status,[([x['n'] for x in c['choices']],c['gain']) for c in cases])
        result[str(reuse)] = dict(cases=cases,status=status)
    return result


if __name__=='__main__':
    save(Path(sys.argv[1])/'report.json',audit())
