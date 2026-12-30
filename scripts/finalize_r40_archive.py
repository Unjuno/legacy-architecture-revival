#!/usr/bin/env python3
"""Checksum finalized R40 predictions, per-seed artifacts, audits and analysis."""
from __future__ import annotations
import argparse,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,default=ROOT/'results/r40_babi_task03_h1_h2_h3_20261205_r1');a=ap.parse_args()
 manifest=a.run/'SHA256SUMS'
 if manifest.exists():raise SystemExit('checksum manifest exists; do not overwrite prior archive')
 required=['profile.json','predictions.jsonl','distillation_targets.jsonl','benchmark.json','analysis.json','independent_audit_eval.json']
 missing=[x for x in required if not (a.run/x).is_file()]
 models=sorted(a.run.glob('[CEFG]_seed*.pkl'))
 if len(models)!=12:missing.append(f'expected 12 seed models, found {len(models)}')
 if missing:raise SystemExit('archive incomplete: '+', '.join(missing))
 files=sorted([p for p in a.run.iterdir() if p.is_file() and p.name!='SHA256SUMS'])
 manifest.write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in files))
 print(f'checksummed {len(files)} files in {manifest}')
if __name__=='__main__':main()
