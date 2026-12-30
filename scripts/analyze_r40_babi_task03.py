#!/usr/bin/env python3
"""Preregistered H1/H2/H3 paired story-cluster bootstrap analysis for R40."""
from __future__ import annotations
import argparse,hashlib,json,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/'results/r40_babi_task03_h1_h2_h3_20261205_r1'
DRAWS=10_000;SEED=401040

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load_predictions(path):
 return [json.loads(x) for x in (path/'predictions.jsonl').read_text().splitlines()]
def rows_by_method(rows):
 out={}
 for r in rows:out.setdefault(r['method'],{}).setdefault(r['story_id'],[]).append(r)
 return out
def story_metric(group,story,field,seed_methods=None):
 methods=seed_methods or [group]
 vals=[]
 for method in methods:
  rr=group.get(method,{}).get(story,[])
  if not rr:return None
  vals.append(sum(float(x[field]) for x in rr)/len(rr))
 return sum(vals)/len(vals) if vals else None
def grouped_effect(g1,g0,stories,seeds1,seeds0,field):
 vals=[]
 for s in stories:
  a=story_metric(g1,s,field,seeds1);b=story_metric(g0,s,field,seeds0)
  if a is None or b is None:continue
  vals.append((s,a-b))
 return vals
def bootstrap(vals,ratio=False):
 rng=random.Random(SEED);n=len(vals);obs=sum(x[1] for x in vals)/n if n else None; draws=[]
 if n<2:return {'estimate':obs,'ci95_low':None,'ci95_high':None,'stories':n}
 vec=[x[1] for x in vals]
 for _ in range(DRAWS):
  smp=[vec[rng.randrange(n)] for __ in range(n)];draws.append(sum(smp)/n)
 draws.sort();return {'estimate':obs,'ci95_low':draws[int(.025*DRAWS)],'ci95_high':draws[int(.975*DRAWS)],'stories':n,'draws':draws}
def paired_ratio(numer,denom,stories,seeds_num,seeds_den):
 vals=[]
 for s in stories:
  a=story_metric(numer,s,'latency_ns',seeds_num);b=story_metric(denom,s,'latency_ns',seeds_den)
  if a is None or b is None or b<=0:continue
  vals.append((s,a/b))
 # Bootstrap ratio of cluster mean total latency, rather than average per-query ratios.
 rng=random.Random(SEED);n=len(vals);rat=sum(x[1] for x in vals)/n if n else None; draws=[]
 for _ in range(DRAWS):
  smp=[vals[rng.randrange(n)][1] for __ in range(n)] if n else []
  draws.append(sum(smp)/n if n else 0)
 draws.sort();return {'estimate':rat,'ci95_low':draws[int(.025*DRAWS)] if n else None,'ci95_high':draws[int(.975*DRAWS)] if n else None,'stories':n,'draws':draws}
def pooled_accuracy(group,methods):
 correct=count=0
 for m in methods:
  for rr in group.get(m,{}).values():
   correct+=sum(bool(x['correct']) for x in rr);count+=len(rr)
 return correct/count if count else None
