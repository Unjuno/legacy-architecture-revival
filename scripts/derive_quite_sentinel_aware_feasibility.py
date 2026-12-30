#!/usr/bin/env python3
"""R56 derives a new group-feasibility profile from immutable R51-R55 aggregates."""
from __future__ import annotations
import argparse,hashlib,json,platform,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
INPUTS={
 'R51':Path('results/quite_train_group_feasibility_20261205_r1'),
 'R52':Path('results/quite_answer_range_diagnostic_20261205_r1'),
 'R53':Path('results/quite_negative_sentinel_diagnostic_20261205_r1'),
 'R55':Path('results/quite_negative_evidence_replay_full_network_20261205_r1'),
}
FIT={'ALARM','ASIA','CHILD','INSURANCE','MUNIN'};VAL={'HAILFINDER'};RESERVED={'DIABETES','HEPAR2'};EXCLUDED={'SACHS','WATER'}
def load_verified(path):
 d=ROOT/path
 subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=d,check=True,stdout=subprocess.DEVNULL)
 return json.loads((d/'profile.json').read_text()),hashlib.sha256((d/'profile.json').read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 p51,h51=load_verified(INPUTS['R51']);p52,h52=load_verified(INPUTS['R52']);p53,h53=load_verified(INPUTS['R53']);p55,h55=load_verified(INPUTS['R55'])
 if not (p51['source_commit']==p52['source_commit']==p53['source_commit']==p55['source_commit']):raise RuntimeError('source commit disagreement')
 groups={}
 for name in sorted(FIT|VAL|EXCLUDED):
  x=p51['group_profiles'][name];r52=p52['groups'][name];r53=p53['groups'][name];r55=p55['group_results'][name]
  if r53['negative_answers']!=r55['inconsistent_evidence'] or r53['negative_answers']!=x['answers_out_of_range']:raise RuntimeError(f'sentinel evidence mismatch for group {name}')
  if r55['valid_probability'] or r55['other_solver_error'] or r55['no_query_result'] or r55['invalid_probability']:raise RuntimeError(f'unresolved solver outcome for group {name}')
  if r52['lt_0']!=r53['negative_answers'] or any(r52[k] for k in ('1_to_10','10_to_100','gt_100','non_numeric_or_nonfinite')):raise RuntimeError(f'answer-range bins disagree for group {name}')
  groups[name]={'subnetworks':x['subnetworks'],'numeric_premises':x['numeric_premises'],'premise_blocks':x['premise_blocks'],'qe_parse_targets':x['qe_questions'],'qe_blocks':x['qe_answer_blocks'],'undefined_posterior':r53['negative_answers'],'answerable_qe':x['qe_questions']-r53['negative_answers'],'premise_aligned_subnetworks':x['premise_aligned'],'qe_aligned_subnetworks':x['qe_aligned'],'all_answers_finite':x['finite_answers']==x['qe_questions'] and x['invalid_answers']==0,'only_out_of_range_cases_are_confirmed_undefined':True}
 parts={}
 for part,names in [('fit',FIT),('development_validation',VAL)]:
  keys=('subnetworks','numeric_premises','premise_blocks','qe_parse_targets','qe_blocks','undefined_posterior','answerable_qe','premise_aligned_subnetworks','qe_aligned_subnetworks')
  sums={k:sum(groups[n][k] for n in names) for k in keys}
  sums['premise_alignment_rate']=sums['premise_aligned_subnetworks']/sums['subnetworks'];sums['qe_alignment_rate']=sums['qe_aligned_subnetworks']/sums['subnetworks']
  sums['remaining_numeric_answers_in_0_1']=all(groups[n]['all_answers_finite'] for n in names)
  parts[part]=sums
 fit=parts['fit'];val=parts['development_validation']
 passed=(fit['numeric_premises']>=150 and fit['answerable_qe']>=100 and val['numeric_premises']>=30 and val['answerable_qe']>=25
  and fit['premise_alignment_rate']==1 and fit['qe_alignment_rate']==1 and val['premise_alignment_rate']==1 and val['qe_alignment_rate']==1
  and fit['remaining_numeric_answers_in_0_1'] and val['remaining_numeric_answers_in_0_1'])
 report={'run':'R56 QUITE sentinel-aware group feasibility','status':'PASS_FEASIBILITY_AFTER_SENTINEL_HANDLING' if passed else 'FAIL',
  'input_profile_sha256':{'R51':h51,'R52':h52,'R53':h53,'R55':h55},'input_archives_verified':True,'source_commit':p51['source_commit'],
  'frozen_split':{'fit':sorted(FIT),'development_validation':sorted(VAL),'excluded_from_this_split':sorted(EXCLUDED),'reserved_custom_test_unopened':sorted(RESERVED)},
  'group_profiles':groups,'partitions':parts,'thresholds':{'fit_numeric_premises':150,'fit_answerable_qe':100,'validation_numeric_premises':30,'validation_answerable_qe':25,'alignment':1.0},
  'criterion_change':'R51 remains FAIL. R56 treats only the repeated negative answers independently confirmed as InconsistentEvidenceError as undefined_posterior; these cases are counted separately and excluded from numeric posterior metrics, never mapped to a numeric value.',
  'no_new_payloads_fetched':True,'no_models_or_predictions':True,'no_heldout_data_accessed':True,'runtime':{'python':sys.version.split()[0],'platform':platform.platform()}}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':main()
