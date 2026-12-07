"""Fail-closed checks that downstream stages use the frozen source commit."""
from __future__ import annotations
import hashlib
import json
import subprocess
from pathlib import Path


def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()


def verify_frozen_source(data_root: Path, *, require_head: bool = False):
    root=Path(data_root)
    freeze_path=root/'code_freeze.json'
    manifest_path=root/'input_manifest.json'
    freeze=json.loads(freeze_path.read_text())
    manifest=json.loads(manifest_path.read_text())
    if freeze.get('study_id')!='R101_TEACHER_DEPTH_PILOT_002' or freeze.get('stage')!='FROZEN_BEFORE_DATA':
        raise RuntimeError('invalid source freeze manifest')
    if manifest.get('source_commit')!=freeze.get('git_commit'):
        raise RuntimeError('input data and code freeze commits differ')
    if manifest.get('source_freeze_sha256')!=sha256(freeze_path):
        raise RuntimeError('input manifest does not bind current code freeze')
    review_path=root/'source_review_attestation.json'
    if (not review_path.is_file()
            or manifest.get('source_review_attestation_sha256')!=sha256(review_path)
            or manifest.get('source_review_decision')!='PASS_NO_BLOCKING_FINDINGS'):
        raise RuntimeError('input archive lacks its bound passing source-review attestation')
    review=json.loads(review_path.read_text())
    expected={'study_id':'R101_TEACHER_DEPTH_PILOT_002','reviewed_commit':freeze.get('git_commit'),
              'decision':'PASS_NO_BLOCKING_FINDINGS','scope':'R101_PILOT002_SOURCE_ONLY',
              'blocking_findings_resolved':True}
    if any(review.get(k)!=v for k,v in expected.items()):
        raise RuntimeError('source-review attestation does not match frozen source')
    # Data generation is separately required to start from the exact clean
    # reviewed HEAD. Later training/audit commits may advance HEAD; source
    # identity is still enforced by immutable per-file hashes below.
    current=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    if require_head and current!=freeze.get('git_commit'):
        raise RuntimeError('current HEAD differs from frozen pilot source')
    for item in freeze.get('files',[]):
        path=Path(item['path'])
        if not path.is_file() or sha256(path)!=item['sha256']:
            raise RuntimeError(f"frozen source mismatch: {item['path']}")
    return freeze,manifest
