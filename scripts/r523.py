"""R523 adds parallel filtering as the final job index at each width."""
from pathlib import Path
import json
import sys
import r522


def summarize(rows):
    base = r522.report(rows)
    for key,cell in base['cells'].items():
        w,s,u = map(int,key.split('-'))
        m = 4 if w==8 else 3
        def stats(v):
            v = sorted(v)
            return [v[i] for i in (0,8,15,22,30)]
        cell['ns'].append(stats([r[w,m,s,u]/512 for r in rows]))
        cell['table_mask'] = stats([r[w,2,s,u]/r[w,m,s,u] for r in rows])
        if w==8:
            cell['vector_mask'] = stats([r[w,3,s,u]/r[w,m,s,u] for r in rows])
    gates = [base['cells'][f'{w}-0-8']['table_mask'] for w in (16,32,64)]
    base['status'] = 'PASS' if all(v[1]>=2 for v in gates) else 'FAIL' if any(v[3]<2 for v in gates) else 'UNCERTAIN'
    return base


if __name__=='__main__':
    r522.run(Path(sys.argv[1]),sys.argv[2],52301,summarize)
