"""Freeze batch boundaries and contrast mirrored corruption at equal means."""
from r729 import build, save, Path, sys
from r730 import coefficients, accuracy, Fraction, json
from check_r729 import verify

SCHEDULES = ((8,), (4,4), (4,2,2), (4,1,1,1,1))
GRID = [(m+d,m-d) for m in (20,25,30) for d in (-15,0,15)]


def check(root):
    policies = json.loads((root/'policies.json').read_text())['policies']
    old = json.loads(Path('results/r729/policies.json').read_text())['policies']
    assert [policies[0],policies[-1]]==old[1:]
    scores = []
    for schedule,policy in zip(SCHEDULES,policies,strict=True):
        _,ref = verify(*policy,schedule,[(m/100,a/100) for m,a in GRID])
        poly = coefficients(*policy)
        row = [accuracy(poly,m,a) for m,a in GRID]
        assert list(map(float,row))==ref
        scores.append(row)
    def means(asymmetric):
        return [sum(v for v,(m,a) in zip(row,GRID) if (m!=a)==asymmetric)/(6 if asymmetric else 3)
                for row in scores]
    sym,asym = means(False),means(True)
    gain = (asym[-1]-asym[0])-(sym[-1]-sym[0])
    loss = asym[-1]-asym[1]
    report = dict(scores=[list(map(float,r)) for r in scores],sym=list(map(float,sym)),
                  asym=list(map(float,asym)),gain=str(gain),loss=str(loss),
                  primary='PASS' if gain>=Fraction(2,100) else 'FAIL',
                  secondary='PASS' if loss<=Fraction(1,100) else 'FAIL')
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' not in sys.argv:
        _,policies,costs = build(SCHEDULES)
        save(root/'policies.json',dict(policies=policies,ns=costs))
    check(root)
