"""Paired representation ablation, retaining the old head for replay verification."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import joblib
import numpy as np
from scipy.stats import t
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from r634 import select
from r621 import teacher,heads,ROOT


def collect(source,model,cache):
    batches = select(source)
    runs = list(map(json.loads,(ROOT/'results/r634/scores.jsonl').read_text().splitlines()))
    head = joblib.load(heads/'teacher.joblib')
    start = now()
    encode = teacher(model,embeddings=True)
    load = now()-start
    times,features = [],[]
    for b,r in zip(batches,runs,strict=True):
        assert [v[0] for v in b]==r['ids']
        start = now()
        x = encode([dict(text=text) for _,text,_ in b])
        times.append(now()-start)
        assert np.allclose(head.predict_proba(x),r['scores'],rtol=1e-6,atol=1e-8)
        features.append(x)
    with cache.open('xb') as f:
        np.savez(f,x=np.vstack(features),ns=times,load=load)


if __name__=='__main__':
    collect(*map(Path,sys.argv[1:]))
