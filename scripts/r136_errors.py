"""Descriptive downstream impact of imperfect structures. Run after check_r136."""
import json
import sys
import random
from pathlib import Path
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


def summarize(rows, arm):
    errors = [r[arm] for r in rows if not r[arm]['exact']]
    return dict(errors=len(errors),
                invisible_at_length_64=sum(x['agree']==2**64 for x in errors),
                missed_by_sample=sum(r[arm]['outputs']==r['gold'] for r in rows
                                     if not r[arm]['exact']),
                expected_errors_per_10000=sum(2**64-r[arm]['agree'] for r in rows)*10000/(len(rows)*2**64))


if __name__ == '__main__':
    result = {}
    cat = m.build_catalog()
    for seed in range(13601,13604):
        rows = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
        assert len(rows)==256
        for row in rows:
            rng = random.Random(row['key']+500000000)
            row['gold'] = [m.accepts(*cat[row['target']][:2],''.join(rng.choices('ab',k=64)))
                           for _ in range(64)]
            assert all(not row[a]['exact'] or row[a]['outputs']==row['gold'] for a in ('24','34','48'))
        result[seed] = {arm:summarize(rows,arm) for arm in ('24','34','48')}
    print(json.dumps(result,indent=2))
