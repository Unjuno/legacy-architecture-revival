#!/usr/bin/env python3
"""Generate only R104's 4,800-row development split; no confirmation writer."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from experiments.r104_role_aware_pooling.generate_fit import build_cluster,sha256_file
MANIFEST=ROOT/'experiments/r104_role_aware_pooling/template_manifest_v3.json'
COUNT=4_800

def write_dev(output:Path,manifest:dict)->dict:
 if output.exists():raise FileExistsError(output)
 output.parent.mkdir(parents=True,exist_ok=True)
 with output.open('x',encoding='utf8',newline='\n') as f:
  for i in range(COUNT):f.write(json.dumps(build_cluster(i,manifest,split='development'),ensure_ascii=False,sort_keys=True)+'\n')
 return {'status':'DEVELOPMENT_SPLIT_WRITTEN','split':'development','clusters':COUNT,'sha256':sha256_file(output),'manifest_sha256':sha256_file(MANIFEST),'generator_sha256':sha256_file(Path(__file__)),'fit_or_confirmation_written':False}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 path=a.output if a.output.is_absolute() else ROOT/a.output
 print(json.dumps(write_dev(path,json.loads(MANIFEST.read_text())),indent=2,sort_keys=True))
if __name__=='__main__':main()
