#!/usr/bin/env python3
"""Independent checkpoint and archive verifier for Task 19 R-GCN adequacy."""
from __future__ import annotations
import argparse, hashlib, json, random, sys, tarfile
from pathlib import Path
import torch
from torch import nn
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.babi_task19.feasibility import ARCHIVE,EXPECTED_ARCHIVE_SHA256,TRAIN_MEMBER,VALID_MEMBER,parse_split,read_member,build_graph

DIRECTIONS=("north","south","east","west"); WIDTH=128
class AuditRGCN(nn.Module):
    def __init__(self,nc):
        super().__init__(); self.root1=nn.Linear(2,WIDTH); self.rel1=nn.ModuleList(nn.Linear(2,WIDTH,bias=False) for _ in DIRECTIONS); self.root2=nn.Linear(WIDTH,WIDTH); self.rel2=nn.ModuleList(nn.Linear(WIDTH,WIDTH,bias=False) for _ in DIRECTIONS); self.classifier=nn.Linear(WIDTH,nc)
    def layer(self,x,a,root,rels):
        z=root(x)
        for r,f in enumerate(rels): z=z+f(torch.bmm(a[:,r],x))
        return torch.relu(z)
    def forward(self,x,a,t):
        h=self.layer(x,a,self.root1,self.rel1); h=self.layer(h,a,self.root2,self.rel2); return self.classifier(h[torch.arange(len(h)),t])

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def encode(exs):
    output=[]
    for ex in exs:
        names=sorted({v for s,_,o in ex["facts"] for v in (s,o)}|{ex["source"],ex["target"]}); ix={v:i for i,v in enumerate(names)}
        x=torch.zeros((6,2)); x[ix[ex["source"]],0]=1; x[ix[ex["target"]],1]=1; a=torch.zeros((4,6,6)); graph=build_graph(ex["facts"])
        for src,edges in graph.items():
            for d,dst in edges: a[DIRECTIONS.index(d),ix[dst],ix[src]]=1
        output.append((x,a,ix[ex["target"]]))
    return output

def infer(model,rows,labels):
    model.eval(); out=[]
    with torch.no_grad():
        for start in range(0,len(rows),128):
            rs=rows[start:start+128]; x=torch.stack([r[0] for r in rs]); a=torch.stack([r[1] for r in rs]); t=torch.tensor([r[2] for r in rs]); ids=model(x,a,t).argmax(-1).tolist(); out.extend(labels[int(i)].split(",") for i in ids)
    return out

def ci(valid,preds,seed,reps=5000):
    groups={}
    for e,p in zip(valid,preds): groups.setdefault(int(e["story_id"]),[]).append(int(p==e["gold"]))
    ids=sorted(groups); rng=random.Random(seed); vals=[]
    for _ in range(reps):
        picks=[rng.choice(ids) for _ in ids]; sample=[x for k in picks for x in groups[k]]; vals.append(sum(sample)/len(sample))
    vals.sort(); return [vals[int(.025*(reps-1))],vals[int(.975*(reps-1))]]

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--archive",type=Path,required=True); ap.add_argument("--run",type=Path,required=True); a=ap.parse_args(); errors=[]
    if digest(a.archive)!=EXPECTED_ARCHIVE_SHA256: errors.append("source archive digest mismatch")
    with tarfile.open(a.archive,"r:gz") as tf: tr_raw=read_member(tf,TRAIN_MEMBER); va_raw=read_member(tf,VALID_MEMBER)
    train,_=parse_split(tr_raw,"train"); valid,vm=parse_split(va_raw,"validation")
    env=json.loads((a.run/"environment.json").read_text()); s=json.loads((a.run/"summary.json").read_text()); labels=json.loads((a.run/"labels.json").read_text())
    if env.get("test_member_accessed") is not False: errors.append("environment does not attest test unopened")
    if hashlib.sha256(tr_raw).hexdigest()!=env.get("train_member_sha256"): errors.append("train source member digest mismatch")
    if hashlib.sha256(va_raw).hexdigest()!=env.get("validation_member_sha256"): errors.append("validation source member digest mismatch")
    if sorted({','.join(e['gold']) for e in train})!=labels: errors.append("output labels are not derived exactly from train")
    rows=[json.loads(x) for x in (a.run/"validation_predictions.jsonl").read_text().splitlines()]
    expected={(seed,i) for seed in (11,22,33) for i in range(len(valid))}; got={(int(x["seed"]),int(x["validation_index"])) for x in rows}
    if got!=expected or len(got)!=len(rows): errors.append("validation prediction coverage mismatch")
    table={(int(x["seed"]),int(x["validation_index"])):x for x in rows}; enc=encode(valid); accs={}
    for seed in (11,22,33):
        model=AuditRGCN(len(labels)); model.load_state_dict(torch.load(a.run/f"rgcn_seed{seed}.pt",map_location="cpu",weights_only=True)); pred=infer(model,enc,labels)
        for i,(ex,p) in enumerate(zip(valid,pred)):
            row=table[(seed,i)]
            if row.get("prediction")!=p or row.get("gold")!=ex["gold"] or row.get("correct")!=(p==ex["gold"]): errors.append(f"prediction mismatch seed={seed} index={i}")
            if not p or any(d not in DIRECTIONS for d in p): errors.append(f"invalid output seed={seed} index={i}")
        acc=sum(p==e["gold"] for p,e in zip(pred,valid))/len(valid); accs[str(seed)]=acc
        m=next((x for x in s["candidate_metrics"] if x["seed"]==seed),None)
        if m is None or abs(acc-m["validation_exact_accuracy"])>1e-12 or ci(valid,pred,920000+seed)!=m["validation_story_cluster_bootstrap_95ci"]: errors.append(f"metric mismatch seed={seed}")
    mean=sum(accs.values())/3; adequate=mean>=.95 and min(accs.values())>=.90
    if abs(mean-s["validation_mean_exact_accuracy"])>1e-12 or s["status"]!=("COMPARATOR_ADEQUACY_PASS" if adequate else "COMPARATOR_ADEQUACY_FAIL"): errors.append("registered summary decision mismatch")
    entries={z.split("  ",1)[1]:z.split("  ",1)[0] for z in (a.run/"SHA256SUMS").read_text().splitlines()}
    for name,h in entries.items():
        p=a.run/name
        if not p.is_file() or digest(p)!=h: errors.append(f"archive checksum mismatch: {name}")
    out={"audit":"PASS" if not errors else "FAIL","errors":errors,"train_questions":len(train),"validation_questions":len(valid),"test_member_opened_by_verifier":False,"accuracy_by_seed":accs,"mean_accuracy":mean,"adequacy":"PASS" if adequate else "FAIL"}
    print(json.dumps(out,indent=2)); raise SystemExit(bool(errors))

if __name__=="__main__": main()
