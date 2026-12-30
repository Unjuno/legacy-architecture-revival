"""Replay the six linear arms against the registered full-data comparator."""
from check_r896 import audit,Path,sys,json

if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root,897)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
