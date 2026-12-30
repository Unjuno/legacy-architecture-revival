"""Apply the frozen time filter before measuring grid quality."""
from check_r733 import check_seed, Fraction, np, Path, save, json, sys
from r732 import batches

root = Path(sys.argv[1])
raw = json.loads((root/'profile.json').read_text())
old = json.loads(Path('results/r731/policies.json').read_text())['policies'][1]
assert raw['greedy']==json.loads(json.dumps([batches(old[0],(4,4)),old[1]]))
cap = int(np.median(raw['baseline']))
rows = []
for seed,rec in zip(range(73401,73406),raw['records'],strict=True):
    assert seed==rec['seed']
    times = {int(k):int(np.median(np.sum(r['times'],axis=1))) for k,r in rec['arms'].items()}
    n = max([k for k,v in times.items() if v<=cap],default=0)
    rec['arms']['0'] = dict(policy=raw['greedy'],times=[[cap,0]]*3)
    verified = check_seed(seed,rec,old,(0,1,4,8,16,32))
    scores = dict(zip((0,1,4,8,16,32),[a for a,_ in verified]))
    gain = scores[n]-scores[0]
    rows.append(dict(seed=seed,median_ns={str(k):v for k,v in times.items()},selected=n,
                     gain=float(gain) if n else None,passes=bool(n and gain>=Fraction(1,100))))
p = sum(r['passes'] for r in rows)
report = dict(cap_ns=cap,rows=rows,status='PASS' if p==5 else 'FAIL' if p==0 else 'UNCERTAIN')
print(report)
save(root/'report.json',report)
