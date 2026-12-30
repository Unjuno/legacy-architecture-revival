"""Describe how much of the R818 and R819 workloads reached the changed branch."""
from statistics import median,mean
from r818 import Path,json,frozen


def audit(study):
    root = Path(__file__).resolve().parents[1]/'results'/study
    table = frozen()
    assert json.loads((root/'policy.json').read_text())['entries']==[[*x,y] for x,y in table.items()]
    groups = {'changed':[], 'unchanged':[]}
    for row in map(json.loads,(root/'runs.jsonl').read_text().splitlines()):
        _,d,n,b,*_ = row['key']
        for i,k in enumerate(('1','3','6','24')):
            changed = table[d,n,b,1][i]=='filtered'
            group = groups['changed' if changed else 'unchanged']
            group.append((median(row[k]['pool_filtered'])-median(row[k]['pool_lazy']))/1000)
    return {k:dict(workloads=len(v),mean_saved_us=mean(v)) for k,v in groups.items()}


if __name__=='__main__':
    print(json.dumps({name:audit(name) for name in ('r818','r819')},indent=2))
