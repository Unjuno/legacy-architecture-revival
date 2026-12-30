"""Structural and arithmetic audit for the data-free NatLog resource projection."""
import json
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[2]
RESULT = ROOT / 'results/natlog_minilm_resource_projection_20261210_attempt002/raw_output.json'
RUNNER = ROOT / 'experiments/natlog_h1/run_minilm_resource_projection_attempt002.py'
PLAN = ROOT / 'research/NATLOG_WHIC_RESOURCE_PROJECTION_AMENDMENT_001_20261210.md'


def main():
    d = json.loads(RESULT.read_text())
    assert d['status'] == 'PASS_RESOURCE_PROJECTION_ONLY'
    assert d['benchmark_data_accessed'] is False
    assert d['rows'] == 16_000 and d['contexts'] == 32_000
    assert d['feature_cache_bytes'] == 16_000 * 768 * 4
    assert len(d['fits']) == 5 and len({r['seed'] for r in d['fits']}) == 5
    assert all(r['converged_before_cap'] and r['coefficients_finite'] for r in d['fits'])
    assert abs(sum(r['fit_seconds'] for r in d['fits']) - d['five_seed_fit_wall_seconds']) < .02
    assert d['total_wall_seconds'] < 3600
    full_pair_estimate = d['rows'] / (d['feature_extraction_seconds'] / d['rows'])
    test_pairs_estimate = 5_695 / (d['rows'] / d['feature_extraction_seconds'])
    out = {
        'status':'PASS_STRUCTURAL_AND_ARITHMETIC_REPLAY',
        'plan_sha256':hashlib.sha256(PLAN.read_bytes()).hexdigest(),
        'runner_sha256':hashlib.sha256(RUNNER.read_bytes()).hexdigest(),
        'raw_output_sha256':hashlib.sha256(RESULT.read_bytes()).hexdigest(),
        'five_fit_seconds_sum_matches_reported':True,
        'feature_bytes_matches_16000x768xfloat32':True,
        'all_five_synthetic_heads_converged':True,
        'synthetic_workload_total_seconds':d['total_wall_seconds'],
        'test_phase_5695_pair_feature_projection_seconds':test_pairs_estimate,
        'train_dev_plus_test_feature_and_fit_projection_seconds':d['total_wall_seconds'] + test_pairs_estimate,
        'limitations':['arithmetic checks only; no independent model reimplementation',
                       'linear test-phase projection assumes synthetic throughput transfers',
                       'does not verify convergence or cost on benchmark labels']
    }
    print(json.dumps(out,indent=2,sort_keys=True))

if __name__ == '__main__': main()
