#!/usr/bin/env python3
"""Post-hoc probe: does the known ALARM fit premise change QE 2?"""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_fit_ast_roundtrip_v2 import solve
rows=[json.loads(x) for x in (ROOT/'results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl').read_text().splitlines() if x]
prem=[r['target'] for r in rows if r['group']=='ALARM' and r['subnetwork']=='alarm0' and r['kind']=='premise']
qe=next(r for r in rows if r['group']=='ALARM' and r['subnetwork']=='alarm0' and r['kind']=='qe' and r['record_index']==2)
base=solve('\n'.join(prem)+'\n'+qe['target'])
changed=[x.replace('0.5::pressure(zero)','0.05::pressure(zero)') for x in prem]
alt=solve('\n'.join(changed)+'\n'+qe['target'])
report={'study':'Post-hoc ALARM known-anomaly effect probe','status':'EXPLORATORY_NO_EFFECT_OBSERVED','target':'ALARM/alarm0 QE record 2','modified_premise_record':17,'counterfactual':'Replace 0.5::pressure(zero) with 0.05::pressure(zero) in the known fit text/target discrepancy row only.','baseline':base,'counterfactual_result':alt,'probability_difference':abs(base['probability']-alt['probability']),'interpretation_limit':'Single post-hoc intervention; no causal or historical claim.'}
Path('results/r80_fit_gold_answer_audit_20261208_attempt002/probes/alarm_known_anomaly_effect.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:report[k] for k in ('status','baseline','counterfactual_result','probability_difference')}))
