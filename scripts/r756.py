from r754 import build, reject, Path, json, sys

root = Path(sys.argv[1])
with (root/'r756/search.jsonl').open('x') as f:
    for line in (root/'r755/search.jsonl').read_text().splitlines():
        proposal = json.loads(line)
        spine = proposal['spine'][:11]
        if not spine:
            continue
        row, tree = build(16, False, reject, spine)
        if row['status'] == 'FAIL':
            row['status'] = 'SPINE_FAIL'
        print(proposal['seed'], row, flush=True)
        print(json.dumps(dict(row,seed=proposal['seed'],spine=spine,tree=tree)),file=f,flush=True)
        if tree is not None:
            break
