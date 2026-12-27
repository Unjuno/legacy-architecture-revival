"""Descriptive transfer accounting across disjoint topology cohorts."""
import json
from pathlib import Path

seen = set()
summary = {}
for cycle in (196,197,198,200):
    folder = Path(f'results/r{cycle}')
    tasks, rows = [list(map(json.loads,(folder/f'{name}.jsonl').open()))
                   for name in ('tasks','scores')]
    assert len(tasks)==len(rows)
    for task,row in zip(tasks,rows):
        topology = tuple(task['gold'][0])
        assert topology not in seen and task['key']==row['key']
        seen.add(topology)
        if row['dominant']:
            assert row['C'][0]==row['D'][0]==row['T'][0] and not row['changed']
    summary[cycle] = dict(tasks=len(rows), ambiguous=sum(1-r['dominant'] for r in rows),
                          changed=sum(r['changed'] for r in rows),
                          direct_exact=sum(r['D_exact'] for r in rows),
                          compiled_exact=sum(r['C_exact'] for r in rows),
                          fixed=sum(r['C_exact']>r['D_exact'] for r in rows),
                          broken=sum(r['C_exact']<r['D_exact'] for r in rows),
                          **{k:int(sum(r[k][0]*64 for r in rows)) for k in 'DTC'})
summary['total'] = {k:sum(row[k] for row in summary.values()) for k in summary[196]}
print(json.dumps(summary,indent=2))
