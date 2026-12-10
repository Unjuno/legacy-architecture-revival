#!/usr/bin/env python3
"""Measure fixed tokenizer input/target lengths on the R80 fit split only."""
from __future__ import annotations
import argparse,hashlib,json,platform,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import transformers,tokenizers
from transformers import AutoTokenizer

MODEL_ID="google/flan-t5-small"
MODEL_REV="0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--train-jsonl',type=Path,required=True);ap.add_argument('--tokenizer-dir',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 tok=AutoTokenizer.from_pretrained(a.tokenizer_dir,local_files_only=True)
 rows=[json.loads(s) for s in a.train_jsonl.read_text().splitlines() if s]
 assert len(rows)==583 and {r['split'] for r in rows}=={'train'}
 by=defaultdict(list)
 for r in rows:by[r['kind']].append(r)
 report={}
 for kind,xs in sorted(by.items()):
  ins=[len(tok(r['input'],truncation=False)['input_ids']) for r in xs]
  outs=[len(tok(text_target=r['target'],truncation=False)['input_ids']) for r in xs]
  report[kind]={'count':len(xs),'input_max':max(ins),'input_gt_384':sum(n>384 for n in ins),'input_p95':float(np.quantile(ins,.95)),'target_max':max(outs),'target_gt_256':sum(n>256 for n in outs),'target_p95':float(np.quantile(outs,.95)),'examples_truncated_either':sum(i>384 or o>256 for i,o in zip(ins,outs))}
 artifacts={p.name:sha(p) for p in sorted(a.tokenizer_dir.iterdir()) if p.is_file()}
 result={'study':'R80 fit-only token length audit','status':'NO_FIT_EXAMPLE_TRUNCATION','scope':'official-train fit rows only; no HAILFINDER or confirmation/test records','model_id':MODEL_ID,'model_revision':MODEL_REV,'tokenizer_artifact_sha256':artifacts,'train_sha256':sha(a.train_jsonl),'input_cap':384,'target_cap':256,'results':report,'transformers':transformers.__version__,'tokenizers':tokenizers.__version__,'python':sys.version.split()[0],'platform':platform.platform()}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main()
