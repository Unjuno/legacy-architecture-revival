"""Data-free CPU resource profile for the NatLog draft's linear heads."""
from __future__ import annotations

import json
import os
import platform
import random
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

SEEDS = (7301, 7302, 7303, 7304, 7305)
N = 12_000
D = 384


def dense_fit(seed):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((N, D), dtype=np.float32)
    y = np.tile(np.array([0, 1], dtype=np.int8), N // 2)
    rng.shuffle(y)
    start = time.perf_counter()
    model = LogisticRegression(solver="lbfgs", max_iter=200, C=1.0, random_state=seed)
    model.fit(x, y)
    return {"seed": seed, "seconds": time.perf_counter() - start,
            "n_iter": model.n_iter_.tolist(), "coef_finite": bool(np.isfinite(model.coef_).all()),
            "rows": N, "dimensions": D, "feature_bytes": int(x.nbytes)}


def sparse_fit(seed):
    rng = random.Random(seed)
    vocab = [f"tok{i}" for i in range(4000)]
    rows = []
    labels = []
    for i in range(N):
        left = " ".join(rng.choices(vocab, k=20))
        right = " ".join(rng.choices(vocab, k=20))
        lt, rt = f"target{rng.randrange(500)}", f"target{rng.randrange(500)}"
        rows.append(f"{lt} {left} [SEP] {rt} {right}")
        labels.append(i & 1)
    start = time.perf_counter()
    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=50_000),
        LogisticRegression(solver="lbfgs", max_iter=200, C=1.0, random_state=seed),
    )
    model.fit(rows, labels)
    elapsed = time.perf_counter() - start
    vec = model.named_steps["tfidfvectorizer"]
    clf = model.named_steps["logisticregression"]
    return {"seed": seed, "seconds": elapsed, "vocabulary_size": len(vec.vocabulary_),
            "n_iter": clf.n_iter_.tolist(), "coef_finite": bool(np.isfinite(clf.coef_).all()),
            "rows": N, "nnz": int(model.named_steps["tfidfvectorizer"].transform(rows).nnz)}


def lookup_profile():
    rng = random.Random(99173)
    out = []
    for size in (10_000, 100_000, 1_000_000):
        left = set(range(size))
        right = set(range(size + size // 2))
        queries = [(rng.randrange(size), rng.randrange(size + size // 2)) for _ in range(2000)]
        start = time.perf_counter()
        hits = sum(a in left and b in right for a, b in queries)
        seconds = time.perf_counter() - start
        out.append({"entries_left": size, "entries_right": len(right), "queries": len(queries),
                    "seconds": seconds, "queries_per_second": len(queries) / seconds,
                    "hits": hits, "approx_container_bytes": sys.getsizeof(left) + sys.getsizeof(right)})
    return out


def parser_worker():
    import spacy
    from experiments.natlog_h1.dependency_scope import DepToken, target_polarity
    from experiments.natlog_h1.token_alignment import align
    load_start = time.perf_counter()
    nlp = spacy.load("en_core_web_sm")
    load_seconds = time.perf_counter() - load_start
    pairs = (("Some dog barks.", "Some animal barks."),
             ("Every dog barks.", "Every animal barks."))
    timings = []
    for repeat in range(20):
        for p, h in pairs:
            start = time.perf_counter()
            pd, hd = nlp(p), nlp(h)
            pt = next(t for t in pd if t.text == "dog")
            toks = [DepToken(t.i, t.text, t.lemma_.lower(), t.pos_, t.dep_, None if t.dep_ == "ROOT" else t.head.i) for t in pd]
            pol = target_polarity(toks, pt.i)
            align([t.lemma_ for t in pd], [t.lemma_ for t in hd])
            timings.append({"repeat": repeat, "seconds": time.perf_counter() - start, "polarity": pol.polarity.value})
    return {"spacy_version": spacy.__version__, "model_load_seconds": load_seconds,
            "warm_case_count": len(timings), "warm_cases": timings,
            "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def main():
    mode = sys.argv[1]
    if mode == "dense-fit":
        row = dense_fit(int(sys.argv[2]))
        row["process_peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(json.dumps(row, sort_keys=True))
        return
    if mode == "sparse-fit":
        row = sparse_fit(int(sys.argv[2]))
        row["process_peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(json.dumps(row, sort_keys=True))
        return
    if mode == "lookup":
        print(json.dumps({"lookup": lookup_profile(),
                          "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}, sort_keys=True))
        return
    if mode == "parser-worker":
        print(json.dumps(parser_worker(), sort_keys=True))
        return
    os.environ["OMP_NUM_THREADS"] = "5"
    os.environ["OPENBLAS_NUM_THREADS"] = "5"
    os.environ["MKL_NUM_THREADS"] = "5"
    result = {"environment": {"python": platform.python_version(), "platform": platform.platform(),
                               "cpu_count": os.cpu_count(), "threads": 5,
                               "numpy": np.__version__},
              "dense_fits": [], "sparse_fits": []}
    for seed in SEEDS:
        result["dense_fits"].append(dense_fit(seed))
    for seed in SEEDS:
        result["sparse_fits"].append(sparse_fit(seed))
    result["lexical_set_lookup"] = lookup_profile()
    result["process_usage"] = {"peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                               "user_cpu_seconds": resource.getrusage(resource.RUSAGE_SELF).ru_utime,
                               "system_cpu_seconds": resource.getrusage(resource.RUSAGE_SELF).ru_stime}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
