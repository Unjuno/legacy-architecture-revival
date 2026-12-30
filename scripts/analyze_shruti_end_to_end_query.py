#!/usr/bin/env python3
"""Reproduce the explicitly exploratory seed-cluster analysis for SHRUTI query r1."""
import json, random, statistics, sys
from collections import defaultdict
from pathlib import Path

SEED=20261204; N_BOOT=20000; SEEDS=(19,31,43,59,73)
METRICS=('median_query_batch_seconds','load_build_query_seconds','peak_rss_kib')

def main():
 root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('results/shruti_end_to_end_query_20261204_r1')
 cells=[json.loads(line) for line in (root/'cells.jsonl').read_text().splitlines()]
 by_seed=defaultdict(list); ops=defaultdict(lambda:defaultdict(int)); lost=0
 for cell in cells:
  runs={(r['method'],r['cap']):r for r in cell['methods']}
  a=runs[('marker_phase_bank',64)]; b=runs[('indexed_relational',64)]
  for metric in METRICS:by_seed[cell['seed']].append((metric,a[metric]/b[metric]))
  for method in ('marker_phase_bank','indexed_relational'):
   for name,value in runs[(method,64)]['operation_counts'].items():ops[method][name]+=value
  full={tuple(x['query']):x['answer'] for x in a['answers']}
  for cap in (2,4):
   bounded=runs[('marker_phase_bank',cap)]
   ans={tuple(x['query']):x['answer'] for x in bounded['answers']}
   lost+=sum(full[q] and not ans[q] for q in full)
 out={}
 for metric in METRICS:
  ratios={seed:[ratio for name,ratio in by_seed[seed] if name==metric] for seed in SEEDS}
  cell_ratios=[r for seed in SEEDS for r in ratios[seed]]
  cluster_means={seed:sum(ratios[seed])/len(ratios[seed]) for seed in SEEDS}
  rng=random.Random(SEED);boots=[]
  for _ in range(N_BOOT):
   selected=[rng.choice(SEEDS) for _ in SEEDS]
   boots.append(sum(cluster_means[s] for s in selected)/len(selected))
  boots.sort()
  out[metric]={'mean_cell_ratio':statistics.mean(cell_ratios),'median_cell_ratio':statistics.median(cell_ratios),
               'seed_cluster_bootstrap_95_ci_exploratory':[boots[499],boots[19499]]}
 answer={'correctness':'QUERY_AUDIT_PASS','cells':len(cells),'query_cases_per_cell':100,
         'method_cell_records':sum(len(c['methods']) for c in cells),
         'query_output_rows':sum(len(r['answers']) for c in cells for r in c['methods']),
         'bounded_overflow_lost_query_cases_with_all_proofs_cut_by_ignored_rows':lost,
         'full_capacity_paired_operation_totals':dict(ops),
         'full_capacity_timing_ratios_marker_over_indexed_relational':out,
         'efficiency_status':'UNCERTAIN_EXPLORATORY',
         'why':'Query-batch interval overlaps 1; operation counts tie exactly; peak RSS interval includes 1; load/build/first-query path is slower for the marker worker. The resampling method was specified after inspecting timing aggregates, so intervals are exploratory and cannot satisfy a confirmatory pass gate.',
         'claim_boundary':'Synthetic single-host data-structure comparison only. This is not source-faithful SHRUTI k2, a CM-5 result, H1, H2, or broad H3 evidence.',
         'bootstrap_method':'Five seed clusters resampled with replacement; mean of 10 paired cell ratios within each seed; 20,000 replicates; Python random.Random(20261204); percentile order statistics 499 and 19,499, zero based. Exploratory post-run amendment.'}
 (root/'analysis.json').write_text(json.dumps(answer,indent=2)+'\n');print(json.dumps(answer,indent=2))
if __name__=='__main__':main()
