"""R662 independent primal reference and unmatched reconstruction control."""
from pathlib import Path
import sys
import numpy as np
from r661 import coefficients
from check_r661 import save


def grid():
    for seed in range(66201,66204):
        rng = np.random.default_rng(seed)
        x,a,y,z = [rng.normal(3,1,shape) for shape in [(30,8),(30,5),(30,4),(10,8)]]
        x[:,7] = x[:,0]
        z[:,7] = z[:,0]
        xc = x-x.mean(0)
        for lam in [.01,.1,1.]:
            for beta in [.5,2.,5.]:
                for mu in [lam,3*lam]:
                    d,*_ = coefficients(x@x.T,a,y,lam,mu,beta)
                    w = np.linalg.solve(xc.T@xc+lam*np.eye(8),xc.T@(y-y.mean(0)))
                    dual = abs(d['direct']-d['student']).max()
                    scores = abs((z-x.mean(0))@(w-xc.T@d['student'])).max()
                    if lam==mu:
                        assert dual<1e-7 and scores<1e-8
                    yield dict(seed=seed,lam=lam,beta=beta,mu=mu,dual=dual,scores=scores)


if __name__=='__main__':
    rows = list(grid())
    assert any(r['lam']!=r['mu'] and r['scores']>1e-5 for r in rows)
    save(Path(sys.argv[1]),rows)
