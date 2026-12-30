"""Replay prior swaps using common R902 marginal checks."""
from check_r902 import audit,Path,sys,json
from r903 import arms

if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root,903,arms)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
