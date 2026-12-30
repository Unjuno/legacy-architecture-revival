"""Test tuple storage on graphs outside the byte ID domain."""
from r828 import Path,sys,json,measure,profile,panel,builder
from check_r828 import verify,analyze

arms = ('list','tuple')


def cases():
    return panel(83001,384)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        result = analyze(*verify(root,cases,arms,builder),830,arms)
        with (root/'summary.json').open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    else:
        measure(root,cases,arms,builder,830,(16,))
        profile(root,cases,arms,builder)
