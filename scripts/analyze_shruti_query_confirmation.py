#!/usr/bin/env python3
"""Run the preregistered seed-cluster bootstrap for query confirmation r1."""
import json,random,statistics,sys
from collections import defaultdict
from pathlib import Path

SEEDS=(107,211,307,401,503);N_BOOT=20000;BOOT_SEED=20261205
METRICS=('complete_path_seconds','median_query_batch_seconds','peak_rss_kib')

def main():
 root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('results/shruti_query_confirmation_20261204_r1')
 verification=json.loads((root/'verification_final.json').read_text())
 cells=[json.loads(l) for l in (root/'cells.jsonl').read_text().splitlines()]
 ratios={m:defaultdict(list) for m in METRICS};ops=defaultdict(lambda:defaultdict(int));paired=[]
 for c in cells:
  methods={x['method']:x for x in c['methods']};phase=methods['phase_coded'];base=methods['indexed_tuple']
  rec={'cell_id':c['cell_id'],'seed':c['seed'],'k':c['k'],'stratum':c['stratum']}
  for m in METRICS:
   q=phase[m]/base[m];ratios[m][c['seed']].append(q);rec[m+'_ratio']=q
  for method,row in methods.items():
   for k,v in row['operation_counts'].items():ops[method][k]+=v
  paired.append(rec)
 stats={}
 for metric in METRICS:
  cluster_means={seed:sum(ratios[metric][seed])/len(ratios[metric][seed]) for seed in SEEDS}
  rng=random.Random(BOOT_SEED);samples=[]
  for _ in range(N_BOOT):
   selected=[rng.choice(SEEDS) for _ in SEEDS]
   samples.append(sum(cluster_means[s] for s in selected)/len(selected))
  samples.sort();cell=[v for s in SEEDS for v in ratios[metric][s]]
  stats[metric]={'mean_cell_ratio':statistics.mean(cell),'median_cell_ratio':statistics.median(cell),
   'mean_seed_cluster_ratio':statistics.mean(cluster_means.values()),
   'seed_cluster_bootstrap_95_ci':[samples[499],samples[19499]],
   'seed_cluster_means':{str(k):v for k,v in cluster_means.items()}}
 primary=stats['complete_path_seconds']['seed_cluster_bootstrap_95_ci'];rss=stats['peak_rss_kib']['seed_cluster_bootstrap_95_ci']
 if verification['status']!='QUERY_AUDIT_PASS':decision='FAIL_NARROW_SCREEN'
 elif primary[1]<1.0 and rss[1]<=1.0:decision='PASS_NARROW_SCREEN'
 elif primary[0]>1.0:decision='FAIL_NARROW_SCREEN'
 else:decision='UNCERTAIN'
 result={'status':decision,'correctness':verification['status'],'cells':len(cells),'query_cases':len(cells)*500,
  'paired_operation_totals':dict(ops),'ratios_phase_coded_over_indexed_tuple':stats,
  'bootstrap':{'unit':'seed cluster; 8 cells per seed (4 k values × 2 strata)','replicates':N_BOOT,
   'python_rng':'random.Random(20261205)','interval':'percentile order statistics 499 and 19,499 (zero-based)'},
  'decision_rule':'PASS only if complete-path 95% upper ratio <1.0, exact parity, and peak-RSS 95% upper ratio <=1.0; FAIL if complete-path lower ratio >1.0 or correctness failure; otherwise UNCERTAIN.',
  'boundary':'Synthetic single-host join data structure comparison; not source-faithful SHRUTI, H1/H2, or broad H3.'}
 (root/'paired_ratios.json').write_text(json.dumps(paired,indent=2)+'\n')
 (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
