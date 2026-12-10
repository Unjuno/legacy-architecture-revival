#!/usr/bin/env python3
"""Create a non-overwriting R86 report with throughput units corrected from raw runs."""
from __future__ import annotations
import argparse, copy, hashlib, json
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--benchmark', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit(f'refusing existing corrected report: {args.out}')
    original = json.loads(args.report.read_text())
    benchmark = json.loads((args.benchmark / 'benchmark_report.json').read_text())
    if benchmark.get('status') != 'ROUTE_TIMING_COMPLETE_UNSCORED':
        raise ValueError('complete raw benchmark required')
    if len(benchmark.get('runs', [])) != 112:
        raise ValueError('expected 112 raw worker reports')
    corrected = copy.deepcopy(original)
    for q in (1, 16, 64, 256):
        marker = [r for r in benchmark['runs'] if r['route'] == 'marker' and r['q'] == q]
        gnn = [r for r in benchmark['runs'] if r['route'] == 'gnn' and r['q'] == q]
        marker_ns = sum(r['request_total_ns'] for r in marker)
        gnn_ns = sum(r['request_total_ns'] for r in gnn)
        if len(marker) != 7 or len(gnn) != 21 or marker_ns <= 0 or gnn_ns <= 0:
            raise ValueError(f'incomplete raw runs for Q={q}')
        corrected['speed_gnn_over_marker'][str(q)]['marker_throughput_qps'] = q * 1000 * 7 * 1e9 / marker_ns
        corrected['speed_gnn_over_marker'][str(q)]['gnn_seed_macro_throughput_qps'] = q * 1000 * 7 * 3 * 1e9 / gnn_ns
    corrected['throughput_unit_correction'] = {
        'source_report_sha256': sha(args.report),
        'benchmark_report_sha256': sha(args.benchmark / 'benchmark_report.json'),
        'method': 'Recompute queries per second from raw request_total_ns converted from nanoseconds to seconds; macro GNN rate divides total queries by all 3 seeds and 7 repeats.',
        'decision_or_gate_changed': False,
        'original_report_preserved': True,
    }
    args.out.write_text(json.dumps(corrected, indent=2, sort_keys=True) + '\n')
    print(json.dumps({q: {
        'marker_throughput_qps': corrected['speed_gnn_over_marker'][q]['marker_throughput_qps'],
        'gnn_seed_macro_throughput_qps': corrected['speed_gnn_over_marker'][q]['gnn_seed_macro_throughput_qps'],
    } for q in ('1', '16', '64', '256')}, indent=2))


if __name__ == '__main__':
    main()
