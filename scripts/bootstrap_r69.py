#!/usr/bin/env python3
"""Paired cluster bootstrap for accuracy difference and latency ratio in R69."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];CFG=ROOT/'experiments/r69_query_density/config.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--metrics',required=True);p.add_argument('--output',required=True);a=p.parse_args();m=json.loads(Path(a.metrics).read_text());cfg=json.loads(CFG.read_text());out=Path(a.output)
 if out.exists():raise FileExistsError(out)
 pi=cfg['program_seeds'].index(m['program_seed']);qi=cfg['query_counts'].index(m['query_count']);res=cfg['bootstrap']['resamples'];results={}
 for si,seed in enumerate(cfg['model_seeds']):
  cell=m['per_seed'][str(seed)];ma=np.asarray(cell['marker']['cluster_accuracy']);la=np.asarray(cell['mlp']['cluster_accuracy']); mt=np.asarray(cell['marker']['timing_ms']['cluster_samples_ms'],dtype=object);lt=np.asarray(cell['mlp']['timing_ms']['cluster_samples_ms'],dtype=object)
  marker_t=np.asarray([np.mean(x) if len(x) else np.nan for x in mt],dtype=float);mlp_t=np.asarray([np.mean(x) if len(x) else np.nan for x in lt],dtype=float)
  if len(ma)!=len(la) or len(ma)!=len(marker_t) or np.isnan(marker_t).any() or np.isnan(mlp_t).any():raise RuntimeError(f'cluster bootstrap data incomplete seed={seed}')
  bs=cfg['bootstrap']['base_seed']+1000*pi+100*qi+si;rng=np.random.default_rng(bs);idx=rng.integers(0,len(ma),size=(res,len(ma)))
  acc=(la[idx]-ma[idx]).mean(axis=1)*100
  ratio=mlp_t[idx].mean(axis=1)/marker_t[idx].mean(axis=1)
  results[str(seed)]={'accuracy_mlp_minus_marker_pp':float((la-ma).mean()*100),'accuracy_ci95_pp':[float(np.quantile(acc,.025)),float(np.quantile(acc,.975))],'speed_mlp_over_marker':float(mlp_t.mean()/marker_t.mean()),'speed_ci95':[float(np.quantile(ratio,.025)),float(np.quantile(ratio,.975))],'bootstrap_seed':bs,'resamples':res,'accuracy_draws_pp':acc.tolist(),'speed_ratio_draws':ratio.tolist()}
 obj={'study_id':'R69','stage':m['stage'],'program_seed':m['program_seed'],'query_count':m['query_count'],'metrics_sha256':sha(a.metrics),'bootstrap':results,'status':'PASS'};out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R69','program_seed':m['program_seed'],'query_count':m['query_count'],'status':'PASS'},sort_keys=True))
if __name__=='__main__':main()
