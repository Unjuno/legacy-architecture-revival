"""Audit decoded actions, optimizer warnings and model-free replay."""
from unittest.mock import patch
from copy import deepcopy
import warnings
from r808 import Path,sys,json,fit,validate,execute,stream,builders,sizes
from r798 import truth
from sklearn.neural_network import MLPRegressor


def audit(root):
    table = {(d,b):rows for d,b,rows in json.loads((root/'policy.json').read_text())['entries']}
    validate(table)
    for mutation in ('missing','short','unknown'):
        invalid = deepcopy(table)
        if mutation=='missing':
            del invalid[14,1]
        elif mutation=='short':
            invalid[14,1][0].pop()
        else:
            invalid[14,1][0][0] = 'unsupported'
        try:
            validate(invalid)
        except ValueError:
            continue
        raise AssertionError(mutation)

    logs = []
    original = MLPRegressor.fit

    def tracked(model,x,y):
        with warnings.catch_warnings(record=True) as records:
            warnings.simplefilter('always')
            result = original(model,x,y)
        logs.append(dict(method='assisted' if len(logs)<3 else 'direct',
                         seed=model.random_state,iterations=model.n_iter_,
                         warnings=[str(w.message).splitlines()[0] for w in records]))
        return result

    with patch.object(MLPRegressor,'fit',tracked):
        assert fit()==table
    calls = 0
    with patch.object(MLPRegressor,'predict',side_effect=AssertionError) as predict:
        for _,g,o,q in stream():
            expected = truth(g,o,q)
            for k in sizes:
                for m in builders:
                    assert execute(m,g,o,q[:k],table)==expected[:k]
                    calls += 1
        predict.assert_not_called()
    return dict(refit=logs,checked=calls,predict_calls=predict.call_count)


if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
