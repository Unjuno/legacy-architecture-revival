#!/usr/bin/env python3
"""Registered R21b overall and preregistered-factor descriptive analysis."""
import json,random,statistics,sys
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from experiments.faustus_r21.run import load_file,deserialize,accepted_set
from experiments.faustus_minimal.marker_states import propagate_with_stats
from experiments.faustus_r21b.factored import descriptors

def pct(xs,p):
 s=sorted(xs);return s[min(len(s)-1,round((len(s)-1)*p))]
def cluster_summary(rows,seed):
 per=defaultdict(list)
 for r in rows:per[r['seed']].append(statistics.median(r['Q_reps_ns'])/statistics.median(r['M_reps_ns']))
 vals=[statistics.mean(per[k]) for k in sorted(per)];rng=random.Random(seed);draws=[statistics.mean(rng.choice(vals) for _ in vals) for _ in range(20000)]
 m=[statistics.median(r['M_reps_ns']) for r in rows];q=[statistics.median(r['Q_reps_ns']) for r in rows]
 return {'n_graphs':len(rows),'seed_clusters':len(vals),'mean_q_over_m':statistics.mean(vals),'seed_cluster_ci95':[pct(draws,.025),pct(draws,.975)],'median_q_over_m':statistics.median(statistics.median(r['Q_reps_ns'])/statistics.median(r['M_reps_ns']) for r in rows),'M_p50_p95_ns':[pct(m,.5),pct(m,.95)],'Q_p50_p95_ns':[pct(q,.5),pct(q,.95)]}
def main():
 root=Path(sys.argv[1]); rows=json.loads((root/'metrics.json').read_text());out={'overall':cluster_summary(rows,20261205),'by_degree':{},'by_nodes':{}}
 per=defaultdict(lambda:[0,0])
 for r in rows:
  per[r['seed']][0]+=statistics.median(r['Q_reps_ns']);per[r['seed']][1]+=statistics.median(r['M_reps_ns'])
 seed_ratios=[q/m for q,m in per.values()];rng=random.Random(20261205);draws=[statistics.mean(rng.choice(seed_ratios) for _ in seed_ratios) for _ in range(20000)]
 out['workload_weighted_sensitivity']={'estimand':'within each seed, sum per-graph median full-route latency, then compute Q/M; exploratory alternative to the registered equal-graph mean of paired ratios','mean_q_over_m':statistics.mean(seed_ratios),'seed_cluster_ci95':[pct(draws,.025),pct(draws,.975)],'cumulative_Q_time_fraction_of_M':sum(q for q,m in per.values())/sum(m for q,m in per.values())}
 for key in ('degree','nodes'):
  groups=defaultdict(list)
  for r in rows:groups[r[key]].append(r)
  out['by_'+key]={str(k):cluster_summary(v,20261205) for k,v in sorted(groups.items())}
 volumes=[];manifest=json.loads((root/'inputs_manifest.json').read_text())
 for i in manifest:
  raw=load_file(root/i['path']);graph,origins,_=deserialize(raw);accepted,_=propagate_with_stats(graph,origins);ds=descriptors(accepted_set(accepted));pairs=0
  for concept,left,right,cl,a,b in ds:
   pairs+=len(a)*(len(a)-1)//2 if left==right else len(a)*len(b)-len(set(a)&set(b))
  volumes.append({'path':i['path'],'explicit_classed_pair_count':pairs,'descriptor_count':len(ds),'compression_ratio':pairs/len(ds) if ds else None})
 out['candidate_volume']={'interpretation':'Exact number of explicit classed candidate rows represented by the lossless descriptors; combinatorial count, not timed pair materialization. Recomputed from saved graphs.','max_explicit_classed_pairs':max(r['explicit_classed_pair_count'] for r in volumes),'median_explicit_classed_pairs':statistics.median(r['explicit_classed_pair_count'] for r in volumes),'max_descriptors':max(r['descriptor_count'] for r in volumes),'median_descriptors':statistics.median(r['descriptor_count'] for r in volumes),'max_pair_to_descriptor_ratio':max(r['compression_ratio'] for r in volumes),'per_graph':volumes}
 (root/'analysis.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
