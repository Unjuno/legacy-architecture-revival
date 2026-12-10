#!/usr/bin/env python3
"""Write a source-hash manifest outside the repository before any pilot rows."""
from __future__ import annotations
import argparse, json, subprocess
from pathlib import Path
from experiments.r101_teacher_pilot002.label_inputs import sha256

FILES=(
 'requirements.txt',
 'research/R101_TEACHER_DEPTH_PILOT_002_PREREGISTRATION.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_001.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_002.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_003.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_004.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_005.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_006.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_007.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_008.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_009.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_010.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_011.md',
 'research/R101_TEACHER_DEPTH_PILOT_002_EXECUTION.md',
 'experiments/r101_teacher_pilot002/__init__.py',
 'experiments/r101_teacher_pilot002/mechanics.py',
 'experiments/r101_teacher_pilot002/model.py',
 'experiments/r101_teacher_pilot002/generate_inputs.py',
 'experiments/r101_teacher_pilot002/label_inputs.py',
 'experiments/r101_teacher_pilot002/train.py',
 'experiments/r101_teacher_pilot002/score.py',
 'experiments/r101_teacher_pilot002/source_guard.py',
 'scripts/audit_r101_teacher_pilot002_mechanics.py',
 'scripts/audit_r101_teacher_pilot002_data.py',
 'scripts/smoke_r101_teacher_pilot002.py',
 'scripts/test_r101_teacher_pilot002_label_rng.py',
 'scripts/freeze_r101_teacher_pilot002.py',
 'scripts/replay_r101_teacher_pilot002.py',
)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);a=ap.parse_args()
 if subprocess.check_output(['git','status','--porcelain'],text=True).strip():raise RuntimeError('commit all preregistration and source files before freeze')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 rows=[{'path':p,'sha256':sha256(p)} for p in FILES]
 out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
 out.write_text(json.dumps({'study_id':'R101_TEACHER_DEPTH_PILOT_002','git_commit':commit,
                            'stage':'FROZEN_BEFORE_DATA','files':rows},indent=2,sort_keys=True)+'\n')
 print(json.dumps({'status':'FROZEN_BEFORE_DATA','git_commit':commit,'files':len(rows),'sha256':sha256(out)},sort_keys=True))
if __name__=='__main__':main()
