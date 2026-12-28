"""Regression check for the shared R427–R429 accounting paths."""
import json
from pathlib import Path
from check_r427 import report, read
from r429 import analyze


if __name__=='__main__':
    for n in (427,428,429):
        root = Path(f'results/r{n}')
        actual = analyze(root) if n==429 else report(root,n==428)
        assert json.loads(json.dumps(actual))==read(root/'summary.json')
        print(n,'unchanged')
