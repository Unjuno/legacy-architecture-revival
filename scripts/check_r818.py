"""Time and traced peak joint gate."""
from r818 import Path,sys,json,stream,execute,choose,frozen,arms
from check_r817 import analyze


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = analyze(root,stream,frozen,execute,choose,arms,818,['pool_filtered'],.95,memory=True)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
