#!/usr/bin/env python3
"""Reproduce a small REBEL output-format smoke probe on the R7 validation subset."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,resource,sys,time
from pathlib import Path
MODEL='Babelscape/rebel-large';REV='44eb6cb4585df284ce6c4d6a7013f83fe473c052'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--examples',required=True);ap.add_argument('--out',required=True);ap.add_argument('--model-cache',default=None);a=ap.parse_args()
 if a.model_cache:os.environ['HF_HOME']=str(Path(a.model_cache).resolve())
 import torch
 from transformers import AutoModelForSeq2SeqLM,AutoTokenizer
 torch.set_num_threads(1);tok=AutoTokenizer.from_pretrained(MODEL,revision=REV);model=AutoModelForSeq2SeqLM.from_pretrained(MODEL,revision=REV);model.eval()
 p=Path(a.examples);examples=[json.loads(x) for x in p.read_text().splitlines()];rows=[];t0=time.perf_counter()
 with torch.inference_mode():
  for ex in examples:
   for fact in ex['facts']:
    encoded=tok(fact['text'],return_tensors='pt')
    output=model.generate(**encoded,max_new_tokens=128,do_sample=False,num_beams=1)
    rows.append({'example_id':ex['example_id'],'text':fact['text'],'output':tok.decode(output[0],skip_special_tokens=False)})
 env={'model':MODEL,'revision':REV,'python':sys.version,'platform':platform.platform(),'visible_cpus':os.cpu_count(),'cpu_model_name':next((line.split(':',1)[1].strip() for line in open('/proc/cpuinfo') if line.startswith('model name')),'unknown'),'torch':torch.__version__,'transformers':__import__('transformers').__version__,'threads':torch.get_num_threads(),'dtype':'model default','backend':'PyTorch CPU','batch_size':1,'input_sha256':sha(p),'script_sha256':sha(__file__),'wall_seconds':time.perf_counter()-t0,'sentences':len(rows),'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024}
 Path(a.out).write_text(json.dumps({'environment':env,'outputs':rows},indent=2,ensure_ascii=False)+'\n');print(json.dumps(env,indent=2))
if __name__=='__main__':main()
