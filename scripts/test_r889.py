"""Exercise all legal rows, including equal-mass ties and repeated supports."""
from r889 import compile_panel,infer_panel,compile_probes,infer
from check_r854 import median


def test_panel():
    for p in (0,.2,.4,.6,.8,.95):
        cache = compile_probes(p)
        compiled = compile_panel(cache,p)
        keys = list(cache)
        assert len(keys)==40
        rows = [[row]*12 for row in keys]
        rows.extend([[keys[(i+j)%40] for j in range(12)] for i in range(40)])
        jobs = [((None,z),None) for z in rows]
        actual = infer_panel(jobs,compiled)
        for z,rules in zip(rows,actual,strict=True):
            opts = [cache[v][0] for v in z]
            assert rules==median(opts,p)==infer(z,p,cache,False)[0]


if __name__=='__main__':
    test_panel()
