#!/usr/bin/env python3
"""Independent inference and archive audit for the Task 19 GRU adequacy screen."""
from __future__ import annotations

import argparse, hashlib, json, random, sys, tarfile
from pathlib import Path
import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.babi_task19.feasibility import ARCHIVE, EXPECTED_ARCHIVE_SHA256, TRAIN_MEMBER, VALID_MEMBER, parse_split, read_member

DIRECTIONS=("north","south","east","west"); BOS="<BOS>"

class AuditSeq2Seq(nn.Module):
    def __init__(self,vocab_n,width):
        super().__init__(); self.embedding=nn.Embedding(vocab_n,32); self.encoder=nn.GRU(32,width,batch_first=True); self.decoder=nn.GRU(32,width,batch_first=True); self.output=nn.Linear(width,4)

def checksum(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def input_seq(ex):
    z=[]
    for s,d,o in ex["facts"]: z.extend(("<S>",s,"<D>",d,"<O>",o))
    return z+["<Q>","<SRC>",ex["source"],"<TGT>",ex["target"]]

def independent_predict(model, examples, vocab):
    model.eval(); outputs=[]
    with torch.no_grad():
        for ex in examples:
            x=torch.tensor([[vocab[t] for t in input_seq(ex)]],dtype=torch.long)
            _,h=model.encoder(model.embedding(x)); token=torch.tensor([[vocab[BOS]]]); pred=[]
            for _ in range(2):
                q,h=model.decoder(model.embedding(token),h); ix=int(model.output(q[:,-1]).argmax(-1).item()); pred.append(DIRECTIONS[ix]); token=torch.tensor([[vocab[DIRECTIONS[ix]]]])
            outputs.append(pred)
    return outputs

def story_ci(valid,preds,seed,reps=5000):
    groups={}
    for e,p in zip(valid,preds): groups.setdefault(int(e["story_id"]),[]).append(int(e["gold"]==p))
    ids=sorted(groups); rng=random.Random(seed); scores=[]
    for _ in range(reps):
        chosen=[rng.choice(ids) for _ in ids]; row=[x for k in chosen for x in groups[k]]; scores.append(sum(row)/len(row))
    scores.sort(); return [scores[int(.025*(reps-1))],scores[int(.975*(reps-1))]]

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--archive",type=Path,required=True); ap.add_argument("--source",type=Path,required=True); ap.add_argument("--run",type=Path,required=True); a=ap.parse_args()
    errors=[]
    if checksum(a.archive)!=EXPECTED_ARCHIVE_SHA256: errors.append("pinned dataset archive digest mismatch")
    with tarfile.open(a.archive,"r:gz") as tf:
        tr_raw=read_member(tf,TRAIN_MEMBER); va_raw=read_member(tf,VALID_MEMBER)
    train,_=parse_split(tr_raw,"train"); valid,vm=parse_split(va_raw,"validation")
    env=json.loads((a.run/"environment.json").read_text()); summ=json.loads((a.run/"summary.json").read_text()); vocab=json.loads((a.run/"vocabulary.json").read_text())
    if env.get("test_member_accessed") is not False: errors.append("run environment does not attest test remained unopened")
    if hashlib.sha256(tr_raw).hexdigest()!=env.get("train_member_sha256"): errors.append("train member digest mismatch")
    if hashlib.sha256(va_raw).hexdigest()!=env.get("validation_member_sha256"): errors.append("validation member digest mismatch")
    pred_rows=[json.loads(x) for x in (a.run/"validation_predictions.jsonl").read_text().splitlines()]
    expected={(w,s,i) for w in (64,128,256) for s in (11,22,33) for i in range(len(valid))}
    got={(int(x["width"]),int(x["seed"]),int(x["validation_index"])) for x in pred_rows}
    if got!=expected or len(got)!=len(pred_rows): errors.append("prediction rows missing, duplicated or out of scope")
    rowmap={(int(x["width"]),int(x["seed"]),int(x["validation_index"])):x for x in pred_rows}
    per_model={}
    for width in (64,128,256):
      for seed in (11,22,33):
        model=AuditSeq2Seq(len(vocab),width)
        cp=a.run/f"gru_width{width}_seed{seed}.pt"
        model.load_state_dict(torch.load(cp,map_location="cpu",weights_only=True))
        preds=independent_predict(model,valid,vocab)
        rows=[rowmap.get((width,seed,i),{}) for i in range(len(valid))]
        for i,(p,e,row) in enumerate(zip(preds,valid,rows)):
            if p!=row.get("prediction"): errors.append(f"independent prediction mismatch width={width} seed={seed} index={i}")
            if list(e["gold"])!=row.get("gold") or bool(p==e["gold"])!=row.get("correct"): errors.append(f"gold/correct mismatch width={width} seed={seed} index={i}")
            if len(p)!=2 or any(d not in DIRECTIONS for d in p): errors.append(f"invalid answer width={width} seed={seed} index={i}")
        accuracy=sum(p==e["gold"] for p,e in zip(preds,valid))/len(valid)
        met=next((m for m in summ["candidate_metrics"] if m["width"]==width and m["seed"]==seed),None)
        ci=story_ci(valid,preds,700000+100*width+seed)
        if met is None or abs(accuracy-met["validation_exact_accuracy"])>1e-12 or ci!=met["validation_story_cluster_bootstrap_95ci"]: errors.append(f"metrics/CI mismatch width={width} seed={seed}")
        per_model[f"{width}_{seed}"]=accuracy
    means={str(w):sum(per_model[f"{w}_{s}"] for s in (11,22,33))/3 for w in (64,128,256)}
    selected=min((64,128,256),key=lambda w:(-means[str(w)],w))
    decision="COMPARATOR_ADEQUACY_PASS" if means[str(selected)]>=.95 else "COMPARATOR_ADEQUACY_FAIL"
    if summ.get("selected_width")!=selected or summ.get("status")!=decision: errors.append("selection/adequacy decision mismatch")
    listed={line.split("  ",1)[1]:line.split("  ",1)[0] for line in (a.run/"SHA256SUMS").read_text().splitlines()}
    for name,digest in listed.items():
        p=a.run/name
        if not p.is_file() or checksum(p)!=digest: errors.append(f"archive checksum mismatch: {name}")
    result={"audit":"PASS" if not errors else "FAIL","errors":errors,"train_questions":len(train),"validation_questions":len(valid),"test_member_opened_by_verifier":False,"independent_validation_accuracy":per_model,"mean_accuracy_by_width":means,"selected_width":selected,"decision":decision}
    print(json.dumps(result,indent=2)); raise SystemExit(bool(errors))

if __name__=="__main__": main()
