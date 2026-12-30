"""Run the R887 pairwise verifier on full-batch records."""
from check_r887 import audit,Path,sys,json
from r889 import arms

if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root,889,arms)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
