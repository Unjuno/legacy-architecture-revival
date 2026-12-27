"""Post hoc partition by whether generated legality excludes the target."""
from collections import Counter
import json
from pathlib import Path
import sys

counts = Counter()
with open('results/r327_retry/tasks.jsonl') as src,(Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for old,r in zip(map(json.loads,src),map(json.loads,f),strict=True):
        for j,target in enumerate(old['gold'][0]):
            n = len({0,*r['GG'][:j]})
            forced = n<min(5,max((j+1)//2+1,5-(9-j)))
            legal = target==n if forced else target<=n
            if not legal:
                assert r['GG'][j]!=target and r['TG'][j]!=target
            key = 'excluded' if not legal else 'allowed'
            counts[key] += 1
            for arm in ('GG','TG','GT','TT'):
                counts[key+'_'+arm] += int(r[arm][j]==target)
print(json.dumps(counts,indent=2))
