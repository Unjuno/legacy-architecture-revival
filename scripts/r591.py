"""Dense confirmation of FIFO discovery-time reservation."""
import json,sys
from pathlib import Path
from r590 import run,factory,counts
from r589 import tape

args = (591,['late','early'],('late',),'early',factory,tape,[64],24,4,5)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if sys.argv[2:]==['check']:
        from check_r589 import audit
        audit(root,*args)
        archived = list(map(json.loads,(root/'queue.jsonl').read_text().splitlines()))
        assert archived==list(counts(root))
        for row in archived:
            assert all(a<=b for (a,_),(b,_) in zip(row['early'],row['late'],strict=True))
    else:
        run(root,*args)
        with (root/'queue.jsonl').open('x') as f:
            for row in counts(root):
                print(json.dumps(row),file=f)
