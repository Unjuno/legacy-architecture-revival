import json,time
from pathlib import Path
import torch
from transformers import AutoModelForSeq2SeqLM,AutoTokenizer
base=Path('/tmp/r80_hf_cache/models--google--flan-t5-small/snapshots/0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab')
rows=[json.loads(x) for x in Path('/tmp/r80_quite_h1_development_20261206_r3/train.jsonl').read_text().splitlines()[:12]]
tok=AutoTokenizer.from_pretrained(base,local_files_only=True)
xs=tok([r['input'] for r in rows],padding=True,truncation=True,max_length=384,return_tensors='pt')
y=tok(text_target=[r['target'] for r in rows],padding=True,truncation=True,max_length=256,return_tensors='pt')['input_ids'];y[y==tok.pad_token_id]=-100
for nth in (1,2,4):
 torch.set_num_threads(nth);m=AutoModelForSeq2SeqLM.from_pretrained(base,local_files_only=True);m.train();o=torch.optim.AdamW(m.parameters(),lr=5e-5)
 t=time.perf_counter()
 for _ in range(3):o.zero_grad(set_to_none=True);loss=m(**xs,labels=y).loss;loss.backward();o.step()
 sec=time.perf_counter()-t;print(json.dumps({'threads':nth,'three_batch_steps_seconds':sec,'seconds_per_step':sec/3,'loss':float(loss.detach())}),flush=True);del m,o
