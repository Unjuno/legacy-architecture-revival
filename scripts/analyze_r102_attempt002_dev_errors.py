import json, statistics
from pathlib import Path
p=Path('results/faustus_r102_h3_20261207_attempt002')
rows=[json.loads(s) for s in (p/'models/model_results.jsonl').read_text().splitlines() if s.strip()]
props=['Elaboration','Ref','Filler','View','Constraint']
out={'scope':'development_only_posthoc_descriptive','confirmation_read':False,'arms':{}}
for arm in ['E','P']:
 out['arms'][arm]={}
 for depth in ['8','16']:
  cells={}; fptotal=0; fntotal=0; tptotal=0; exact=0; exactn=0; seedmeans=[]
  for r in rows:
   if r['mode']!=arm: continue
   sr=[]; sc=[0]*5
   for cell,m in r['dev_metrics'][depth].items():
    cells.setdefault(cell,{'tp':[0]*5,'fp':[0]*5,'fn':[0]*5,'exact_correct':0,'exact_total':0})
    for i in range(5):
     cells[cell]['tp'][i]+=m['tp'][i];cells[cell]['fp'][i]+=m['fp'][i];cells[cell]['fn'][i]+=m['fn'][i]
     sc[i]+=m['tp'][i]
    cells[cell]['exact_correct']+=m['exact_correct'];cells[cell]['exact_total']+=m['exact_total']
    exact+=m['exact_correct']; exactn+=m['exact_total']; fptotal+=sum(m['fp']);fntotal+=sum(m['fn']);tptotal+=sum(m['tp'])
    sr.append(m['micro_f1'])
   seedmeans.append({'model_seed':r['model_seed'],'mean_cell_micro_f1':statistics.mean(sr)})
  pr=[]
  for i,name in enumerate(props):
   tp=fp=fn=0
   for r in rows:
    if r['mode']!=arm: continue
    for m in r['dev_metrics'][depth].values(): tp+=m['tp'][i];fp+=m['fp'][i];fn+=m['fn'][i]
   pr.append({'property':name,'precision':tp/(tp+fp) if tp+fp else 0,'recall':tp/(tp+fn) if tp+fn else 0,'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0,'tp':tp,'fp':fp,'fn':fn})
  cr={}
  for cell,c in cells.items():
   tp=sum(c['tp']);fp=sum(c['fp']);fn=sum(c['fn']);
   cr[cell]={'micro_f1':2*tp/(2*tp+fp+fn),'exact_set_accuracy':c['exact_correct']/c['exact_total'],'fp_per_marker_graph':fp/c['exact_total'],'tp':sum(c['tp']),'fp':fp,'fn':fn,'exact_correct':c['exact_correct'],'exact_total':c['exact_total']}
  out['arms'][arm][depth]={'pooled_micro_f1':2*tptotal/(2*tptotal+fptotal+fntotal),'pooled_exact_set_accuracy':exact/exactn,'pooled_fp_per_marker_graph':fptotal/exactn,'property_metrics':pr,'cells':cr,'seed_mean_cell_micro_f1':seedmeans,'seed_mean_sd':statistics.stdev(x['mean_cell_micro_f1'] for x in seedmeans)}
(p/'POSTHOC_ERROR_DECOMPOSITION.json').write_text(json.dumps(out,indent=2)+'\n')
for arm in ['E','P']:
 for d,x in out['arms'][arm].items():
  print(arm,d,'micro',round(x['pooled_micro_f1'],6),'exact',round(x['pooled_exact_set_accuracy'],6),'FP/case',round(x['pooled_fp_per_marker_graph'],1),'seed SD',round(x['seed_mean_sd'],4))
  print(' ',[(q['property'],round(q['precision'],3),round(q['recall'],3),round(q['f1'],3)) for q in x['property_metrics']])
  print(' ',[(c,round(q['micro_f1'],3),round(q['fp_per_marker_graph'],1)) for c,q in x['cells'].items()])
