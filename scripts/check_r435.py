"""Run independent Decimal checks and verify the R434 summary remains reproducible."""
import json
from pathlib import Path
import sys
from check_r434 import audit
from r434 import report
from r435 import SEEDS


if __name__=='__main__':
    previous = Path('results/r434')
    assert json.loads(json.dumps(report(previous)))==json.loads((previous/'summary.json').read_text())
    print(json.dumps(audit(Path(sys.argv[1]),SEEDS,'KHF'),indent=2))
