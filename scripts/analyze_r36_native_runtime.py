#!/usr/bin/env python3
"""Registered seed-cluster analysis for R36 native runtime state layouts."""
from __future__ import annotations
import argparse, json, random, statistics
from pathlib import Path
SEED = 20261210
DRAWS = 20000

def ci(values, seed):
    rng=random.Random(seed)
    draws=[statistics.mean(values[rng.randrange(len(values))] for _ in values) for _ in range(DRAWS)]
    ordered=sorted(draws)
    return [ordered[499],ordered[19499]],draws

def summary(by_seed, numerator, denominator, field):
    clusters=[]
    for seed, rows in sorted(by_seed.items()):
        if len(rows)!=8: raise ValueError(f'{seed}: expected 8 primary cells')
        clusters.append(statistics.mean(r['methods'][numerator][field]/r['methods'][denominator][field] for r in rows))
    return clusters

def main():
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);a=p.parse_args()
    cells=[json.loads(x) for x in (a.archive/'cells.jsonl').read_text().splitlines()]
    by={}
    for c in cells:
        if c['stratum']=='balanced':by.setdefault(c['seed'],[]).append(c)
    if len(by)!=10:raise ValueError('expected ten seed clusters')
    speed=summary(by,'sequential','asynchronous_bitmap','complete_path_seconds')
    memory=summary(by,'asynchronous_bitmap','sequential','peak_rss_kib')
    speed_ci,speed_draws=ci(speed,SEED);mem_ci,mem_draws=ci(memory,SEED+1)
    if speed_ci[0]>=2 and mem_ci[1]<=1:status='PASS_NARROW_H3'
    elif speed_ci[1]<2:status='FAIL_NARROW_H3'
    else:status='UNCERTAIN'
    hash_speed=summary(by,'sequential','asynchronous_hash','complete_path_seconds')
    hash_memory=summary(by,'asynchronous_hash','sequential','peak_rss_kib')
    bitmap_over_hash_speed=summary(by,'asynchronous_hash','asynchronous_bitmap','complete_path_seconds')
    bitmap_over_hash_memory=summary(by,'asynchronous_bitmap','asynchronous_hash','peak_rss_kib')
    output={'status':status,'hypothesis':'fixed-size bitmap owner state vs indexed sequential H3',
      'primary_unit':'equal mean of eight balanced size-depth-worker cell ratios per seed, ten seed clusters',
      'registered_speed_ratio':'sequential/asynchronous_bitmap complete_path_seconds',
      'speed_ratio_mean':statistics.mean(speed),'speed_ratio_seed_values':speed,'speed_ratio_ci95_percentile':speed_ci,
      'registered_memory_ratio':'asynchronous_bitmap/sequential peak_rss_kib',
      'memory_ratio_mean':statistics.mean(memory),'memory_ratio_seed_values':memory,'memory_ratio_ci95_percentile':mem_ci,
      'hash_diagnostic':{'speed_sequential_over_hash_mean':statistics.mean(hash_speed),'speed_seed_values':hash_speed,
        'memory_hash_over_sequential_mean':statistics.mean(hash_memory),'memory_seed_values':hash_memory,
        'bitmap_over_hash_complete_path_ratio_mean':statistics.mean(bitmap_over_hash_speed),
        'bitmap_over_hash_peak_rss_ratio_mean':statistics.mean(bitmap_over_hash_memory)},
      'bootstrap':{'cluster':'seed','draws':DRAWS,'rng':'Python random.Random','speed_seed':SEED,'memory_seed':SEED+1,
        'percentile_order_indices_zero_based':[499,19499]},'speed_bootstrap_draws':speed_draws,'memory_bootstrap_draws':mem_draws,
      'decision':{'speed_lower_ci_required':2.0,'memory_upper_ci_required':1.0,'pass':speed_ci[0]>=2 and mem_ci[1]<=1,
        'fail':speed_ci[1]<2},'scope':'R36 project-defined unary-Horn task and bitmap/hash runtime representations only; no H1/H2 or historical-cause claim'}
    (a.archive/'analysis.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if 'draws' not in k},indent=2))
if __name__=='__main__':main()
