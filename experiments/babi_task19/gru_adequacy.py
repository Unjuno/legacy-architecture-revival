#!/usr/bin/env python3
"""Train-only/validation-only attention-free GRU adequacy screen for bAbI Task 19."""
from __future__ import annotations

import argparse, hashlib, json, os, platform, random, resource, subprocess, sys, tarfile, time
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"

import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.babi_task19.feasibility import ARCHIVE, EXPECTED_ARCHIVE_SHA256, TRAIN_MEMBER, VALID_MEMBER, parse_split, read_member, build_graph, bfs, marker_propagation, cpu_model

WIDTHS = (64, 128, 256)
SEEDS = (11, 22, 33)
MAX_EPOCHS, PATIENCE, BATCH = 100, 10, 128
DIRECTIONS = ("north", "south", "east", "west")
BOS = "<BOS>"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def seq(ex: dict) -> list[str]:
    toks = []
    for s, d, o in ex["facts"]:
        toks.extend(("<S>", s, "<D>", d, "<O>", o))
    toks.extend(("<Q>", "<SRC>", ex["source"], "<TGT>", ex["target"]))
    return toks


class Seq2Seq(nn.Module):
    def __init__(self, vocab_n: int, width: int):
        super().__init__()
        self.embedding = nn.Embedding(vocab_n, 32)
        self.encoder = nn.GRU(32, width, batch_first=True)
        self.decoder = nn.GRU(32, width, batch_first=True)
        self.output = nn.Linear(width, 4)

    def forward(self, x, lengths, decoder_input):
        packed = nn.utils.rnn.pack_padded_sequence(self.embedding(x), lengths.cpu(), batch_first=True, enforce_sorted=False)
        _, hidden = self.encoder(packed)
        decoded, _ = self.decoder(self.embedding(decoder_input), hidden)
        return self.output(decoded)


def collate(examples: list[dict], vocab: dict[str, int], label_ids: dict[str, int], device: torch.device):
    xs = [torch.tensor([vocab[t] for t in seq(e)], dtype=torch.long) for e in examples]
    lengths = torch.tensor([len(x) for x in xs], dtype=torch.long)
    x = pad_sequence(xs, batch_first=True, padding_value=vocab["<PAD>"]).to(device)
    y = torch.tensor([[label_ids[d] for d in e["gold"]] for e in examples], dtype=torch.long, device=device)
    bos = torch.full((len(examples), 1), vocab[BOS], dtype=torch.long)
    decoder_input = torch.cat((bos, torch.tensor([[vocab[d] for d in e["gold"][:1]] for e in examples], dtype=torch.long)), dim=1).to(device)
    return x, lengths, decoder_input, y


def predict(model, examples, vocab, label_ids, device):
    model.eval(); out=[]
    with torch.no_grad():
        for start in range(0, len(examples), BATCH):
            chunk=examples[start:start+BATCH]
            xs=[torch.tensor([vocab[t] for t in seq(e)],dtype=torch.long) for e in chunk]
            lengths=torch.tensor([len(x) for x in xs],dtype=torch.long)
            x=pad_sequence(xs,batch_first=True,padding_value=vocab["<PAD>"]).to(device)
            # Free-running greedy decoding, with no gold answer tokens.
            packed=nn.utils.rnn.pack_padded_sequence(model.embedding(x),lengths.cpu(),batch_first=True,enforce_sorted=False)
            _, hidden=model.encoder(packed)
            inp=torch.full((len(chunk),1),vocab[BOS],dtype=torch.long,device=device)
            pred=[]
            for _ in range(2):
                decoded,hidden=model.decoder(model.embedding(inp),hidden)
                ids=model.output(decoded[:,-1]).argmax(-1)
                pred.append(ids)
                inp=torch.tensor([[vocab[DIRECTIONS[int(i)]]] for i in ids.cpu()],dtype=torch.long,device=device)
            ids=torch.stack(pred,dim=1).cpu().tolist()
            out.extend([[DIRECTIONS[int(i)] for i in row] for row in ids])
    return out


def split_indices(train, seed):
    stories=sorted({int(e["story_id"]) for e in train})
    rng=random.Random(seed); rng.shuffle(stories)
    n=max(1, round(len(stories)*.10)); hold=set(stories[:n])
    fit=[i for i,e in enumerate(train) if int(e["story_id"]) not in hold]
    val=[i for i,e in enumerate(train) if int(e["story_id"]) in hold]
    return fit,val


