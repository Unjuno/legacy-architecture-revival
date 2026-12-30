"""Apply the five-marker one-bit code to the existing FAUSTUS collision stage."""
from r786 import design, PAIRS, facts, Path, sys, json, decode, compile_rules
from r784 import SHAPES, tables, bags, compile_table
from r595 import fixture, tape, collect, acquire, known, propose_collisions, signature


def distinct(events):
    return len({tuple(sorted((r['marker_a'],r['marker_b']))) for r in events})


def observations(program,inputs):
    rows = [program(facts(b)) for b in inputs]
    return list(map(len,rows)),list(map(distinct,rows))


def perturb(root):
    totals = {}
    with (root/'multiplicity.jsonl').open('x') as f:
        for s in range(5):
            bad = 0
            for ids in tables:
                if PAIRS.index((s,s)) not in ids:
                    continue
                program = compile_table(tuple(
                    (SHAPES[a],SHAPES[b],('x','y') if a==b==s else ('x',))
                    for a,b in (PAIRS[i] for i in ids)))
                raw,unique = observations(program,design)
                true = sum(1<<i for i in ids)
                assert decode(unique,5)==true
                wrong = decode(raw,5)
                bad += wrong!=true
                print(json.dumps([s,true,wrong,decode(unique,5)]),file=f)
            totals[s] = bad
    return totals


def events(rows):
    return {signature(r)[:-1] for r in rows}


def run(root):
    assert acquire()==known()
    truth = sum(1<<PAIRS.index((SHAPES.index(a),SHAPES.index(b))) for a,b,_ in known())
    raw,unique = observations(propose_collisions,design)
    assert observations(propose_collisions,bags[5])[1]==[
        len(compile_rules([i for i in range(15) if truth>>i&1])(facts(b))) for b in bags[5]]
    masks = dict(any=decode(raw,1),raw=decode(raw,5),distinct=decode(unique,5),
                 isolated=decode(observations(propose_collisions,PAIRS)[0],1))
    programs = {k:compile_rules([i for i in range(15) if mask>>i&1]) for k,mask in masks.items()}
    programs['labeled'] = compile_table(acquire())
    summaries = {k:[0,0,0] for k in programs}
    with (root/'graphs.jsonl').open('x') as f:
        for seed in range(78701,78713):
            for kind,inputs in [('copies',fixture(seed,0,3)),('dense',tape(seed,0,64,32))]:
                ref = collect(inputs,'stock')[0]
                assert len(ref)==16
                for j,(items,expected) in enumerate(ref):
                    target = events(expected)
                    row = dict(seed=seed,kind=kind,j=j,total=len(target))
                    for k,program in programs.items():
                        result = program(dict(items))
                        if k=='labeled':
                            assert result==expected
                        pred = events(result)
                        counts = [len(pred-target),len(target-pred),int(pred==target)]
                        row[k] = counts
                        summaries[k] = [a+b for a,b in zip(summaries[k],counts)]
                    print(json.dumps(row),file=f)
    return dict(truth=truth,masks=masks,raw=raw,unique=unique,graphs=summaries,
                perturbation_errors=perturb(root))


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = run(root)
    print(report)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
