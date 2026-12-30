"""Frozen R86 code/checkpoint hash helpers."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REQUIRED=frozenset({
'research/R86_MARKER_GNN_H3_CONFIRMATION_PLAN.md',
'experiments/r86_marker_gnn_h3/README.md',
'experiments/r86_marker_gnn_h3/common.py',
'experiments/r86_marker_gnn_h3/generate_confirm.py',
'experiments/r86_marker_gnn_h3/audit_confirm.py',
'experiments/r86_marker_gnn_h3/route_worker.py',
'experiments/r86_marker_gnn_h3/benchmark.py',
'experiments/r86_marker_gnn_h3/verify_h3.py',
'experiments/r86_marker_gnn_h3/mechanics_fixture.py',
'experiments/r86_marker_gnn_h3/environment.json',
'experiments/r85_gnn_adequacy/model.py',
'experiments/r85_gnn_adequacy/generate_fit_dev.py',
'experiments/r85_gnn_adequacy/common.py',
'experiments/r85_gnn_adequacy/verify_dev.py',
'experiments/r85_gnn_adequacy/code_lock.json',
'experiments/r84_marker_reachability/marker_runtime.py',
'results/r85_graph_equivariant_adequacy_20261207_r1/models/SHA256SUMS',
'results/r85_graph_equivariant_adequacy_20261207_r1/models/training_manifest.json',
'results/r85_graph_equivariant_adequacy_20261207_r1/models/seed_8517.pt',
'results/r85_graph_equivariant_adequacy_20261207_r1/models/seed_8529.pt',
'results/r85_graph_equivariant_adequacy_20261207_r1/models/seed_8543.pt',
})
def sha(path:Path)->str:
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def verify_lock(path:Path)->dict[str,str]:
 lock=json.loads(path.read_text())
 if set(lock)!=REQUIRED: raise ValueError(f'R86 lock set mismatch missing={sorted(REQUIRED-set(lock))} extra={sorted(set(lock)-REQUIRED)}')
 for rel,digest in lock.items():
  p=ROOT/rel
  if not p.is_file() or sha(p)!=digest: raise ValueError(f'R86 lock mismatch: {rel}')
 return lock
def verify_checkpoint_set(lock:dict[str,str])->dict[int,Path]:
 paths={s:ROOT/f'results/r85_graph_equivariant_adequacy_20261207_r1/models/seed_{s}.pt' for s in (8517,8529,8543)}
 models=ROOT/'results/r85_graph_equivariant_adequacy_20261207_r1/models'
 for line in (models/'SHA256SUMS').read_text().splitlines():
  h,n=line.split('  ',1)
  if sha(models/n)!=h: raise ValueError(f'R85 model archive checksum mismatch: {n}')
 manifest=json.loads((models/'training_manifest.json').read_text())
 if manifest.get('status')!='FIT_ONLY_COMPLETE_DEV_NOT_EVALUATED' or manifest.get('model_seeds')!=[8517,8529,8543]: raise ValueError('R85 training manifest status/seeds mismatch')
 recorded={r.get('seed'):r for r in manifest.get('runs',[])}
 for seed,p in paths.items():
  if lock.get(p.relative_to(ROOT).as_posix())!=sha(p) or recorded.get(seed,{}).get('checkpoint_sha256')!=sha(p): raise ValueError(f'checkpoint/code lock/training-manifest mismatch for seed {seed}')
 return paths
