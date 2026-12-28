"""Evaluate selected questions on R378 bank tables only after acquisition."""
import json
from pathlib import Path
import sys
from r373_distance import summarize

if __name__=='__main__':
    print(json.dumps(summarize(Path(sys.argv[1]),'MNJST'),indent=2))
