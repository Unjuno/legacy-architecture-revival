#!/usr/bin/env python3
"""Actual FLAN C/D runner smoke on a generated mechanics-only H2 group."""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def write_worlds(path: Path) -> None:
    from scripts.generate_controlled_property_inheritance import build_world
    with path.open('x',encoding='utf-8') as out:
        for index in range(100):
            out.write(json.dumps(build_world(11,'development',16,index),sort_keys=True,separators=(',',':'))+'\n')


def run(cmd: list[str], cwd: Path=ROOT):
    return subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,check=False)


def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument('--archive-dir',type=Path,required=True)
    args=parser.parse_args()
    archive=args.archive_dir.resolve()
    if archive.exists() and any(archive.iterdir()): parser.error(f'refusing to overwrite nonempty archive: {archive}')
    archive.mkdir(parents=True,exist_ok=True)
    worlds=archive/'worlds.jsonl'; write_worlds(worlds)
    output=archive/'run'
    runner=run([sys.executable,str(ROOT/'scripts/run_controlled_property_h2.py'),'--worlds',str(worlds),
                '--output-dir',str(output),'--mode','mechanics-only','--partition','development'])
    report=json.loads((output/'runner_report.json').read_text()) if (output/'runner_report.json').exists() else {}
    replay_args=['--worlds',str(worlds),'--expected-routes','C,D','--expected-h2-groups','11:development']
    pred=run([sys.executable,str(ROOT/'scripts/verify_controlled_property_predictions.py'),*replay_args,
              '--predictions',str(output/'predictions.jsonl'),'--report',str(archive/'prediction_replay.json')])
    ext=run([sys.executable,str(ROOT/'scripts/verify_controlled_property_extractions.py'),*replay_args,
             '--extractions',str(output/'extractions.jsonl'),'--report',str(archive/'extraction_replay.json')])
    timing=run([sys.executable,str(ROOT/'scripts/verify_controlled_property_timings.py'),'--worlds',str(worlds),
                '--predictions',str(output/'predictions.jsonl'),'--timing-records',str(output/'timing_records.jsonl'),
                '--report',str(archive/'timing_replay.json')])
    pred_report=json.loads((archive/'prediction_replay.json').read_text()) if (archive/'prediction_replay.json').exists() else {}
    ext_report=json.loads((archive/'extraction_replay.json').read_text()) if (archive/'extraction_replay.json').exists() else {}
    timing_report=json.loads((archive/'timing_replay.json').read_text()) if (archive/'timing_replay.json').exists() else {}
    # Confirmation must stop at the gate before opening the deliberately nonexistent input path.
    probe_path=archive/'confirmation_probe_output'
    probe=run([sys.executable,str(ROOT/'scripts/run_controlled_property_h2.py'),'--worlds',str(archive/'not_opened_confirmation.jsonl'),
               '--output-dir',str(probe_path),'--mode','registered','--partition','confirmation'])
    probe_text=probe.stderr
    probe_result={'exit_code':probe.returncode,'stderr':probe_text,
                  'missing_confirmation_world_was_not_opened':'not_opened_confirmation.jsonl' not in probe_text,
                  'interpretation':'H2 runner refused confirmation before reading its worlds path because development authorization was absent.'}
    (archive/'confirmation_probe.json').write_text(json.dumps(probe_result,indent=2,sort_keys=True)+'\n')
    cases={
      'h2_runner_completed':{'pass':runner.returncode==0 and report.get('status')=='PASS_MECHANICS_ONLY' and len(report.get('selected_world_ids',[]))==5,'runner_status':report.get('status'),'runner_stderr':runner.stderr[-1200:]},
      'independent_prediction_replay':{'pass':pred.returncode==0 and pred_report.get('status')=='PASS' and pred_report.get('prediction_count')==210,'status':pred_report.get('status'),'errors':pred_report.get('errors')},
      'independent_extraction_scope_replay':{'pass':ext.returncode==0 and ext_report.get('status')=='PASS' and ext_report.get('routes',{}).get('C',{}).get('scoped_world_count')==5,'status':ext_report.get('status'),'errors':ext_report.get('integrity_errors')},
      'independent_full_path_timing_replay':{'pass':timing.returncode==0 and timing_report.get('status')=='PASS' and timing_report.get('timing_record_count')==30,'status':timing_report.get('status'),'errors':timing_report.get('errors')},
      'confirmation_gate_precedes_world_read':{'pass':probe.returncode!=0 and probe_result['missing_confirmation_world_was_not_opened'],'exit_code':probe.returncode,'error_tail':probe_text[-500:]},
    }
    result={'status':'PASS_MECHANICS_ONLY' if all(c['pass'] for c in cases.values()) else 'FAIL_MECHANICS',
            'scope':'one generated seed-11 development H2 mechanics group; real pinned FLAN outputs on five selected synthetic worlds; no registered run or H2 adjudication',
            'archive_dir':str(archive),'model':report.get('model'),'environment':report.get('environment'),
            'runner_output_hashes':report.get('output_hashes'),'prediction_quality_descriptive_only':pred_report.get('routes'),
            'direct_teacher_output_groups':pred_report.get('direct_teacher_output_group_count'),
            'direct_teacher_parse_success_groups':pred_report.get('direct_teacher_parse_success_groups'),
            'direct_teacher_parse_failure_groups':pred_report.get('direct_teacher_parse_failure_groups'),
            'extraction_quality_descriptive_only':ext_report.get('routes'),'cases':cases}
    (archive/'mechanics_summary.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':result['status'],'cases':{k:v['pass'] for k,v in cases.items()},
                      'selected_worlds':len(report.get('selected_world_ids',[])),'prediction_rows':pred_report.get('prediction_count'),
                      'timing_rows':timing_report.get('timing_record_count')},sort_keys=True))
    return 0 if result['status']=='PASS_MECHANICS_ONLY' else 2

if __name__=='__main__': raise SystemExit(main())
