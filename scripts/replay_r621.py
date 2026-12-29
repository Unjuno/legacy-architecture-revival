"""Acquire immutable artifacts outside git, then replay R61 development facts."""
from pathlib import Path
import subprocess
import sys
from r621 import archive,old,ROOT
from experiments.r61_faustus_transfer import h2_dev as h

def replay(model,aligned=True):
    if model.resolve().is_relative_to(ROOT):
        raise ValueError('keep model outside repository')
    manifest = h.json.loads(h.MODEL_MANIFEST.read_text())
    for a in manifest['artifacts']:
        path = model/a['path']
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            url = f"https://huggingface.co/{manifest['model_id']}/resolve/{manifest['immutable_revision']}/{a['path']}"
            subprocess.run(['curl','-fsSL',url,'-o',str(path)],check=True)
        assert h.sha(path)==a['sha256']
    facts = [f for s in h.read(old/'data/development.jsonl') for f in s['facts']]
    # Original encoder saw train and development in one sequence.
    training = [f['text'] for s in h.read(old/'data/train.jsonl') for f in s['facts']]
    offset = len(training)%32 if aligned else 0
    prefix = training[-offset:] if offset else []
    x = h.embed(prefix+[f['text'] for f in facts],model)[0][offset:]
    for seed in h.SEEDS:
        clf = h.joblib.load(archive/f'seed_{seed}/teacher.joblib')
        ref = {r['fact_id']:r['B'] for r in h.read(archive/'fact_predictions.jsonl') if r['seed']==seed}
        misses = sum(int(ref[f['fact_id']]!=v) for f,v in zip(facts,clf.predict(x),strict=True))
        print(seed,len(facts),misses)


if __name__=='__main__':
    replay(Path(sys.argv[1]),sys.argv[2:]!=['standalone'])
