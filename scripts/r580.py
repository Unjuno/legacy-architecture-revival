"""Independent packed duel comparison against the lower-overhead scan."""
from pathlib import Path
import sys
from r578 import run,draw,summary as compare
from r579 import builder

arms = ['scan','packed','cached']


def summary(blocks,methods):
    # R578 computes the cached contrast first and prefix contrast last.
    adapted = [dict(b,duel=b['packed']) for b in blocks]
    results = compare(adapted,['scan','duel','cached'])
    results['packed'] = results.pop('duel')
    a,b = results['cached']['margin_ns'],results['cached']['saved']
    results['status'] = 'FAIL' if a[2]<0 or b[2]<2 else 'PASS' if a[0]>=0 and b[0]>=2 else 'UNCERTAIN'
    return results


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r575 import audit
        audit(Path(sys.argv[1]),580,arms,builder,draw,summary)
    else:
        run(Path(sys.argv[1]),580,arms,builder,summary)
