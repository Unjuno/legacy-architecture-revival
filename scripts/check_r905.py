"""Validate midpoint by equivalent independent uniform posterior."""
from check_r904 import audit,Path,sys,json

if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root,905)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
