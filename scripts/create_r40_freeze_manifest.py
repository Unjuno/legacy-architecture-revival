#!/usr/bin/env python3
"""Create the metadata-only R40 code/data freeze; does not parse or print split rows."""
from __future__ import annotations
import hashlib,json,platform,sys,tarfile,subprocess,importlib.metadata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/'data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz'
MANIFEST=ROOT/'experiments/babi_task03_h1_h2_h3/freeze_manifest.json'
TRAIN='tasks_1-20_v1-2/en-valid/qa3_train.txt'
VALID='tasks_1-20_v1-2/en-valid/qa3_valid.txt'
TRAIN_SHA='3177a5aa6de0b6a0f83a341f0929c5a0db85239cffa615dcf6fd36bd28e10258'
MODEL_WHEEL_SHA='1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85'
CODE={
 'runner':ROOT/'scripts/run_r40_babi_task03.py',
 'verifier':ROOT/'scripts/verify_r40_babi_task03.py',
 'benchmark':ROOT/'scripts/benchmark_r40_babi_task03.py',
 'analysis':ROOT/'scripts/analyze_r40_babi_task03.py',
 'freeze_script':Path(__file__),
 'finalizer':ROOT/'scripts/finalize_r40_archive.py',
 'fixture_smoke':ROOT/'scripts/smoke_r40_implementations.py',
 'core':ROOT/'experiments/babi_task03_h1_h2_h3/core.py',
 'representations':ROOT/'experiments/babi_task03_h1_h2_h3/representations.py',
 'models':ROOT/'experiments/babi_task03_h1_h2_h3/models.py',
 'dependency_lock':ROOT/'experiments/babi_task03_h1_h2_h3/requirements-lock.txt',
 'plan':ROOT/'research/R40_BABI_TASK03_H1_H2_H3_PLAN.md',
}
def digest(b):return hashlib.sha256(b).hexdigest()
def package_list():
 lines=subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True).splitlines()
 return sorted(x for x in lines if x.split('@',1)[0].strip().lower().replace('_','-')!='en-core-web-sm')
def model_tree_hash():
 import spacy
 p=Path(spacy.util.get_package_path('en_core_web_sm'));h=hashlib.sha256()
 for f in sorted(x for x in p.rglob('*') if x.is_file()):
  h.update(f.relative_to(p).as_posix().encode());h.update(b'\0');h.update(f.read_bytes())
 return h.hexdigest()
def main():
 if MANIFEST.exists():raise SystemExit('freeze manifest already exists; preserve it and use a new protocol revision')
 missing=[k for k,p in CODE.items() if not p.is_file()]
 if missing:raise SystemExit('implementation freeze incomplete: '+','.join(missing))
 dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if dirty:raise SystemExit('code/data freeze requires a clean committed tree; no validation-member hash was computed')
 locked=sorted(x for x in (ROOT/'experiments/babi_task03_h1_h2_h3/requirements-lock.txt').read_text().splitlines() if x and not x.startswith('#'))
 packages=package_list()
 if packages!=locked:raise SystemExit('active Python packages differ from the committed requirements lock')
 if importlib.metadata.version('spacy')!='3.8.0' or importlib.metadata.version('en-core-web-sm')!='3.8.0':raise SystemExit('spaCy/model package version mismatch')
 model_tree=model_tree_hash()
 expected_archive='0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898'
 if digest(ARCHIVE.read_bytes())!=expected_archive:raise SystemExit('source archive hash mismatch')
 with tarfile.open(ARCHIVE,'r:gz') as tf:
  t=tf.extractfile(TRAIN);v=tf.extractfile(VALID)
  if t is None or v is None:raise SystemExit('registered train/valid member missing')
  train_bytes=t.read();valid_bytes=v.read()
 if digest(train_bytes)!=TRAIN_SHA:raise SystemExit('archived train hash differs from preregistered R39 source')
 obj={'protocol':'R40 bAbI Task 3 H1/H2/H3','freeze_status':'FROZEN_BEFORE_VALIDATION_ACCESS','created_utc':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'source_archive':'data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz','source_archive_sha256':expected_archive,'train_member':TRAIN,'train_sha256':TRAIN_SHA,'eval_member':VALID,'eval_sha256':digest(valid_bytes),'eval_member_bytes':len(valid_bytes),'test_accessed':False,'model_wheel_sha256':MODEL_WHEEL_SHA,'model_tree_sha256':model_tree,'package_freeze':packages,'code_sha256':{k:digest(p.read_bytes()) for k,p in CODE.items()},'train_mechanics_profile_sha256':digest((ROOT/'results/r40_task3_train_mechanics_20261205_r1/profile.json').read_bytes()),'spaCy_train_parity_profile_sha256':digest((ROOT/'results/r40_spacy_train_representation_20261205_r1/profile.json').read_bytes()),'seeds':[4101,4102,4103],'bootstrap_draws':10000,'bootstrap_seed':401040,'split_group':'story_id','hardware_preflight':{'platform':platform.platform(),'python':sys.version,'logical_cpus':__import__('os').cpu_count(),'device':'CPU only'},'hashing_scope':'Archive members were read only as bytes to record SHA-256/length. Validation rows were not decoded, parsed, printed, fitted or evaluated.'}
 MANIFEST.write_text(json.dumps(obj,indent=2)+'\n');print(json.dumps({k:obj[k] for k in ('freeze_status','train_member','train_sha256','eval_member','eval_sha256','eval_member_bytes','test_accessed','code_sha256')},indent=2))
if __name__=='__main__':main()
