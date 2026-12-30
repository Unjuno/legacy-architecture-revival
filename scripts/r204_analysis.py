"""Independent soft-count replay and paired evaluation."""
import json
import sys
from pathlib import Path
import numpy as np
from dfa_five import m

root = Path(sys.argv[1])
prior = json.loads(Path('results/r202/prior.json').read_text())
base = np.array(prior['available'])+1


def load(name):
    return list(map(json.loads,(root/f'{name}.jsonl').open()))


def cell(t,a):
    return 2*(sum(t[2*i:2*i+2].count(i) for i in range(5))%2)+bin(a).count('1')%2


def unpack(log):
    data = bytes.fromhex(log['bank'])
    return [(list(data[j:j+10]),data[j+10]) for j in range(2,2+19*data[0],19)]


def calibration(tasks,logs,fit):
    soft, hard, truth = [],[],[]
    missing = errors = 0
    for task,log in zip(tasks,logs,strict=True):
        tables = unpack(log)
        gold = tuple(task['gold'])
        missing += gold not in tables
        errors += gold!=tables[0]
        cells = [cell(*t) for t in tables]
        w = 19.**(min(log['errors'])-np.array(log['errors']))
        soft.append(np.bincount(cells,weights=w/w.sum(),minlength=4))
        hard.append(np.eye(4)[cells[0]])
        truth.append(np.eye(4)[cell(*gold)])
    panel = dict(U=np.array(soft),H=np.array(hard),L=np.array(truth))
    counts = {k:v.sum(0) for k,v in panel.items()}
    np.testing.assert_allclose(counts['U'],fit['soft'],rtol=1e-13)
    assert counts['H'].tolist()==fit['hard']
    diagnostic = dict(missing=missing,first_errors=errors,truth=counts['L'].tolist(),
                      tv={k:abs(counts[k]-counts['L']).sum()/128 for k in ('U','H')})
    return panel,diagnostic


def evaluate(task,log,choice,score,rates):
    key = task['key']
    assert key==log['key']==score['key']
    tied = [t for t,e in zip(unpack(log),log['errors']) if e==min(log['errors'])]
    cells = [cell(*t) for t in tied]
    exact = [int(m.equivalent(t,task['gold'])) for t in tied]
    assert sum(exact)<=1 and exact[0]==score['D_exact']
    row = dict(key=key,cells=cells,exact=exact,D=exact[0],O=sum(exact))
    for arm,rate in rates.items():
        s = np.asarray(rate)[cells]
        ids = np.flatnonzero(s==s.max())
        if arm!='L':
            entry = choice[arm]
            assert entry['key']==key and entry['cells']==cells and entry['indices']==ids.tolist()
        row[arm] = float(np.mean(np.array(exact)[ids]))
    return row


def bootstrap(batch,panel,seed):
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    px = np.random.default_rng(seed+900000000).integers(64,size=(10000,64))
    fixed = {k:np.array([r[k] for r in batch]) for k in 'ULD'}
    joint = {'D':fixed['D'][ix]}
    for arm in 'UL':
        rates = (1+panel[arm][px].sum(1))/base
        matrix = np.broadcast_to(fixed[arm],ix.shape).copy()
        for j,row in enumerate(batch):
            if row['O'] and len(row['cells'])>1:
                s = rates[:,row['cells']]
                best = s==s.max(1,keepdims=True)
                matrix[:,j] = best[:,row['exact'].index(1)]/best.sum(1)
        joint[arm] = np.take_along_axis(matrix,ix,axis=1)
    result,checks = {},[]
    for ref in 'LD':
        delta = fixed['U']-fixed[ref]
        lo,hi = np.quantile(delta[ix].mean(1),[.0125,.9875])
        both = np.quantile((joint['U']-joint[ref]).mean(1),[.0125,.9875])
        good = lo>=-.01 if ref=='L' else lo>0
        bad = hi<-.01 if ref=='L' else hi<=0
        checks.append(1 if good and lo<hi else -1 if bad else 0)
        result[ref] = dict(gain=delta.mean(),ci=[lo,hi],joint=both.tolist(),
                           improved=int(sum(delta>0)),worse=int(sum(delta<0)))
    return result,checks


tasks,logs,choices,fit,scores = map(load,('tasks','acquired','choices','fit','scores'))
assert len(tasks)==len(logs)==len(scores)==960 and len(choices)==768 and len(fit)==3
report,flags,rows = {},[],[]
for i in range(3):
    seed = 20401+i
    cal = slice(320*i,320*i+64)
    test = slice(cal.stop,cal.stop+256)
    panel,diag = calibration(tasks[cal],logs[cal],fit[i])
    rates = {k:(v.sum(0)+1)/base for k,v in panel.items()}
    rates.update(R=[1]*4,F=prior['ratios'],K=[9,3,3,1])
    batch = [evaluate(*args,rates) for args in zip(tasks[test],logs[test],
             choices[256*i:256*i+256],scores[test],strict=True)]
    assert [r['key'] for r in batch]==list(range(seed*1000+64,seed*1000+320))
    result,checks = bootstrap(batch,panel,seed)
    report[seed] = dict(calibration=diag,contrasts=result)
    flags.append(checks)
    rows.extend(batch)
report['checks'] = flags
flags = np.array(flags)
report['decision'] = ('PASS' if np.all(flags==1) else
                      'FAIL' if np.any(np.all(flags==-1,axis=0)) else 'UNCERTAIN')
report['totals'] = {k:sum(r[k] for r in rows) for k in 'DORFHKLU'}
report['ties'] = sum(len(r['cells'])>1 for r in rows)
report['selection_ns'] = sum(r['U']['selection_ns'] for r in choices)
for label,cal in [('panel',True),('test',False)]:
    report[label] = {k:sum(log[k] for i,log in enumerate(logs) if (i%320<64)==cal)
                     for k in ('total_ns','teacher_ns','compile_ns')}
with (root/'prior_scores.jsonl').open('x') as f:
    for row in rows:
        print(json.dumps(row),file=f)
with (root/'audit.json').open('x') as f:
    json.dump(report,f,indent=2)
