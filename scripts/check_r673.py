"""Independent integer-only exhaustive execution, no generator imports."""
import json
from pathlib import Path
import sys
from statistics import median
from r665 import save


def evaluate(root):
    legal = [m for m in range(1024) if m.bit_count()==5]
    truth = {m:sum(1<<x for x in range(1024) if (m&x).bit_count()>=3) for m in legal}
    assert len(set(truth.values()))==252
    all_runs = []
    for seed in range(67301,67306):
        run = json.loads((root/f'{seed}.json').read_text())
        assert run['seed']==seed and [r['mask'] for r in run['rows']]==legal
        counts = {}
        for row in run['rows']:
            m = row['mask']
            assert len(set(row['ids']))==len(row['ids'])==32 and set(row['ids'])<=set(range(1024))
            assert row['labels']==[(truth[m]>>i)&1 for i in row['ids']]
            obs = sum(1<<i for i in row['ids'])
            def error(p):
                return ((truth[p]^truth[m])&obs).bit_count()
            for name,arm in row['arms'].items():
                p = arm['pick']
                pool = legal if name=='full' else arm['pool']
                n = 252 if name=='full' else 1 if name in ('learned','hand') else 16
                assert len(set(pool))==len(pool)==n and all(type(v)==int and v in truth for v in pool)
                assert type(p)==int and p==min(pool,key=error) and (m in pool)==arm['hit']
                if name.endswith('16'):
                    assert pool[0]==row['arms'][name[:-2]]['pick']
                correct = 992-((truth[p]^truth[m])&~obs).bit_count()
                counts.setdefault(name,[]).append((int(p==m),int(m in pool),correct,arm['ns']))
        result = dict(seed=seed,offline_ns=run['offline_ns'])
        for name,values in counts.items():
            exact,hits,correct,t = zip(*values)
            result[name] = dict(exact=sum(exact),hits=sum(hits),held=sum(correct)/(252*992),
                                ns=[min(t),median(t),max(t)])
        result['ratio'] = result['full']['ns'][1]/result['learned16']['ns'][1]
        all_runs.append(result)
    def status(flags):
        return 'PASS' if all(flags) else 'FAIL' if not any(flags) else 'UNCERTAIN'
    direct = status([r['learned']['exact']>=.8*252 for r in all_runs])
    quality = status([r['full']['exact']-r['learned16']['exact']<=2.52 for r in all_runs])
    speed = status([r['ratio']>=2 for r in all_runs])
    return dict(runs=all_runs,direct=direct,quality=quality,speed=speed)


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = evaluate(root)
    save(root/'report.json',report)
    print({k:v for k,v in report.items() if k!='runs'})
    for key in ('hand','learned','random','hand16','learned16','full'):
        rows = [r[key] for r in report['runs']]
        print(key, [r['exact'] for r in rows], [r['hits'] for r in rows],
              sum(r['held'] for r in rows)/5,median(r['ns'][1] for r in rows))
