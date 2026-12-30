"""Check the complete width grid and separate bit packing from subtree reuse."""
from pathlib import Path
import json
import sys
from hashlib import sha256
from r685 import bound
from r665 import save


def read(p):
    return json.loads(p.read_text())


def summary(root,packed):
    report = {}
    for d in range(12,21,2):
        for extra in (0,1):
            q = bound(d)+extra
            rows = []
            for seed in range(68201,68204):
                k = f'{d}-{q}-{seed}'
                m = read(root/f'{k}.json')
                a = read(root/'audit'/f'{k}.json')
                assert (m['d'],m['budget'],m['seed'])==(d,q,seed)
                assert a['nodes']*(10 if d<=16 else 12)==m['size']
                row = dict(errors=len(a['errors']),raw=m['size'],build_ns=m['ns'],peak=m['rss'])
                if not a['errors']:
                    c = read(packed/f'{k}.json')
                    pre,dag = c['pre']['size'],c['dag']['size']
                    assert pre==512+4*a['nodes'] and dag==512+7*c['distinct']
                    assert c['internal']*2+1==a['nodes']
                    row.update(pre=pre,dag=dag,saved=1-dag/pre,
                               merged=1-c['distinct']/c['internal'])
                    for ext in ('pre','dag'):
                        path = packed/f'{k}.{ext}'
                        if path.exists():
                            assert sha256(path.read_bytes()).hexdigest()==c[ext]['sha256']
                rows.append(row)
            good = sum(r['errors']==0 for r in rows)
            item = dict(runs=rows,depth='PASS' if good==3 else 'FAIL' if not good else 'UNCERTAIN')
            if extra:
                hits = sum(r.get('saved',0)>=.2 for r in rows)
                item['compression'] = 'PASS' if hits==3 else 'FAIL' if good==3 and not hits else 'UNCERTAIN'
            report[f'{d}-{q}'] = item
            print(d,q,item['depth'],item.get('compression'),[(r['errors'],r.get('pre'),r.get('dag'),
                  round(r.get('saved',0)*100,2),round(r.get('merged',0)*100,2)) for r in rows])
    return report


if __name__=='__main__':
    root,packed = map(Path,sys.argv[1:])
    save(root/'summary.json',summary(root,packed))
