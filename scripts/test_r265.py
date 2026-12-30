"""Reconstruct the screening population and verify the selected observations."""
import json
from pathlib import Path
import random
import sys

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r263 import excluded, five_targets
from r264 import prepare
from r251_exact import run


def records(path):
    with path.open() as f:
        yield from map(json.loads,f)


root = Path(sys.argv[1])
seen = excluded()
for name in ('r240','r242','r249/tasks','r260','r261','r262','r263'):
    seen.update(tuple(r['gold'][0]) for r in records(Path('results')/name/'runs.jsonl'))
screen = iter(records(root/'screen.jsonl'))
selected = iter(records(root/'selected.jsonl'))
inputs = iter(records(root/'inputs.jsonl'))
meta = json.loads((root/'meta.json').read_text())
report = []
for seed in range(26501,26504):
    stream = five_targets(seed,seen)
    kept = questions = accepted_ns = rejected_ns = 0
    for i in range(8000):
        x = next(screen)
        key = seed*10000+i
        t,mask = next(stream)
        assert x['key']==key and x['gold']==[list(t),mask]
        assert len(x['ns'])==6 and min(x['ns'])>=0 and 48<=x['questions']<=52
        questions += x['questions']
        if not x['n']:
            rejected_ns += sum(x['ns'])
            continue
        accepted_ns += sum(x['ns'])
        r = next(selected)
        model = r['short']
        assert r['gold']==x['gold'] and r['key']==key
        assert model['ns']==x['ns'] and model['total_ns']==sum(x['ns'])
        assert 2<=x['n']==int.from_bytes(bytes.fromhex(model['bank'])[:2],'little')<=16
        assert len(model['trace'])==x['questions']
        rng = random.Random(key)
        target = bytes((*t,mask))
        for q,y in model['trace']:
            assert 0<=q<511 and run(target,bin(q+1)[3:])^int(rng.random()<.05)==y
        assert prepare(r)==next(inputs)
        kept += 1
        if kept==256:
            break
    assert kept==256
    report.append(dict(seed=seed,attempts=i+1,selected=kept,questions=questions,
                       selected_s=accepted_ns/1e9,rejected_s=rejected_ns/1e9))
assert all(next(it,None) is None for it in (screen,selected,inputs))
n = sum(x['attempts'] for x in report)
cost = sum(x['selected_s']+x['rejected_s'] for x in report)
print(json.dumps(dict(blocks=report,attempts=n,fraction=768/n,build_s=cost,
    setup_s=meta['setup_ns']/1e9,elapsed_s=meta['elapsed_ns']/1e9,
    ms_per_selected_including_setup=(cost+meta['setup_ns']/1e9)*1000/768),indent=2))
