#!/usr/bin/env python3
"""Train/validation-only relational GCN adequacy screen for bAbI Task 19."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, resource, subprocess, sys, tarfile, time
from pathlib import Path
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[k]="1"
import torch
from torch import nn
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.babi_task19.feasibility import ARCHIVE,EXPECTED_ARCHIVE_SHA256,TRAIN_MEMBER,VALID_MEMBER,parse_split,read_member,build_graph,bfs,marker_propagation,cpu_model

DIRECTIONS=("north","south","east","west"); SEEDS=(11,22,33); WIDTH=128; BATCH=128; MAX_EPOCHS=100; PATIENCE=10

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def prepare(examples):
    rows=[]; start=time.perf_counter()
    for ex in examples:
        nodes=sorted({x for s,_,o in ex["facts"] for x in (s,o)}|{ex["source"],ex["target"]})
        if len(nodes)>6: raise ValueError("Task 19 graph exceeds the six registered node slots")
        ids={n:i for i,n in enumerate(nodes)}
        x=torch.zeros((6,2),dtype=torch.float32); x[ids[ex["source"]],0]=1.; x[ids[ex["target"]],1]=1.
        a=torch.zeros((4,6,6),dtype=torch.float32)
        graph=build_graph(ex["facts"])
        for src,edges in graph.items():
            for direction,dst in edges:
                # A[relation,destination,source] so A @ node_state aggregates messages into destination.
                a[DIRECTIONS.index(direction),ids[dst],ids[src]]=1.
        rows.append((x,a,ids[ex["target"]],",".join(ex["gold"])))
    return rows,time.perf_counter()-start

def batch(rows,ids,device):
    x=torch.stack([r[0] for r in rows]).to(device); a=torch.stack([r[1] for r in rows]).to(device)
    target=torch.tensor([r[2] for r in rows],dtype=torch.long,device=device)
    y=torch.tensor([ids[r[3]] for r in rows],dtype=torch.long,device=device)
    return x,a,target,y

class RGCN(nn.Module):
    def __init__(self,n_classes,width=WIDTH):
        super().__init__(); self.root1=nn.Linear(2,width); self.rel1=nn.ModuleList(nn.Linear(2,width,bias=False) for _ in DIRECTIONS)
        self.root2=nn.Linear(width,width); self.rel2=nn.ModuleList(nn.Linear(width,width,bias=False) for _ in DIRECTIONS)
        self.classifier=nn.Linear(width,n_classes)
    def layer(self,x,a,root,rels):
        z=root(x)
        for i,layer in enumerate(rels): z=z+layer(torch.bmm(a[:,i],x))
        return torch.relu(z)
    def forward(self,x,a,target):
        h=self.layer(x,a,self.root1,self.rel1); h=self.layer(h,a,self.root2,self.rel2)
        return self.classifier(h[torch.arange(len(h),device=h.device),target])

def predict(model,rows,labels,device):
    model.eval(); out=[]
    labels_by_id=[label for label,_ in sorted(labels.items(),key=lambda item:item[1])]
    with torch.no_grad():
        for i in range(0,len(rows),BATCH):
            x,a,t,_=batch(rows[i:i+BATCH],labels,device); ix=model(x,a,t).argmax(-1).cpu().tolist()
            out.extend([labels_by_id[int(j)] for j in ix])
    return [p.split(",") for p in out]

def split_indices(train,seed):
    stories=sorted({int(e["story_id"]) for e in train}); random.Random(seed).shuffle(stories)
    hold=set(stories[:max(1,round(.10*len(stories)))])
    return [i for i,e in enumerate(train) if int(e["story_id"]) not in hold],[i for i,e in enumerate(train) if int(e["story_id"]) in hold]

def story_ci(valid,preds,seed,reps=5000):
    groups={}
    for ex,p in zip(valid,preds): groups.setdefault(int(ex["story_id"]),[]).append(int(p==ex["gold"]))
    ids=sorted(groups); rng=random.Random(seed); scores=[]
    for _ in range(reps):
        choose=[rng.choice(ids) for _ in ids]; vals=[v for sid in choose for v in groups[sid]]; scores.append(sum(vals)/len(vals))
    scores.sort(); return [scores[int(.025*(reps-1))],scores[int(.975*(reps-1))]]

def run(out:Path,registered_commit:str):
    root=Path(__file__).resolve().parents[2]
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip(); dirty=subprocess.check_output(["git","status","--porcelain"],cwd=root,text=True).strip()
    if head!=registered_commit or dirty: raise RuntimeError(f"clean registered commit required: {registered_commit}; current={head}, dirty={bool(dirty)}")
    if sha(ARCHIVE)!=EXPECTED_ARCHIVE_SHA256: raise ValueError("pinned source archive hash mismatch")
    if out.exists() and any(out.iterdir()): raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True); torch.set_num_threads(1); torch.use_deterministic_algorithms(True); device=torch.device("cpu")
    with tarfile.open(ARCHIVE,"r:gz") as tf: tr_raw=read_member(tf,TRAIN_MEMBER); va_raw=read_member(tf,VALID_MEMBER)
    train,tm=parse_split(tr_raw,"train"); valid,vm=parse_split(va_raw,"validation")
    labels=sorted({",".join(e["gold"]) for e in train}); label_ids={x:i for i,x in enumerate(labels)}
    if len(labels)!=12: raise ValueError(f"expected train-derived 12 answer classes, observed {len(labels)}")
    train_rows,train_encode_s=prepare(train); valid_rows,valid_encode_s=prepare(valid)
    metrics=[]; all_predictions=[]
    for seed in SEEDS:
        random.seed(seed); torch.manual_seed(seed)
        fit_idx,hold_idx=split_indices(train,seed); fit=[train_rows[i] for i in fit_idx]; hold=[train_rows[i] for i in hold_idx]
        model=RGCN(len(labels)).to(device); opt=torch.optim.Adam(model.parameters(),lr=1e-3); best=-1.; best_state=None; best_epoch=0; stale=0
        t0=time.perf_counter()
        for epoch in range(1,MAX_EPOCHS+1):
            model.train(); order=list(range(len(fit))); random.shuffle(order)
            for j in range(0,len(order),BATCH):
                selected=[fit[k] for k in order[j:j+BATCH]]; x,a,t,y=batch(selected,label_ids,device)
                opt.zero_grad(set_to_none=True); logits=model(x,a,t); loss=nn.functional.cross_entropy(logits,y); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(),1.0); opt.step()
            hp=predict(model,hold,label_ids,device); score=sum(p==r[3].split(",") for p,r in zip(hp,hold))/len(hold)
            if score>best: best=score; best_epoch=epoch; best_state={k:v.detach().cpu().clone() for k,v in model.state_dict().items()}; stale=0
            else: stale+=1
            if stale>=PATIENCE: break
        fit_s=time.perf_counter()-t0; model.load_state_dict(best_state)
        cp=out/f"rgcn_seed{seed}.pt"; torch.save(model.state_dict(),cp)
        preds=predict(model,valid_rows,label_ids,device); correct=[p==e["gold"] for p,e in zip(preds,valid)]
        times=[]; predict(model,valid_rows[:1],label_ids,device)
        for _ in range(5):
            t=time.perf_counter(); predict(model,valid_rows,label_ids,device); times.append(time.perf_counter()-t)
        infer=sorted(times)[len(times)//2]; params=sum(p.numel()*p.element_size() for p in model.parameters())
        metrics.append({"seed":seed,"best_internal_epoch":best_epoch,"best_internal_holdout_accuracy":best,"epochs_run":epoch,"fit_seconds":fit_s,"validation_exact_accuracy":sum(correct)/len(correct),"validation_story_cluster_bootstrap_95ci":story_ci(valid,preds,920000+seed),"model_file_bytes":cp.stat().st_size,"parameter_bytes":params,"validation_inference_seconds":infer,"predict_ms_per_question":1000*infer/len(valid),"validation_graph_encoding_seconds":valid_encode_s,"validation_complete_path_ms_per_question":1000*(infer+vm["input_parse_seconds"]+valid_encode_s)/len(valid)})
        all_predictions.extend({"seed":seed,"validation_index":i,"story_id":ex["story_id"],"gold":ex["gold"],"prediction":p,"correct":ok} for i,(ex,p,ok) in enumerate(zip(valid,preds,correct)))
    mean=sum(m["validation_exact_accuracy"] for m in metrics)/len(metrics); decision=mean>=.95 and min(m["validation_exact_accuracy"] for m in metrics)>=.90
    classic=[]
    for ex in valid:
        g=build_graph(ex["facts"]); b,_=bfs(g,ex["source"],ex["target"]); q,_,_=marker_propagation(g,ex["source"],ex["target"]); classic.append((b==ex["gold"],q==ex["gold"]))
    summary={"status":"COMPARATOR_ADEQUACY_PASS" if decision else "COMPARATOR_ADEQUACY_FAIL","confirmatory_h3":False,"test_member_accessed_or_hashed":False,"validation_mean_exact_accuracy":mean,"minimum_seed_accuracy":min(m["validation_exact_accuracy"] for m in metrics),"mean_threshold":.95,"per_seed_minimum_threshold":.90,"candidate_metrics":metrics,"classical_validation_accuracy":{"bfs":sum(x[0] for x in classic)/len(classic),"marker":sum(x[1] for x in classic)/len(classic)},"train":{"path":TRAIN_MEMBER,**tm},"validation":{"path":VALID_MEMBER,**vm,"n":len(valid)},"model":{"architecture":"2-layer relational graph convolution, relation-specific transforms + shared root transform, sum aggregation, target-node readout, 12 train-derived exact sequence classes","hidden_width":WIDTH,"node_features":["is_source","is_target"],"entity_name_embedding":False,"attention":False,"direction_order":DIRECTIONS,"train_classes":labels,"seeds":SEEDS,"parameters":"Adam lr=0.001; batch 128; max 100 epochs; story-grouped 10% train internal holdout; patience 10; gradient norm cap 1.0"},"environment":{"python":platform.python_version(),"torch":torch.__version__,"platform":platform.platform(),"cpu_model":cpu_model(),"threads":torch.get_num_threads(),"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}}
    (out/"validation_predictions.jsonl").write_text("".join(json.dumps(x,separators=(",",":"))+"\n" for x in all_predictions)); (out/"labels.json").write_text(json.dumps(labels,indent=2)+"\n"); (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    (out/"environment.json").write_text(json.dumps({"registered_commit":head,"runner":"experiments/babi_task19/rgcn_adequacy.py","source_archive_sha256":sha(ARCHIVE),"train_member_sha256":tm["sha256"],"validation_member_sha256":vm["sha256"],"test_member_accessed":False},indent=2)+"\n")
    sums=[]
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name!="SHA256SUMS": sums.append(f"{sha(p)}  {p.relative_to(out).as_posix()}")
    (out/"SHA256SUMS").write_text("\n".join(sums)+"\n"); return summary

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--run",type=Path,required=True); ap.add_argument("registered_commit"); a=ap.parse_args(); print(json.dumps(run(a.run,a.registered_commit),indent=2))
if __name__=="__main__": main()
