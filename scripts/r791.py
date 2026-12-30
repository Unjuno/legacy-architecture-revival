"""Parity audit with all supports and position-count oracle."""
from r789 import design, facts, SHAPES, PAIRS, known, distinct, propose_collisions, recover
from r786 import bags, Path, sys, json
from experiments.faustus_minimal.collision_sensor import make_sensor


def run():
    stock = make_sensor(known())
    inputs = [facts(b) for b in bags[5]]
    for accepted in inputs:
        for items in (accepted[0],accepted[0][::-1]):
            case = {0:items}
            assert stock(case)==(distinct(propose_collisions(case))>=5)
    for bad in ({},{0:[],1:[]},facts([0]*4),{0:[(0,SHAPES[0],())]*5}):
        try:
            stock(bad)
        except ValueError:
            continue
        raise AssertionError('invalid sensor request')
    mask = sum(1<<PAIRS.index((SHAPES.index(a),SHAPES.index(b))) for a,b,_ in known())
    for flip in range(-1,31):
        calls = []
        def read(i):
            calls.append(i)
            return stock(facts(design[i])) ^ (len(calls)-1==flip)
        assert recover(read)==mask
    # Shape multiplicities, independent of the sensor's loop over marker pairs.
    contributions = [[b.count(x)*b.count(y) if x!=y else b.count(x)*(b.count(x)-1)//2
                      for b in bags[5]] for x,y in PAIRS]
    positives = []
    for support in range(32768):
        slots = [i for i in range(15) if support>>i&1]
        table = [(SHAPES[PAIRS[i][0]],SHAPES[PAIRS[i][1]],('a','b')) for i in slots]
        sensor = make_sensor(table)
        answers = [sensor(case) for case in inputs]
        expected = [sum(contributions[i][j] for i in slots)>=5 for j in range(126)]
        assert answers==expected
        positives.append(sum(answers))
    return dict(stock_mask=mask,stock_order_checks=252,flip_cases=32,invalid=4,
                comparisons=len(inputs)*len(positives),positive_counts=positives)


if __name__=='__main__':
    result = run()
    print(result['comparisons'])
    with Path(sys.argv[1]).open('x') as f:
        print(json.dumps(result),file=f)