def story_bootstrap(valid, preds, seed, reps=5000):
    by_story={}
    for ex,p in zip(valid,preds): by_story.setdefault(int(ex["story_id"]),[]).append(int(p==ex["gold"]))
    ids=sorted(by_story); rng=random.Random(seed); values=[]
    for _ in range(reps):
        chosen=[rng.choice(ids) for _ in ids]
        vals=[v for sid in chosen for v in by_story[sid]]
        values.append(sum(vals)/len(vals))
    values.sort()
    return [values[int(.025*(reps-1))],values[int(.975*(reps-1))]]


def run(out: Path, registered_commit: str):
    root=Path(__file__).resolve().parents[2]
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()
    dirty=subprocess.check_output(["git","status","--porcelain"],cwd=root,text=True).strip()
    if head!=registered_commit or dirty: raise RuntimeError(f"requires clean registered commit {registered_commit}; got {head}, dirty={bool(dirty)}")
    if sha(ARCHIVE)!=EXPECTED_ARCHIVE_SHA256: raise ValueError("bAbI source archive hash mismatch")
    if out.exists() and any(out.iterdir()): raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True)
    torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
    with tarfile.open(ARCHIVE,"r:gz") as tf:
        tr_raw=read_member(tf,TRAIN_MEMBER); va_raw=read_member(tf,VALID_MEMBER)
    train,train_meta=parse_split(tr_raw,"train"); valid,valid_meta=parse_split(va_raw,"validation")
    # All token/output inventories are derived exclusively from training examples.
    vocab_tokens={"<PAD>",BOS,"<S>","<D>","<O>","<Q>","<SRC>","<TGT>"}
    for ex in train:
        vocab_tokens.update(seq(ex)); vocab_tokens.update(ex["gold"])
    vocab={t:i for i,t in enumerate(sorted(vocab_tokens))}
    labels=sorted({",".join(e["gold"]) for e in train})
    train_directions={d for ex in train for d in ex["gold"]}
    if train_directions != set(DIRECTIONS): raise ValueError(f"train-derived direction classes differ from frozen output inventory: {sorted(train_directions)}")
    label_ids={d:i for i,d in enumerate(DIRECTIONS)}
    device=torch.device("cpu"); all_rows=[]; metrics=[]
    for width in WIDTHS:
      for seed in SEEDS:
        random.seed(seed); torch.manual_seed(seed)
        fit_idx,hold_idx=split_indices(train,seed); fit=[train[i] for i in fit_idx]; hold=[train[i] for i in hold_idx]
        model=Seq2Seq(len(vocab),width).to(device); opt=torch.optim.Adam(model.parameters(),lr=1e-3)
        best=-1.; best_epoch=0; best_state=None; stale=0; fit_start=time.perf_counter(); epoch_losses=[]
        for epoch in range(1,MAX_EPOCHS+1):
            model.train(); order=list(range(len(fit))); random.shuffle(order); total_loss=0.
            for start in range(0,len(order),BATCH):
                batch=[fit[i] for i in order[start:start+BATCH]]
                x,l,di,y=collate(batch,vocab,label_ids,device)
                opt.zero_grad(set_to_none=True); logits=model(x,l,di); loss=nn.functional.cross_entropy(logits.reshape(-1,4),y.reshape(-1)); loss.backward()
                nn.utils.clip_grad_norm_(model.parameters(),1.0); opt.step(); total_loss+=float(loss.item())*len(batch)
            hold_pred=predict(model,hold,vocab,label_ids,device)
            score=sum(p==e["gold"] for p,e in zip(hold_pred,hold))/len(hold)
            epoch_losses.append(total_loss/len(fit))
            if score>best:
                best=score; best_epoch=epoch; best_state={k:v.detach().cpu().clone() for k,v in model.state_dict().items()}; stale=0
            else: stale+=1
            if stale>=PATIENCE: break
        fit_s=time.perf_counter()-fit_start
        model.load_state_dict(best_state)
        model_path=out/f"gru_width{width}_seed{seed}.pt"; torch.save(model.state_dict(),model_path)
        preds=predict(model,valid,vocab,label_ids,device)
        correct=[p==e["gold"] for p,e in zip(preds,valid)]
        # Whole-process performance; validation inference only, full parser cost amortized and explicitly reported.
        times=[]
        predict(model,valid[:1],vocab,label_ids,device)
        for _ in range(5):
            t=time.perf_counter(); predict(model,valid,vocab,label_ids,device); times.append(time.perf_counter()-t)
        inference=float(sorted(times)[len(times)//2]); parser_s=float(valid_meta["input_parse_seconds"])
        param_bytes=sum(p.numel()*p.element_size() for p in model.parameters())
        m={"width":width,"seed":seed,"best_internal_epoch":best_epoch,"best_internal_holdout_accuracy":best,"epochs_run":epoch,"fit_seconds":fit_s,"validation_exact_accuracy":sum(correct)/len(correct),"validation_story_cluster_bootstrap_95ci":story_bootstrap(valid,preds,seed=700000+100*width+seed),"model_file_bytes":model_path.stat().st_size,"parameter_bytes":param_bytes,"validation_inference_median_seconds":inference,"predict_ms_per_question":1000*inference/len(valid),"parser_seconds_validation_shared":parser_s,"end_to_end_ms_per_question_including_shared_parse":1000*(inference+parser_s)/len(valid),"internal_train_loss_last":epoch_losses[-1]}
        metrics.append(m)
        for i,(ex,p,ok) in enumerate(zip(valid,preds,correct)):
            all_rows.append({"width":width,"seed":seed,"validation_index":i,"story_id":ex["story_id"],"gold":ex["gold"],"prediction":p,"correct":ok})
    means={str(w):sum(m["validation_exact_accuracy"] for m in metrics if m["width"]==w)/len(SEEDS) for w in WIDTHS}
    chosen=min(WIDTHS,key=lambda w:(-means[str(w)],w)); adequacy=means[str(chosen)]>=.95
    # Classical validation references: already-registered routines, unchanged.
    classic=[]
    for ex in valid:
        graph=build_graph(ex["facts"]); b,_=bfs(graph,ex["source"],ex["target"]); mp,_,_=marker_propagation(graph,ex["source"],ex["target"])
        classic.append({"bfs":b==ex["gold"],"marker":mp==ex["gold"]})
    summary={"status":"COMPARATOR_ADEQUACY_PASS" if adequacy else "COMPARATOR_ADEQUACY_FAIL","confirmatory_h3":False,"test_member_accessed_or_hashed":False,"selected_width":chosen,"selected_width_mean_validation_accuracy":means[str(chosen)],"validation_accuracy_by_width_mean":means,"threshold":.95,"selection_rule":"highest three-seed external validation mean; ties choose smaller width","train":{"path":TRAIN_MEMBER,**train_meta},"validation":{"path":VALID_MEMBER,**valid_meta,"n":len(valid)},"candidate_metrics":metrics,"classical_validation_accuracy":{"bfs":sum(x["bfs"] for x in classic)/len(classic),"marker":sum(x["marker"] for x in classic)/len(classic)},"model":{"architecture":"single-layer unidirectional GRU encoder + single-layer GRU decoder, 32-dimensional embedding, no attention, two-step greedy output","widths":WIDTHS,"seeds":SEEDS,"train_derived_direction_output_inventory":sorted(train_directions),"parameters":"Adam lr=0.001; batch 128; max 100 epochs; train-story 10% internal holdout; patience 10; gradient norm cap 1.0"},"environment":{"python":platform.python_version(),"torch":torch.__version__,"platform":platform.platform(),"cpu_model":cpu_model(),"torch_threads":torch.get_num_threads(),"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}}
    (out/"validation_predictions.jsonl").write_text("".join(json.dumps(x,separators=(",",":"))+"\n" for x in all_rows))
    (out/"vocabulary.json").write_text(json.dumps(vocab,sort_keys=True,indent=2)+"\n")
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    (out/"environment.json").write_text(json.dumps({"registered_commit":head,"runner":"experiments/babi_task19/gru_adequacy.py","source_archive_sha256":sha(ARCHIVE),"train_member_sha256":train_meta["sha256"],"validation_member_sha256":valid_meta["sha256"],"test_member_accessed":False},indent=2)+"\n")
    entries=[]
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name!="SHA256SUMS": entries.append(f"{sha(p)}  {p.relative_to(out).as_posix()}")
    (out/"SHA256SUMS").write_text("\n".join(entries)+"\n")
    return summary


def main():
    p=argparse.ArgumentParser(); p.add_argument("--run",type=Path,required=True); p.add_argument("registered_commit"); a=p.parse_args()
    print(json.dumps(run(a.run,a.registered_commit),indent=2))

if __name__=="__main__": main()
