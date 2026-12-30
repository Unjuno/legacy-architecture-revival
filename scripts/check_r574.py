"""Replay every call and reconstruct the number of prefixes reached."""
from pathlib import Path
import sys
from check_r572 import audit
from r574 import build,arms,summary,tree_policy


def methods(g,ctx,choose):
    return {m:build(g,m,ctx,choose) for m in arms}


def checked(rows,meta):
    for row in rows:
        answers = row['vote']['answers']
        assert answers==row['lazy']['answers']==row['eager']['answers']
        size = tree_policy(row['group'],True).size()
        assert row['eager']['nodes']==[size,size]
        for k,n in enumerate([1,90]):
            seen = {tuple(log[:i]) for _,log in answers[:n] for i in range(len(log)+1)}
            assert len(seen)==row['lazy']['nodes'][k]<=size
    return summary(rows,meta)


if __name__=='__main__':
    audit(Path(sys.argv[1]),574,custom=methods,summarize=checked)
