#!/usr/bin/env python3
"""Hash the R40b official test member as bytes after code freeze; never decode it."""
import hashlib,json,subprocess,tarfile
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.run_r40b_h2_confirmation import verify_original_freeze
ARCHIVE=ROOT/'data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz'
MEMBER='tasks_1-20_v1-2/en-valid/qa3_test.txt'
OUT=ROOT/'results/r40b_h2_test_confirmation_20261206_r1/input_manifest.json'
CODE_MANIFEST=ROOT/'research/R40B_SOURCE_SHA256SUMS.txt'
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 if OUT.exists(): raise SystemExit(f'preserve existing test manifest: {OUT}')
 if subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip(): raise SystemExit('R40b code freeze requires a clean committed tree')
 original=verify_original_freeze()
 rows=[]
 for line in CODE_MANIFEST.read_text().splitlines():
  h,path=line.split('  ',1); p=ROOT/path
  if sha(p.read_bytes())!=h: raise SystemExit(f'R40b source hash mismatch: {path}')
  rows.append({'path':path,'sha256':h})
 with tarfile.open(ARCHIVE,'r:gz') as tf:
  f=tf.extractfile(MEMBER)
  if f is None: raise SystemExit('registered test member is missing')
  raw=f.read()
 obj={'study_id':'R40b','r40b_code_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'member':MEMBER,'source_archive':'data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz','source_archive_sha256':sha(ARCHIVE.read_bytes()),'member_bytes':len(raw),'member_sha256':sha(raw),'decoded_or_parsed':False,'scored':False,'original_R40_test_accessed':False,'r40_freeze_manifest_sha256':sha((ROOT/'experiments/babi_task03_h1_h2_h3/freeze_manifest.json').read_bytes()),'r40_old_model_tree_hash':original.get('model_tree_sha256'),'r40b_canonical_model_tree_hash_excluding_bytecode':'790f7d5c235e1667bda3fce5cad75fbbb2958d5b147702024cd948d494602502','model_wheel_sha256':'1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85','r40b_package_freeze':original.get('package_freeze'),'r40b_code_manifest_sha256':sha(CODE_MANIFEST.read_bytes()),'r40b_sources':rows}
 OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:obj[k] for k in ('study_id','member','member_bytes','member_sha256','decoded_or_parsed','scored')},sort_keys=True))
if __name__=='__main__': main()
