#!/usr/bin/env python3
"""Non-confirmatory 3-update CPU thread probe using R80 batch size 4."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,sys,time
from pathlib import Path
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
import numpy as np
import torch
import transformers,tokenizers
from transformers import AutoModelForSeq2SeqLM,AutoTokenizer

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--train-jsonl',type=Path,required=True);ap.add_argument('--model-dir',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--repeat-cycles',type=int,default=5);a=ap.parse_args()
 rows=[json.loads(s) for s in a.train_jsonl.read_text().splitlines() if s][:12];tok=AutoTokenizer.from_pretrained(a.model_dir,local_files_only=True)
 batches=[]
 for i in range(0,12,4):
  xs=tok([r['input'] for r in rows[i:i+4]],padding=True,truncation=True,max_length=384,return_tensors='pt')
  y=tok(text_target=[r['target'] for r in rows[i:i+4]],padding=True,truncation=True,max_length=256,return_tensors='pt')['input_ids'];y[y==tok.pad_token_id]=-100;batches.append((xs,y))
 measurements=[]
 for threads in (1,2,4):
  torch.manual_seed(17);np.random.seed(17);torch.set_num_threads(threads);torch.use_deterministic_algorithms(True)
  model=AutoModelForSeq2SeqLM.from_pretrained(a.model_dir,local_files_only=True);model.train();opt=torch.optim.AdamW(model.parameters(),lr=5e-5)
  t=time.perf_counter()
  for _ in range(a.repeat_cycles):
   for xs,y in batches:
    opt.zero_grad(set_to_none=True);loss=model(**xs,labels=y).loss;loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);opt.step()
  steps=len(batches)*a.repeat_cycles;seconds=time.perf_counter()-t;measurements.append({'threads':threads,'optimizer_steps':steps,'batch_size':4,'repeat_cycles':a.repeat_cycles,'seconds':seconds,'seconds_per_step':seconds/steps,'last_loss':float(loss.detach())});del model,opt
 report={'study':'R80 CPU thread feasibility probe','status':'NON_CONFIRMATORY_MECHANICS_ONLY','train_jsonl_sha256':sha(a.train_jsonl),'model_revision':'0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab','model_file_sha256':sha(a.model_dir/'model.safetensors'),'transformers':transformers.__version__,'tokenizers':tokenizers.__version__,'torch':torch.__version__,'python':sys.version.split()[0],'platform':platform.platform(),'thread_environment':{k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS')},'records':measurements,'scope_limit':f'{a.repeat_cycles} repetitions of three fixed batches; mechanics only, not predictive performance or serving benchmark'}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':main()
