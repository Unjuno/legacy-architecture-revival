"""Post hoc exact-recovery opportunity, conditional on the recorded banks."""
from collections import Counter
import json
from pathlib import Path
import sys

counts = Counter()
with (Path(sys.argv[1])/'batches.jsonl').open() as f:
    for batch in map(json.loads,f):
        for r in batch['tasks']:
            edges,mask = r['gold']
            gold = bytes(edges+[mask])
            bank = bytes.fromhex(r['bank'])
            pos = next((i for i in range(r['w']) if bank[12*i+1:12*i+12]==gold),r['w'])
            n,w = r['n'],r['w']
            assert not r['arms']['N']['exact'] or pos<n
            assert not r['arms']['W']['exact'] or pos<r['arms']['W']['size']
            if pos<n:
                counts['narrow'] += 1
            elif pos==w:
                counts['outside_stored_bank'] += 1
            elif w-n<64:
                counts['ineligible'] += 1
            elif pos<n+64:
                counts['added'] += 1
                counts['added_recovered'] += int(r['arms']['W']['exact'])
            else:
                counts['truncated'] += 1
print(json.dumps(counts,indent=2))
