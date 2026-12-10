#!/usr/bin/env python3
"""Locked cluster bootstrap for R61 H3 confirmation outputs."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
SEEDS=(17,23,41);DRAWS=20000;BOOT_SEED=20261205
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(z) for z in Path(p).read_text().splitlines() if z.strip()]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--classical',type=Path,required=True);ap.add_argument('--rgcn',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();c=json.loads((a.classical/'summary.json').read_text());g=json.loads((a.rgcn/'summary.json').read_text());cp=read(a.classical/'predictions.jsonl');gp=read(a.rgcn/'predictions.jsonl');cl=read(a.classical/'latencies.jsonl');gl=read(a.rgcn/'latencies.jsonl')
 key=lambda x:(x['story_id'],x['query_id']);cm={key(x):x for x in cp};gm={(x['seed'],*key(x)):x for x in gp};clusters=sorted({x['cluster'] for x in cp})
 if len(clusters)!=20 or len(cm)!=len(cp) or len(cm)!=4000:raise SystemExit('CONFIRMATION_CLUSTER_OR_CLASSICAL_KEYS_INVALID')
 if len(gm)!=12000:raise SystemExit('CONFIRMATION_ROW_COUNT_INVALID')
 if any(cm[k]['gold']!=gm[(s,*k)]['gold'] for k in cm for s in SEEDS):raise SystemExit('GOLD_QUERY_MISMATCH')
 cacc=float(np.mean([x['gold']==x['predicted'] for x in cp]));gacc=float(np.mean([x['gold']==x['predicted'] for x in gp]));deltas={}
 for cluster in clusters:
  qs=[x for x in cp if x['cluster']==cluster];ca=np.mean([x['gold']==x['predicted'] for x in qs]);na=np.mean([gm[(s,*key(x))]['gold']==gm[(s,*key(x))]['predicted'] for s in SEEDS for x in qs]);deltas[cluster]=float(ca-na)
 # Per-query mean latency across all three passes; neural latency also averages seeds.
 ctime={};gtime={}
 for cluster in clusters:
  cc=[x['latency_ns'] for x in cl if x['cluster']==cluster];gg=[x['latency_ns'] for x in gl if x['cluster']==cluster]
  if len(cc)!=600 or len(gg)!=1800:raise SystemExit('LATENCY_SAMPLE_COUNT_INVALID')
  ctime[cluster]=float(np.mean(cc));gtime[cluster]=float(np.mean(gg))
 speed={k:gtime[k]/ctime[k] for k in clusters}
 rng=np.random.default_rng(BOOT_SEED);ks=np.array(clusters);boot_d=np.empty(DRAWS);boot_s=np.empty(DRAWS)
 for i in range(DRAWS):
  pick=rng.choice(ks,size=len(ks),replace=True);boot_d[i]=np.mean([deltas[x] for x in pick]);boot_s[i]=np.mean([speed[x] for x in pick])
 dci=[float(np.quantile(boot_d,.025)),float(np.quantile(boot_d,.975))];sci=[float(np.quantile(boot_s,.025)),float(np.quantile(boot_s,.975))];rss_ok=g['peak_rss_bytes']>=c['peak_rss_bytes'];bytes_ok=g['model_weight_bytes']>=c['model_weight_bytes'];
 report={'status':'R61_H3_CONFIRMATION_ANALYSIS','classical_accuracy':cacc,'rgcn_accuracy':gacc,'classical_minus_rgcn_accuracy':cacc-gacc,'paired_seed_cluster_delta_95ci':dci,'speedup_rgcn_over_classical':float(np.mean(list(speed.values()))),'seed_cluster_speedup_95ci':sci,'classical_peak_rss_bytes':c['peak_rss_bytes'],'rgcn_peak_rss_bytes':g['peak_rss_bytes'],'classical_model_weight_bytes':c['model_weight_bytes'],'rgcn_model_weight_bytes':g['model_weight_bytes'],'memory_gate_pass':bool(rss_ok and bytes_ok),'h3_pass':bool(dci[0]>=-.01 and sci[0]>=2 and rss_ok and bytes_ok),'bootstrap_draws':DRAWS,'bootstrap_seed':BOOT_SEED,'cluster_count':len(clusters),'classical_run_sha256':sha(a.classical/'summary.json'),'rgcn_run_sha256':sha(a.rgcn/'summary.json'),'raw_latency_sha256':{'classical':sha(a.classical/'latencies.jsonl'),'rgcn':sha(a.rgcn/'latencies.jsonl')},'confirmation_scored':True}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
