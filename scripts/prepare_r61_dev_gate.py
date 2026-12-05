#!/usr/bin/env python3
"""Create separate R61 confirmation authorizations from passed dev audits."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def obj(p):return json.loads(Path(p).read_text())
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-audit',type=Path,required=True);ap.add_argument('--data-manifest',type=Path,required=True);ap.add_argument('--h2-summary',type=Path,required=True);ap.add_argument('--h2-audit',type=Path,required=True);ap.add_argument('--h3-summary',type=Path,required=True);ap.add_argument('--h3-audit',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 da,h2,ha,h3,h3a=map(obj,(a.data_audit,a.h2_summary,a.h2_audit,a.h3_summary,a.h3_audit))
 if da.get('status')!='PASS_R61_DATA_AUDIT' or da.get('stage')!='development':raise SystemExit('data audit did not pass')
 if ha.get('status')!='PASS_R61_H2_INDEPENDENT_REPLAY' or ha.get('verifier_version') not in (None,'v2-prediction-path-corrected'):raise SystemExit('H2 independent audit did not pass')
 if h3a.get('status')!='PASS_R61_H3_INDEPENDENT_REPLAY':raise SystemExit('H3 independent audit did not pass')
 flags={'H1':bool(h2.get('dev_h1_gate')),'H2':bool(h2.get('dev_h2_gate')),'H3':bool(h3.get('dev_h3_gate'))}
 if not any(flags.values()):decision='NO_CONFIRMATION_GATE_PASSED'
 else:decision='PASS_R61_DEV_ADEQUACY'
 gate={'decision':decision,'authorized_hypotheses':flags,'template_manifest_sha256':sha(ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json'),'generator_sha256':sha(ROOT/'experiments/r61_faustus_transfer/generate_data.py'),'development_manifest_sha256':sha(a.data_manifest),'data_audit_sha256':sha(a.data_audit),'h2_summary_sha256':sha(a.h2_summary),'h2_audit_sha256':sha(a.h2_audit),'h3_summary_sha256':sha(a.h3_summary),'h3_audit_sha256':sha(a.h3_audit),'prepared_by_code_sha256':sha(Path(__file__).resolve()),'python':sys.version.split()[0]}
 a.output.write_text(json.dumps(gate,indent=2,sort_keys=True)+'\n');print(json.dumps(gate,indent=2))
if __name__=='__main__':main()
