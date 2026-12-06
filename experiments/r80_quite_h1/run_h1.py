#!/usr/bin/env python3
"""R80 train/dev H1 runner; no confirmation input is accepted."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,subprocess,sys,time
from collections import Counter,defaultdict
from pathlib import Path
for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[key]="1"
import numpy as np
import torch
from torch.utils.data import DataLoader
from transformers import AutoConfig,AutoModelForSeq2SeqLM,AutoTokenizer,get_linear_schedule_with_warmup
from problog import get_evaluatable
from problog.errors import InconsistentEvidenceError
from problog.program import PrologString

ROOT=Path(__file__).resolve().parents[2]
MODEL_ID="google/flan-t5-small"
MODEL_REV="0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"
SEEDS=(17,23,41)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def file_sha(p):return sha(Path(p).read_bytes())
def read_jsonl(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def stable_model_sha(model):
 h=hashlib.sha256()
 for name,t in sorted(model.state_dict().items()):
  x=t.detach().cpu().contiguous()
  h.update(name.encode()+b"\0");h.update(str(x.dtype).encode()+b"\0");h.update(str(tuple(x.shape)).encode()+b"\0");h.update(x.numpy().tobytes())
 return h.hexdigest()
def set_seed(seed):
 import random
 random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
 torch.use_deterministic_algorithms(True)
def collate(batch,tokenizer):
 ins=[x["input"] for x in batch];tg=[x["target"] for x in batch]
 x=tokenizer(ins,padding=True,truncation=True,max_length=384,return_tensors="pt")
 y=tokenizer(text_target=tg,padding=True,truncation=True,max_length=256,return_tensors="pt")["input_ids"]
 y[y==tokenizer.pad_token_id]=-100;x["labels"]=y
 return x
def construct_model(model_dir,pretrained,config):
 if pretrained:return AutoModelForSeq2SeqLM.from_pretrained(model_dir,local_files_only=True)
 return AutoModelForSeq2SeqLM.from_config(config)
def fit_one(data,tokenizer,model_dir,pretrained,seed,epoch_orders,threads):
 set_seed(seed);torch.set_num_threads(threads);config=AutoConfig.from_pretrained(model_dir,local_files_only=True)
 model=construct_model(model_dir,pretrained,config).cpu();model.train()
 steps=((len(data)+3)//4)*5;warmup=int(steps*.10)
 optimizer=torch.optim.AdamW(model.parameters(),lr=5e-5,weight_decay=.01)
 scheduler=get_linear_schedule_with_warmup(optimizer,num_warmup_steps=warmup,num_training_steps=steps)
 start=time.perf_counter();loss_sum=0.;steps_seen=0;epoch_metrics=[]
 for epoch in range(5):
  epoch_start=time.perf_counter();epoch_loss=0.;epoch_steps=0
  for start_idx in range(0,len(data),4):
   batch=collate([data[i] for i in epoch_orders[epoch][start_idx:start_idx+4]],tokenizer)
   batch={k:v.cpu() for k,v in batch.items()};optimizer.zero_grad(set_to_none=True)
   loss=model(**batch).loss;loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);optimizer.step();scheduler.step()
   lv=float(loss.detach());loss_sum+=lv;steps_seen+=1;epoch_loss+=lv;epoch_steps+=1
  em={"epoch":epoch+1,"mean_loss":epoch_loss/max(1,epoch_steps),"seconds":time.perf_counter()-epoch_start,"optimizer_steps":epoch_steps}
  epoch_metrics.append(em);print(json.dumps({"event":"epoch_complete","seed":seed,"method":"B_pretrained_flan_t5" if pretrained else "A_random_t5",**em}),flush=True)
 fit_s=time.perf_counter()-start;model.eval()
 pbytes=sum(t.numel()*t.element_size() for t in model.state_dict().values())
 mh=stable_model_sha(model)
 return model,{"fit_seconds":fit_s,"mean_train_loss":loss_sum/max(1,steps_seen),"optimizer_steps":steps_seen,"model_parameter_bytes":pbytes,"model_state_sha256":mh,"epoch_metrics":epoch_metrics,"training_threads":threads}
def generate_one(model,tokenizer,text):
 t=time.perf_counter();enc=tokenizer(text,truncation=True,max_length=384,return_tensors="pt");tok_s=time.perf_counter()-t
 t=time.perf_counter()
 with torch.inference_mode():out=model.generate(**enc,max_new_tokens=256,num_beams=1,do_sample=False)
 gen_s=time.perf_counter()-t
 return tokenizer.decode(out[0],skip_special_tokens=True).strip(),tok_s,gen_s,int(enc["input_ids"].shape[1]),int(out.shape[1])
def solve(program):
 t=time.perf_counter()
 try:
  result=get_evaluatable().create_from(PrologString(program)).evaluate()
 except InconsistentEvidenceError:return {"status":"inconsistent_evidence","probability":None,"solver_seconds":time.perf_counter()-t}
 except Exception as e:return {"status":"solver_error:"+type(e).__name__,"probability":None,"solver_seconds":time.perf_counter()-t}
 if len(result)!=1:return {"status":"query_count_error","probability":None,"solver_seconds":time.perf_counter()-t}
 try:v=float(next(iter(result.values())))
 except Exception:return {"status":"non_numeric_result","probability":None,"solver_seconds":time.perf_counter()-t}
 if not np.isfinite(v) or v<0 or v>1:return {"status":"invalid_probability","probability":None,"solver_seconds":time.perf_counter()-t}
 return {"status":"numeric","probability":v,"solver_seconds":time.perf_counter()-t}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--data-dir",type=Path,required=True);ap.add_argument("--model-dir",type=Path,required=True);ap.add_argument("--out",type=Path,required=True);ap.add_argument("--registered-commit",required=True);ap.add_argument("--method",choices=["A_random_t5","B_pretrained_flan_t5"]);ap.add_argument("--seed",type=int,choices=SEEDS);ap.add_argument("--threads",type=int,default=2,choices=(1,2,4));a=ap.parse_args()
 head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(["git","status","--porcelain"],cwd=ROOT,text=True).strip()
 if head!=a.registered_commit or dirty:raise SystemExit("CLEAN_REGISTERED_COMMIT_REQUIRED")
 if a.out.exists() and any(a.out.iterdir()):raise SystemExit("REFUSE_NONEMPTY_OUTPUT")
 dm=json.loads((a.data_dir/"data_manifest.json").read_text())
 if dm.get("stage")!="DEVELOPMENT_ONLY" or dm.get("confirmation_created"):raise SystemExit("DEV_ONLY_RUNNER_REFUSES_CONFIRMATION")
 if dm.get("builder_sha256")!=file_sha(ROOT/"experiments/r80_quite_h1/build_data.py") or dm.get("protocol_sha256")!=file_sha(ROOT/"research/R80_QUITE_H1_PRETRAINED_PGM_PROTOCOL.md"):raise SystemExit("DATA_BUILDER_OR_PROTOCOL_HASH_MISMATCH")
 for name in ("train.jsonl","development.jsonl"):
  if file_sha(a.data_dir/name)!=dm["splits"][name]["sha256"]:raise SystemExit("DATA_HASH_MISMATCH")
 if dm.get("runner_sha256")!=file_sha(Path(__file__).resolve()) or dm.get("verifier_sha256")!=file_sha(ROOT/"experiments/r80_quite_h1/verify_h1.py"):raise SystemExit("RUNNER_VERIFIER_HASH_MISMATCH")
 try:
  import importlib.metadata,transformers,tokenizers,sentencepiece
  assert transformers.__version__=="4.46.3" and tokenizers.__version__=="0.20.3" and importlib.metadata.version("problog")=="2.3.0"
 except Exception as e:raise SystemExit("DEPENDENCY_LOCK_MISMATCH: "+repr(e))
 train=read_jsonl(a.data_dir/"train.jsonl");dev=read_jsonl(a.data_dir/"development.jsonl")
 if len(train)!=583 or len(dev)!=187:raise SystemExit("R80_EXPECTED_TRAIN_DEV_ROW_COUNTS_MISMATCH")
 tokenizer=AutoTokenizer.from_pretrained(a.model_dir,local_files_only=True);config=AutoConfig.from_pretrained(a.model_dir,local_files_only=True)
 torch.set_num_threads(a.threads);a.out.mkdir(parents=True,exist_ok=False);records=[];route_metrics=[];model_runs=[]
 dev_qe=[x for x in dev if x["kind"]=="qe"]
 import random
 seed_orders={s:[[int(i) for i in np.random.default_rng(s+epoch).permutation(len(train))] for epoch in range(5)] for s in SEEDS}
 for pretrained,method in ((False,"A_random_t5"),(True,"B_pretrained_flan_t5")):
  if a.method and a.method!=method:continue
  for seed in SEEDS:
   if a.seed is not None and a.seed!=seed:continue
   model,fit_info=fit_one(train,tokenizer,a.model_dir,pretrained,seed,seed_orders[seed],a.threads)
   torch.set_num_threads(1)
   t=time.perf_counter();preds=[]
   for row in dev:
    pred,ts,gs,src_tokens,out_tokens=generate_one(model,tokenizer,row["input"])
    rec={"method":method,"seed":seed,"group":row["group"],"subnetwork":row["subnetwork"],"kind":row["kind"],"record_index":row["record_index"],"predicted_target":pred,"gold_target":row["target"],"program_exact_match":pred==row["target"],"tokenization_seconds":ts,"generation_seconds":gs,"source_tokens":src_tokens,"output_tokens":out_tokens}
    if row["kind"]=="qe":
     rec["answer_status"]=row["answer_status"]
     if row["answer_status"]=="numeric":rec["gold_answer"]=row["answer"]
    records.append(rec);preds.append(rec)
   pred_map={(r["group"],r["subnetwork"],r["kind"],r["record_index"]):r["predicted_target"] for r in preds}
   by_sub=defaultdict(list)
   for row in dev:by_sub[(row["group"],row["subnetwork"])].append(row)
   q_answer=[];prem_compile=[]
   for (group,subnet),rows in sorted(by_sub.items()):
    premises=sorted((r for r in rows if r["kind"]=="premise"),key=lambda r:r["record_index"])
    qes=sorted((r for r in rows if r["kind"]=="qe"),key=lambda r:r["record_index"])
    for r in premises:
     pr=next(x for x in preds if x["group"]==group and x["subnetwork"]==subnet and x["kind"]=="premise" and x["record_index"]==r["record_index"])
     prem_compile.append(pr["generation_seconds"]+pr["tokenization_seconds"])
    pred_prem="\n".join(pred_map[(group,subnet,"premise",r["record_index"])] for r in premises)
    gold_prem="\n".join(r["target"] for r in premises)
    for q in qes:
     qr=next(x for x in preds if x["group"]==group and x["subnetwork"]==subnet and x["kind"]=="qe" and x["record_index"]==q["record_index"])
     pred_result=solve(pred_prem+"\n"+qr["predicted_target"])
     gold_result=solve(gold_prem+"\n"+q["target"])
     if q["answer_status"]=="numeric":
      ok=pred_result["status"]=="numeric" and abs(pred_result["probability"]-q["answer"])<=1e-4
      gold_ok=gold_result["status"]=="numeric" and abs(gold_result["probability"]-q["answer"])<=1e-4
     else:
      ok=pred_result["status"]=="inconsistent_evidence";gold_ok=gold_result["status"]=="inconsistent_evidence"
     answerrec={"method":method,"seed":seed,"group":group,"subnetwork":subnet,"record_index":q["record_index"],"answer_status":q["answer_status"],"predicted_solver":pred_result,"gold_solver":gold_result,"predicted_correct":ok,"gold_program_correct":gold_ok}
     if q["answer_status"]=="numeric":answerrec["gold_answer"]=q["answer"]
     q_answer.append(answerrec)
   num=[r for r in q_answer if r["answer_status"]=="numeric"]
   valid_count=sum(r["predicted_solver"]["status"]=="numeric" for r in num)
   errors=[(r["predicted_solver"]["probability"]-r["gold_answer"]) for r in num if r["predicted_solver"]["status"]=="numeric"]
   pp=[x for x in preds if x["kind"]=="premise"];qp=[x for x in preds if x["kind"]=="qe"]
   premise_parser_s=sum(x["tokenization_seconds"]+x["generation_seconds"] for x in pp);qe_parser_s=sum(x["tokenization_seconds"]+x["generation_seconds"] for x in qp)
   overall={"method":method,"seed":seed,"answerable_qe":len(num),"numeric_accuracy":sum(r["predicted_correct"] for r in num)/max(1,len(num)),"rmse_numeric_valid":float(np.sqrt(np.mean(np.square(errors)))) if errors else None,"solver_valid_rate":valid_count/max(1,len(num)),"solver_valid_count":valid_count,"solver_status_counts":dict(Counter(r["predicted_solver"]["status"] for r in q_answer)),"undefined_qe":sum(r["answer_status"]=="undefined_posterior" for r in q_answer),"undefined_correct":sum(r["predicted_correct"] for r in q_answer if r["answer_status"]=="undefined_posterior"),"oracle_numeric_accuracy":sum(r["gold_program_correct"] for r in num)/max(1,len(num)),"gold_undefined_exact":all(r["gold_program_correct"] for r in q_answer if r["answer_status"]=="undefined_posterior"),"premise_program_exact_match_rate":sum(x["program_exact_match"] for x in pp)/max(1,len(pp)),"qe_program_exact_match_rate":sum(x["program_exact_match"] for x in qp)/max(1,len(qp)),"all_program_exact_match_rate":sum(x["program_exact_match"] for x in preds)/max(1,len(preds)),"query_results":q_answer,"premise_parser_tokenization_generation_seconds":premise_parser_s,"qe_parser_tokenization_generation_seconds":qe_parser_s,"prob_log_inference_seconds":sum(r["predicted_solver"]["solver_seconds"] for r in q_answer),"oracle_prob_log_inference_seconds":sum(r["gold_solver"]["solver_seconds"] for r in q_answer),"end_to_end_all_qe_seconds":qe_parser_s+premise_parser_s+sum(r["predicted_solver"]["solver_seconds"] for r in q_answer)}
   route_metrics.append(overall);model_runs.append({"method":method,"seed":seed,**fit_info,"inference_pairs":len(dev),"inference_generation_seconds":sum(x["generation_seconds"] for x in preds),"inference_tokenization_seconds":sum(x["tokenization_seconds"] for x in preds),"model_artifact_bytes":fit_info["model_parameter_bytes"],"model_directory_sha256":__import__('hashlib').sha256(''.join(sorted(file_sha(p) for p in a.model_dir.iterdir() if p.is_file())).encode()).hexdigest()})
   seed_path=a.out/f"predictions_{method}_{seed}.jsonl"
   seed_path.write_text("".join(json.dumps(r,sort_keys=True,ensure_ascii=False)+"\n" for r in preds))
   model.to("cpu");del model
   (a.out/f"intermediate_{method}_{seed}.json").write_text(json.dumps({"summary":overall,"fit":model_runs[-1],"prediction_file":seed_path.name,"prediction_sha256":file_sha(seed_path)},indent=2,sort_keys=True)+"\n")
 final_rows=[{"status":"R80_H1_DEVELOPMENT_SCREEN" if len(route_metrics)==6 else "R80_H1_PARTIAL_SEED_SCREEN","registered_commit":head,"runner_sha256":file_sha(Path(__file__).resolve()),"data_manifest_sha256":file_sha(a.data_dir/"data_manifest.json"),"train_sha256":file_sha(a.data_dir/"train.jsonl"),"development_sha256":file_sha(a.data_dir/"development.jsonl"),"model_id":MODEL_ID,"model_revision":MODEL_REV,"model_directory_artifacts_sha256":{p.name:file_sha(p) for p in sorted(a.model_dir.iterdir()) if p.is_file()},"transformers":__import__('transformers').__version__,"tokenizers":__import__('tokenizers').__version__,"torch":torch.__version__,"problog":"2.3.0","python":sys.version.split()[0],"platform":platform.platform(),"cpu_model":next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),'unknown'),"training_threads":a.threads,"latency_threads":1,"fit_examples":len(train),"development_examples":len(dev),"seed_results":model_runs,"query_results":route_metrics,"access_boundary":{"confirmation_created":False,"confirmation_scored":False,"official_test_requested":False,"HAILFINDER_development_scored":True,"raw_text_saved_in_repo":True}}]
 if len(route_metrics)!=6:
  final_rows[0]["completed_model_seeds"]=[{"method":x["method"],"seed":x["seed"]} for x in route_metrics]
  final_rows[0]["remaining_model_seeds"]=[{"method":m,"seed":s} for m in ("A_random_t5","B_pretrained_flan_t5") for s in SEEDS if not any(x["method"]==m and x["seed"]==s for x in route_metrics)]
  (a.out/"predictions.jsonl").write_text("".join(json.dumps(r,sort_keys=True,ensure_ascii=False)+"\n" for r in records));final_rows[0]["predictions_sha256"]=file_sha(a.out/"predictions.jsonl");final_rows[0]["predictions_rows"]=len(records)
  (a.out/"partial.json").write_text(json.dumps(final_rows[0],indent=2,sort_keys=True)+"\n");print(json.dumps({"status":"R80_H1_PARTIAL_SEED_SCREEN","completed_model_seeds":final_rows[0]["completed_model_seeds"],"remaining_model_seeds":final_rows[0]["remaining_model_seeds"]},indent=2));return
 # Recompute a compact gate summary while keeping seed-level results immutable above.
 gate={}
 for method in ("A_random_t5","B_pretrained_flan_t5"):
  xs=[r["numeric_accuracy"] for r in route_metrics if r["method"]==method];gate[method]={"mean_numeric_accuracy":float(np.mean(xs)),"minimum_seed_accuracy":float(min(xs))}
 gate["B_minus_A_pp"]=(gate["B_pretrained_flan_t5"]["mean_numeric_accuracy"]-gate["A_random_t5"]["mean_numeric_accuracy"])*100
 b_rows=[r for r in route_metrics if r["method"]=="B_pretrained_flan_t5"]
 all_oracle_exact=all(r["oracle_numeric_accuracy"]==1.0 and r["gold_undefined_exact"] for r in route_metrics)
 all_b_valid=all(r["solver_valid_rate"]>=.95 for r in b_rows)
 gate.update({"all_gold_oracle_exact":all_oracle_exact,"all_B_seeds_solver_valid_ge_95pct":all_b_valid})
 gate["continue_to_confirmation"]=bool(all_oracle_exact and all_b_valid and gate["B_pretrained_flan_t5"]["mean_numeric_accuracy"]>=.50 and gate["B_minus_A_pp"]>=5)
 final_rows[0]["development_gate"]=gate
 # Consolidation is a derived convenience copy; per-seed files remain the primary immutable outputs.
 (a.out/"predictions.jsonl").write_text("".join(json.dumps(r,sort_keys=True,ensure_ascii=False)+"\n" for r in records))
 final_rows[0]["predictions_sha256"]=file_sha(a.out/"predictions.jsonl");final_rows[0]["predictions_rows"]=len(records)
 (a.out/"summary.json").write_text(json.dumps(final_rows[0],indent=2,sort_keys=True)+"\n")
 print(json.dumps({"development_gate":gate,"status":"R80_H1_DEVELOPMENT_SCREEN_COMPLETE","confirmation_scored":False},indent=2))
if __name__=="__main__":main()
