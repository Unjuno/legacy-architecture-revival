"""Data-free 16k-pair / five-seed CPU resource projection; never reads benchmark data."""
from __future__ import annotations
import hashlib, json, os, platform, random, resource, time
from pathlib import Path
import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from transformers import AutoModel, AutoTokenizer

MODEL_DIR = Path('/tmp/legacy-minilm-1110a243')
REVISION = '1110a243fdf4706b3f48f1d95db1a4f5529b4d41'
WEIGHT_SHA = '53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db'
PAIRS = 16_000
SEEDS = (7301, 7302, 7303, 7304, 7305)
MAX_LENGTH = 128
BATCH = 32

NOUNS = 'acorn artist basket captain desert engine farmer garden harbor island jacket kitten lantern market needle orchard planet quartz river saddle temple umbrella valley window xylophone yogurt zephyr'.split()
VERBS = 'visited measured collected described repaired observed carried designed explored followed compared noticed recorded'.split()


def make_examples(count, seed):
    rng = random.Random(seed)
    out = []
    for i in range(count):
        left, right = rng.choice(NOUNS), rng.choice(NOUNS)
        verb = rng.choice(VERBS)
        a = f'Yesterday the {left} group {verb} several old objects near the northern location during the annual science meeting number {i}.'
        b = f'This morning the {right} team {verb} many unusual items beside the quiet space before the public history lecture number {i}.'
        out.extend(((a, left), (b, right)))
    return out


def target_offsets(text, target):
    start = text.casefold().find(target.casefold())
    if start < 0 or text.casefold().find(target.casefold(), start + 1) >= 0:
        raise ValueError('synthetic target does not occur exactly once')
    return start, start + len(target)


def main():
    os.environ.update(OMP_NUM_THREADS='5', OPENBLAS_NUM_THREADS='5', MKL_NUM_THREADS='5')
    torch.set_num_threads(5)
    torch.set_num_interop_threads(1)
    weight = MODEL_DIR / 'model.safetensors'
    digest = hashlib.sha256(weight.read_bytes()).hexdigest()
    if digest != WEIGHT_SHA:
        raise RuntimeError('pinned MiniLM hash mismatch')
    wall0 = time.perf_counter()
    load0 = time.perf_counter()
    tok = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True, use_fast=True)
    model = AutoModel.from_pretrained(MODEL_DIR, local_files_only=True, use_safetensors=True).eval().cpu()
    load_s = time.perf_counter() - load0
    records = make_examples(PAIRS, 80422)
    x = np.empty((len(records), 384), dtype=np.float32)
    feature0 = time.perf_counter()
    with torch.inference_mode():
        for lo in range(0, len(records), BATCH):
            block = records[lo:lo+BATCH]
            texts = [r[0] for r in block]
            enc = tok(texts, return_offsets_mapping=True, padding=True, truncation=True,
                      max_length=MAX_LENGTH, return_tensors='pt')
            offsets = enc.pop('offset_mapping').numpy()
            hidden = model(**enc).last_hidden_state.cpu().numpy()
            for j, (text, target) in enumerate(block):
                a, b = target_offsets(text, target)
                mask = (offsets[j,:,0] < b) & (offsets[j,:,1] > a)
                if not mask.any():
                    raise RuntimeError('target subword not represented')
                x[lo+j] = hidden[j,mask].mean(axis=0)
    features_s = time.perf_counter() - feature0
    paired = x.reshape(PAIRS, 2, 384).reshape(PAIRS, 768)
    if not np.isfinite(paired).all():
        raise RuntimeError('non-finite features')
    cache_sha = hashlib.sha256(paired.tobytes()).hexdigest()
    fit_rows = []
    fit0 = time.perf_counter()
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        y = np.tile(np.array([0,1], dtype=np.int8), PAIRS//2)
        rng.shuffle(y)
        t0 = time.perf_counter()
        clf = LogisticRegression(solver='lbfgs', max_iter=2_000, tol=1e-4, C=1.0,
                                 random_state=seed)
        clf.fit(paired, y)
        fit_rows.append({'seed':seed,'fit_seconds':time.perf_counter()-t0,
                         'iterations':clf.n_iter_.tolist(), 'converged_before_cap':bool(clf.n_iter_[0] < 2_000),
                         'coefficients_finite':bool(np.isfinite(clf.coef_).all()),
                         'parameter_count':int(clf.coef_.size + clf.intercept_.size)})
    fits_s = time.perf_counter()-fit0
    total_s = time.perf_counter()-wall0
    out = {'status':'PASS_RESOURCE_PROJECTION_ONLY' if total_s < 3600 and len(fit_rows)==5 else 'FAIL_RESOURCE_PROJECTION',
           'registered_plan':'research/NATLOG_WHIC_RESOURCE_PROJECTION_AMENDMENT_001_20261210.md',
           'benchmark_data_accessed':False,'rows':PAIRS,'contexts':len(records),
           'context_generation_seed':80422,'fit_seeds':list(SEEDS),'sequence_max_length':MAX_LENGTH,
           'batch_contexts':BATCH,'precision':'FP32','device':'CPU','threads':5,
           'model_revision':REVISION,'weight_sha256':digest,'model_load_seconds':load_s,
           'feature_extraction_seconds':features_s,'context_rate_per_second':len(records)/features_s,
           'feature_cache_bytes':int(paired.nbytes),'feature_cache_sha256':cache_sha,
           'five_seed_fit_wall_seconds':fits_s,'fits':fit_rows,'total_wall_seconds':total_s,
           'process_peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
           'environment':{'python':platform.python_version(),'numpy':np.__version__,'torch':torch.__version__,
                          'transformers':__import__('transformers').__version__,
                          'sklearn':__import__('sklearn').__version__,'platform':platform.platform(),
                          'cpu_count':os.cpu_count()},
           'limitations':['synthetic contexts and random labels','not a quality or convergence-on-real-data result',
                          'does not profile the sparse head, parser, WordNet fallback, or held-out score phase']}
    print(json.dumps(out,indent=2,sort_keys=True))

if __name__=='__main__': main()
