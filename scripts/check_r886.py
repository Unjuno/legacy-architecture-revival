"""Apply the same independent enumeration to the compiled experiment."""
from check_r885 import audit,Path,sys,json
from r886 import arms

if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root,arms,886)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
