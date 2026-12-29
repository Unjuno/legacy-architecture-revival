"""Fresh R523 replication with the direct index control."""
from pathlib import Path
import sys
import r522
import r523


def summarize(rows):
    result = r523.summarize(rows)
    v = result['cells']['8-0-8']['vector_mask']
    result['status'] = 'PASS' if v[1]>=2 else 'FAIL' if v[3]<2 else 'UNCERTAIN'
    return result


if __name__=='__main__':
    r522.run(Path(sys.argv[1]),sys.argv[2],52701,summarize)
