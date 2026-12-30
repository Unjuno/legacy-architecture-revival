"""Enumerate complete and masked train/test intersections."""
from r839 import families,Path,sys,json
from collections import Counter


def audit(root):
    groups = families()
    train = {x for g in groups[:17] for x in g}
    majority = int(2*sum(map(sum,train))>=10*len(train))
    counts = Counter()
    lookup = {}
    for family,g in enumerate(groups[21:],21):
        for x in g:
            assert x not in train
            for j in range(10):
                alt = x[:j]+(1-x[j],)+x[j+1:]
                supported = alt in train
                prediction = alt[j] if supported else majority
                lookup[x,j] = (supported,prediction)
                w = 1/(120*len(g))
                counts['support_mass'] += w*supported
                counts['conditional'] += w*(prediction==x[j])
                counts['global'] += w*(majority==x[j])
    assert len(lookup)==2870
    for row in map(json.loads,(root/'runs.jsonl').read_text().splitlines()):
        j = row['j']
        supported,prediction = lookup[tuple(row['x']),j]
        key = 'supported' if supported else 'absent'
        counts[key] += 1
        counts[key+'_agree'] += row['direct'][0][j]==prediction
        counts[key+'_correct'] += row['direct'][0][j]==row['x'][j]
    return dict(counts,status='PASS' if counts['global']-counts['conditional']>=.05 else 'FAIL')


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'support.json').open('x') as f:
        print(json.dumps(audit(root),indent=2),file=f)