def ci_status(estimate,lo,hi,threshold,lower_rule=True):
 if estimate is None or lo is None:return 'NOT_RUN'
 if (lo>=threshold if lower_rule else hi<=threshold):return 'PASS'
 if (hi<threshold if lower_rule else lo>threshold):return 'FAIL'
 return 'UNCERTAIN'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,default=DEFAULT);ap.add_argument('--out',type=Path);a=ap.parse_args()
 profile=json.loads((a.run/'profile.json').read_text());rows=load_predictions(a.run);by=rows_by_method(rows)
 stories=sorted(set(r['story_id'] for r in rows));summary=profile['results'];seed_names=sorted({int(k.split('_seed')[1]) for k in summary if '_seed' in k})
 out={'status':'ANALYZED','split':profile['split'],'story_count':len(stories),'draws':DRAWS,'bootstrap_seed':SEED,'predictions_sha256':sha(a.run/'predictions.jsonl'),'profile_sha256':sha(a.run/'profile.json'),'H1':{},'H2':{},'H3':{}}
 if profile['split']!='eval':
  for h in ('H1','H2','H3'):out[h]={'decision':'NOT_RUN','reason':'R40 H1/H2/H3 decisions require the registered validation split; train runs are mechanics/fit diagnostics only.'}
 else:
  # H1 B versus A under identical fixed Q.
  h1v=grouped_effect(by,by,stories,['B'],['A'],'correct');h1=bootstrap(h1v);h1_draws=h1['draws']
  acc_b=pooled_accuracy(by,['B']);coverage=summary['B'].get('coverage',{}).get('coverage')
  dec1='PASS' if h1['ci95_low'] is not None and h1['estimate']>=.01 and h1['ci95_low']>0 and acc_b>=.95 and coverage>=.95 else ('FAIL' if h1['ci95_high'] is not None and h1['ci95_high']<=0 or acc_b is not None and acc_b<.95 or coverage is not None and coverage<.95 else 'UNCERTAIN')
  out['H1']={'decision':dec1,'B_minus_A_accuracy_fraction':h1.pop('estimate'),'paired_story_bootstrap_95pct':{k:h1.pop(k) for k in ('ci95_low','ci95_high','stories')},'B_accuracy':acc_b,'B_event_coverage':coverage,'criteria':{'delta_at_least_pp':1,'ci_excludes_zero':True,'B_accuracy_at_least':.95,'B_coverage_at_least':.95}}
  # H2 pooled C across seeds versus deterministic D; lower accuracy bound >= -1pp.
  cms=[f'C_seed{s}' for s in seed_names];h2v=grouped_effect(by,by,stories,cms,['D'],'correct');h2=bootstrap(h2v);h2_draws=h2['draws']
  rat=paired_ratio(by,by,stories,['D'],cms);h2speed_draws=rat['draws']
  cbytes=max((summary[m].get('model_bytes') or 0) for m in cms);dbytes=summary['D'].get('model_bytes') or 0
  crss=max((summary[m].get('process_peak_rss_bytes') or 0) for m in cms);drss=summary['D'].get('process_peak_rss_bytes') or 0
  runtime_no_teacher=all(not any((summary[m].get('runtime_modules') or {}).get(k,False) for k in ('spacy','torch','transformers')) for m in cms)
  allh2=(h2['ci95_low'] is not None and h2['ci95_low']>=-.01 and rat['ci95_low'] is not None and rat['ci95_low']>=2 and cbytes<=dbytes and crss<=drss and runtime_no_teacher)
  fail2=(h2['ci95_high'] is not None and h2['ci95_high']<-.01) or (rat['ci95_high'] is not None and rat['ci95_high']<2) or cbytes>dbytes or crss>drss or not runtime_no_teacher
  out['H2']={'decision':'PASS' if allh2 else 'FAIL' if fail2 else 'UNCERTAIN','C_minus_D_accuracy_fraction':h2.pop('estimate'),'paired_story_bootstrap_95pct':{k:h2.pop(k) for k in ('ci95_low','ci95_high','stories')},'D_over_C_latency_ratio':rat.pop('estimate'),'paired_story_bootstrap_ratio_95pct':{k:rat.pop(k) for k in ('ci95_low','ci95_high','stories')},'C_max_model_bytes':cbytes,'D_model_bytes':dbytes,'C_max_peak_rss_bytes':crss,'D_peak_rss_bytes':drss,'C_runtime_has_no_spacy_torch_transformers':runtime_no_teacher,'criteria':{'accuracy_loss_at_most_pp':1,'latency_speedup_lower_bound':2,'C_model_bytes_at_most_D':True,'C_peak_rss_at_most_D':True,'C_runtime_teacher_and_attention_free':True}}
  # H3 only proceeds if F first meets the registered adequacy level.
  fms=[f'F_seed{s}' for s in seed_names];facc=pooled_accuracy(by,fms)
  f_by_seed={m:pooled_accuracy(by,[m]) for m in fms};adequate=bool(f_by_seed) and all(v is not None and v>=.95 for v in f_by_seed.values())
  if not adequate:out['H3']={'decision':'NOT_RUN','F_accuracy':facc,'F_accuracy_by_seed':f_by_seed,'reason':'At least one frozen F seed fails the preregistered >=95% adequacy gate.'}
  else:
   h3v=grouped_effect(by,by,stories,['D'],fms,'correct');h3=bootstrap(h3v);h3_draws=h3['draws'];ratio=paired_ratio(by,by,stories,fms,['D']);h3speed_draws=ratio['draws']
   dbytes=summary['D'].get('model_bytes') or 0;fbytes=max((summary[m].get('model_bytes') or 0) for m in fms)
   drss=summary['D'].get('process_peak_rss_bytes') or 0;frss=max((summary[m].get('process_peak_rss_bytes') or 0) for m in fms)
   passed=h3['ci95_low'] is not None and h3['ci95_low']>=-.01 and ratio['ci95_low'] is not None and ratio['ci95_low']>=2 and dbytes<=fbytes and drss<=frss
   failed=(h3['ci95_high'] is not None and h3['ci95_high']<-.01) or (ratio['ci95_high'] is not None and ratio['ci95_high']<2) or dbytes>fbytes or drss>frss
   out['H3']={'decision':'PASS' if passed else 'FAIL' if failed else 'UNCERTAIN','F_accuracy':facc,'F_accuracy_by_seed':f_by_seed,'D_minus_F_accuracy_fraction':h3.pop('estimate'),'paired_story_bootstrap_95pct':{k:h3.pop(k) for k in ('ci95_low','ci95_high','stories')},'F_over_D_latency_ratio':ratio.pop('estimate'),'paired_story_bootstrap_ratio_95pct':{k:ratio.pop(k) for k in ('ci95_low','ci95_high','stories')},'D_model_bytes':dbytes,'F_max_model_bytes':fbytes,'D_peak_rss_bytes':drss,'F_max_peak_rss_bytes':frss}
 # preserve full bootstrap draws for reproducibility
 out['bootstrap_draws']={'H1_accuracy':h1_draws if profile['split']=='eval' else [],'H2_accuracy':h2_draws if profile['split']=='eval' else [],'H2_speed_ratio':h2speed_draws if profile['split']=='eval' else [],'H3_accuracy':h3_draws if profile['split']=='eval' and 'h3_draws' in locals() else [],'H3_speed_ratio':h3speed_draws if profile['split']=='eval' and 'h3speed_draws' in locals() else []}
 dest=a.out or a.run/'analysis.json';dest.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='bootstrap_draws'},indent=2))
if __name__=='__main__':main()
