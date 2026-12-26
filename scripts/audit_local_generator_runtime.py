#!/usr/bin/env python3
"""Read-only local inventory for pretrained text-generation model availability."""
from __future__ import annotations
import argparse, importlib.util, json, platform, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CHECK_ROOTS=(Path('/workspace/legacy-architecture-revival'),Path('/workspace/library-files'),Path('/workspace/shared'),Path.home()/'.cache/huggingface/hub')
WEIGHT_SUFFIXES={'.safetensors','.gguf','.onnx','.pt','.pth','.bin','.joblib'}
PACKAGES=('torch','transformers','tokenizers','sentencepiece','safetensors','onnxruntime','accelerate','llama_cpp')
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out'); a=ap.parse_args()
 roots=[]
 for path in CHECK_ROOTS:
  files=[]
  if path.exists():
   for p in path.rglob('*'):
    if p.is_file() and (p.suffix.lower() in WEIGHT_SUFFIXES or p.name in {'config.json','tokenizer.json','tokenizer.model'}):
     try: size=p.stat().st_size
     except OSError: size=None
     try: rel=p.relative_to(path).as_posix()
     except ValueError: rel=p.as_posix()
     files.append({'path':rel,'bytes':size,'suffix':p.suffix.lower()})
  roots.append({'path':str(path),'exists':path.exists(),'candidate_files':len(files),'files':files})
 packages={name:bool(importlib.util.find_spec(name)) for name in PACKAGES}
 hf=next(x for x in roots if x['path'].endswith('.cache/huggingface/hub'))
 report={'status':'LOCAL_GENERATOR_RUNTIME_INVENTORY','python':sys.version,'platform':platform.platform(),'roots':roots,'packages':packages,
  'local_hf_snapshots_present':bool(hf['files']),'pretrained_text_generator_ready':bool(hf['files']) and packages['torch'] and packages['transformers'] and packages['tokenizers'],
  'scope_note':'Read-only local paths and import availability only; no network, model download, API, or data accessed.'}
 payload=json.dumps(report,indent=2)+'\n'
 if a.out:
  out=Path(a.out); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(payload)
 print(payload,end='')
if __name__=='__main__': main()
