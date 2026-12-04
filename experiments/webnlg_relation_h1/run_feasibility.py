#!/usr/bin/env python3
"""Registered WebNLG+ train/dev entity-linked relation feasibility screen.

The runner has no test split constant or code path. It downloads only the
version-pinned official train/dev XML files and emits a CC BY-NC-SA data notice.
"""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, re, resource, shutil, subprocess, sys, tempfile, time
from collections import defaultdict, deque
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
UPSTREAM_GIT="https://gitlab.com/shimorina/webnlg-dataset.git"
REV="587fa698bec705efbefe72a235a6019c2b9b8b6c"
SPLITS=("train","dev")
SIZES=tuple(range(1,8))
XML_FILES_PER_SPLIT_SIZE={1:16,2:16,3:16,4:16,5:16,6:4,7:4}
TRAIN_LIMIT=100
DEV_LIMIT=50
SEEDS=(17,23,29)
MODEL_ID="distilbert/distilbert-base-uncased"
MODEL_REV="12040accade4e8a0f71eabdb258fecc2e7e948be"
MARKERS=("[SUBJ]","[/SUBJ]","[OBJ]","[/OBJ]")
TOKEN_RE=re.compile(r"\w+(?:['’]\w+)*",re.UNICODE)

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''): h.update(chunk)
    return h.hexdigest()
def json_write(p,obj):
    Path(p).parent.mkdir(parents=True,exist_ok=True)
    Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def is_xml_source_path(path): return path.endswith('.xml')
def acquire_sources(cache:Path):
    cache.mkdir(parents=True,exist_ok=True); manifests=[]
    if any(cache.iterdir()): raise FileExistsError(f"refusing nonempty source cache: {cache}")
    with tempfile.TemporaryDirectory(prefix='webnlg-r8-git-') as td:
        def git(*args): return subprocess.run(['git','-C',td,*args],check=True,capture_output=True,text=True)
        git('init','--quiet'); git('remote','add','origin',UPSTREAM_GIT)
        fetch=git('-c','protocol.version=2','fetch','--quiet','--filter=blob:none','--depth=1','origin',REV)
        fetched=git('rev-parse','FETCH_HEAD').stdout.strip()
        if fetched!=REV: raise RuntimeError(f"pinned source commit mismatch: {fetched}")
        listed=git('ls-tree','-r','--name-only','FETCH_HEAD','--','release_v3.0/en/train','release_v3.0/en/dev').stdout.splitlines()
        files=sorted(p for p in listed if is_xml_source_path(p) and p.startswith('release_v3.0/en/'))
        expected={(split,size) for split in SPLITS for size in SIZES}
        observed={(p.split('/')[2],int(p.split('/')[3].removesuffix('triples'))) for p in files if len(p.split('/'))==5}
        counts={(split,size):sum(1 for p in files if len(p.split('/'))==5 and p.split('/')[2]==split and int(p.split('/')[3].removesuffix('triples'))==size) for split in SPLITS for size in SIZES}
        if observed!=expected or any(counts[(split,size)]!=XML_FILES_PER_SPLIT_SIZE[size] for split in SPLITS for size in SIZES): raise RuntimeError(f"pinned train/dev source inventory incomplete: sizes={sorted(observed)} counts={counts}")
        git('sparse-checkout','init','--cone'); git('sparse-checkout','set','release_v3.0/en/train','release_v3.0/en/dev'); git('checkout','--quiet','--detach','FETCH_HEAD')
        if (Path(td)/'release_v3.0/en/test').exists(): raise RuntimeError("sparse checkout unexpectedly contains official test directory")
        for rel in files:
            src=Path(td)/rel; out=cache/rel
            if not src.is_file(): raise RuntimeError(f"train/dev source missing from sparse checkout: {rel}")
            out.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,out)
            b=out.read_bytes(); manifests.append({"path":rel,"bytes":len(b),"sha256":sha_bytes(b)})
    json_write(cache/"SOURCE_MANIFEST.json",{"upstream":UPSTREAM_GIT,"revision":REV,"license":"CC BY-NC-SA 4.0","acquisition":"git protocol v2; depth 1; blob:none filter; sparse checkout restricted to release_v3.0/en/train and release_v3.0/en/dev","test_payloads":"NOT_FETCHED","files":manifests})
    return manifests
def parse_triple_text(s):
    parts=[x.strip() for x in (s or '').split('|')]
    if len(parts)!=3 or not all(parts): raise ValueError(f"invalid modified triple: {s!r}")
    return tuple(parts)
def parse_source_file(path,split,size,category):
    root=ET.parse(path).getroot(); out=[]
    for e in root.iter('entry'):
        eid=e.get('eid'); actual_size=int(e.get('size',size))
        if actual_size!=size: raise ValueError(f"entry size/file directory mismatch: {path} {eid}")
        if not eid: raise ValueError(f"entry without eid: {path}")
        triples=[parse_triple_text(x.text) for x in e.findall('./modifiedtripleset/mtriple')]
        if not triples: raise ValueError(f"entry without modified triples: {path} {eid}")
        lexs=[]
        for lx in e.findall('./lex'):
            text=''.join(lx.itertext()).strip()
            if text: lexs.append({"lid":lx.get('lid') or '',"comment":lx.get('comment') or '',"text":text})
        if not lexs: raise ValueError(f"entry without lexicalizations: {path} {eid}")
        out.append({"split":split,"category":category,"size":actual_size,"eid":eid,"entry_key":f"{category}:{actual_size}:{eid}","triples":triples,"lexicalizations":lexs})
    return out
def select_entries(cache:Path,split,source_files):
    selected=[]; inventory={"files":0,"entries_before_sampling":0,"entries_selected":0}
    for size in SIZES:
        rels=[x for x in source_files if f"/{split}/{size}triples/" in x]
        bucket=[]
        for rel in rels:
            path=cache/rel; category=Path(rel).name.removesuffix('_allSolutions.xml').removesuffix('.xml')
            rows=parse_source_file(path,split,size,category)
            inventory['files']+=1; inventory['entries_before_sampling']+=len(rows)
            bucket.extend(rows)
        prefix=f"R8-WEBNLG-20261204:{split}:"
        bucket.sort(key=lambda r:hashlib.sha256((prefix+r['category']+":"+str(size)+":"+r['eid']).encode()).hexdigest())
        n=TRAIN_LIMIT if split=='train' else DEV_LIMIT
        selected.extend(bucket[:n])
    inventory['entries_selected']=len(selected)
    return selected,inventory
def tokens(s): return [(m.group(0).casefold(),m.start(),m.end()) for m in TOKEN_RE.finditer(s)]
def entity_tokens(s): return [x[0] for x in tokens(s.replace('_',' '))]
def spans_for_entities(text,entities):
    ts=tokens(text); spans={}; failures=[]
    for ent in sorted(set(entities)):
        needle=entity_tokens(ent)
        hits=[]
        if needle:
            for i in range(0,len(ts)-len(needle)+1):
                if [x[0] for x in ts[i:i+len(needle)]]==needle: hits.append((ts[i][1],ts[i+len(needle)-1][2]))
        if len(hits)!=1: failures.append({"entity":ent,"matches":len(hits)}); continue
        spans[ent]=hits[0]
    vals=sorted((a,b,e) for e,(a,b) in spans.items())
    overlap=[]
    for prev,cur in zip(vals,vals[1:]):
        if cur[0]<prev[1]: overlap.extend([prev[2],cur[2]])
    if overlap: failures.append({"overlap_entities":sorted(set(overlap))})
    return spans,failures
def mark_pair(text,s_span,o_span):
    items=[(s_span[0],s_span[1],MARKERS[0],MARKERS[1]),(o_span[0],o_span[1],MARKERS[2],MARKERS[3])]
    for a,b,open_tag,close_tag in sorted(items,reverse=True): text=text[:b]+close_tag+text[b:]; text=text[:a]+open_tag+text[a:]
    return text
def make_examples(entries):
    rows=[]; excludes=[]
    for e in entries:
        ents=sorted({x for s,_,o in e['triples'] for x in (s,o)})
        rels=defaultdict(set)
        for s,p,o in e['triples']: rels[(s,o)].add(p)
        for lx in e['lexicalizations']:
            spans,bad=spans_for_entities(lx['text'],ents)
            if bad:
                excludes.append({"entry_key":e['entry_key'],"lid":lx['lid'],"reason":bad}); continue
            pairs=[]
            for s in ents:
                for o in ents:
                    if s==o: continue
                    pairs.append({"subject":s,"object":o,"text":mark_pair(lx['text'],spans[s],spans[o]),"gold_relations":sorted(rels.get((s,o),set()))})
            rows.append({"split":e['split'],"category":e['category'],"size":e['size'],"eid":e['eid'],"entry_key":e['entry_key'],"lid":lx['lid'],"comment":lx['comment'],"text":lx['text'],"triples":[list(t) for t in e['triples']],"entities":ents,"pairs":pairs})
    return rows,excludes
def build_graph(triples):
    g=defaultdict(list)
    for s,p,o in triples:
        g[s].append((o,p,True)); g[o].append((s,p,False))
    for n in g: g[n].sort(key=lambda x:(x[0],x[1],not x[2]))
    return g
def marker_path(g,src,dst,cap=100000):
    q=deque([(src,(),frozenset((src,))) ]); expanded=0
    while q:
        node,path,seen=q.popleft(); expanded+=1
        if expanded>cap: return None,expanded,True
        if node==dst and path: return path,expanded,False
        for nxt,rel,fwd in g.get(node,()):
            if nxt not in seen: q.append((nxt,path+((rel,fwd),),seen|{nxt}))
    return None,expanded,False
def unique_gold_path(g,src,dst,cap=100000):
    q=deque([(src,(),frozenset((src,)))]); expanded=0; shortest=None; paths=set()
    while q:
        node,path,seen=q.popleft(); expanded+=1
        if expanded>cap: raise RuntimeError("gold path uniqueness diagnostic cap hit")
        if shortest is not None and len(path)>shortest: break
        if node==dst and path:
            shortest=len(path); paths.add(path); continue
        for nxt,rel,fwd in g.get(node,()):
            if nxt not in seen: q.append((nxt,path+((rel,fwd),),seen|{nxt}))
    if len(paths)!=1: return None
    return next(iter(paths))
def graph_queries(triples,known_properties):
    g=build_graph(triples); nodes=sorted(g); out=[]
    for s in nodes:
        for o in nodes:
            if s==o: continue
            path=unique_gold_path(g,s,o)
            if path and len(path)>=2 and all(label in known_properties for label,_ in path): out.append({"source":s,"target":o,"gold_path":[[x,y] for x,y in path]})
    return out
def expand_pair_predictions(row,pred_by_pair):
    triples=[]
    for pair in row['pairs']:
        for rel in pred_by_pair.get((pair['subject'],pair['object']),()): triples.append((pair['subject'],rel,pair['object']))
    return triples
def encode_targets(rows,classes):
    import numpy as np
    idx={x:i for i,x in enumerate(classes)}; y=np.zeros((len(rows),len(classes)),dtype='float32')
    for i,row in enumerate(rows):
        labs=row['gold_relations'] or ['NONE']
        for lab in labs:
            if lab in idx: y[i,idx[lab]]=1.
    return y
def classify_labels(rows,classes):
    labels=sorted({p for row in rows for pair in row['pairs'] for p in pair['gold_relations']})
    if not labels: raise RuntimeError("training sample has no relation labels")
    return labels+['NONE']
def flatten_pairs(rows):
    flat=[]
    for row in rows:
        for p in row['pairs']:
            flat.append({**p,"entry_key":row['entry_key'],"row_key":f"{row['entry_key']}:{row['lid']}"})
    return flat
def predict_sparse(train_pairs,dev_pairs,classes,run):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.multiclass import OneVsRestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import FeatureUnion
    from sklearn.metrics import f1_score
    import numpy as np, joblib
    texts=[x['text'] for x in train_pairs]; y=encode_targets(train_pairs,classes)
    vectorizer=FeatureUnion([('word',TfidfVectorizer(ngram_range=(1,2),analyzer='word',min_df=1,sublinear_tf=True)),('char',TfidfVectorizer(ngram_range=(2,5),analyzer='char',min_df=1,sublinear_tf=True))])
    t_vec=time.perf_counter(); X=vectorizer.fit_transform(texts); fit_vectorizer_s=time.perf_counter()-t_vec
    t_vec=time.perf_counter(); Xv=vectorizer.transform([x['text'] for x in dev_pairs]); transform_s=time.perf_counter()-t_vec; yv=encode_targets(dev_pairs,classes)
    best=None; models={}
    fit_seconds=0.; prediction_seconds=0.
    for c in (0.1,1.,10.):
        model=OneVsRestClassifier(LogisticRegression(C=c,max_iter=1000,solver='liblinear',random_state=17))
        t_fit=time.perf_counter(); model.fit(X,y); fit_seconds+=time.perf_counter()-t_fit
        t_pred=time.perf_counter(); scores=model.predict_proba(Xv); prediction_seconds+=time.perf_counter()-t_pred; pred=(scores>=.5).astype('uint8')
        score=float(f1_score(yv[:,:-1],pred[:,:-1],average='macro',zero_division=0))
        models[c]=(model,pred,scores,score)
        if best is None or (score,-c)>(best[0],-best[1]): best=(score,c)
    score,c=best; model,pred,scores,_=models[c]
    joblib.dump({"vectorizer":vectorizer,"model":model,"classes":classes,"C":c},run/'sparse_baseline.joblib',compress=3)
    out=[]
    for row,bits in zip(dev_pairs,pred): out.append(sorted(classes[i] for i,v in enumerate(bits) if v and classes[i]!='NONE'))
    return out,{"selected_C":c,"dev_macro_f1_for_C_selection":score,"train_pair_count":len(train_pairs),"feature_count":int(X.shape[1]),"vectorizer_fit_seconds":fit_vectorizer_s,"all_candidate_fit_seconds":fit_seconds,"dev_transform_seconds":transform_s,"three_candidate_dev_prediction_seconds":prediction_seconds,"checkpoint_bytes":(run/'sparse_baseline.joblib').stat().st_size}
def train_transformer(train_pairs,dev_pairs,classes,seed,run):
    import numpy as np, torch
    from torch.utils.data import DataLoader,Dataset
    from transformers import AutoTokenizer,AutoModel
    torch.manual_seed(seed); random.seed(seed); np.random.seed(seed); torch.set_num_threads(1)
    tok=AutoTokenizer.from_pretrained(MODEL_ID,revision=MODEL_REV)
    tok.add_special_tokens({"additional_special_tokens":list(MARKERS)})
    t_tok=time.perf_counter()
    train_enc=tok([x['text'] for x in train_pairs],truncation=True,max_length=192,padding=False)
    dev_enc=tok([x['text'] for x in dev_pairs],truncation=True,max_length=192,padding=False)
    tokenization_s=time.perf_counter()-t_tok
    train_y=torch.tensor(encode_targets(train_pairs,classes)); dev_y=torch.tensor(encode_targets(dev_pairs,classes))
    class Net(torch.nn.Module):
        def __init__(self):
            super().__init__(); self.encoder=AutoModel.from_pretrained(MODEL_ID,revision=MODEL_REV); self.encoder.resize_token_embeddings(len(tok)); self.drop=torch.nn.Dropout(.1); self.head=torch.nn.Linear(self.encoder.config.hidden_size,len(classes))
        def forward(self,input_ids,attention_mask): return self.head(self.drop(self.encoder(input_ids=input_ids,attention_mask=attention_mask).last_hidden_state[:,0]))
    net=Net(); opt=torch.optim.AdamW(net.parameters(),lr=2e-5); loss_fn=torch.nn.BCEWithLogitsLoss()
    class PairDataset(Dataset):
        def __len__(self): return len(train_pairs)
        def __getitem__(self,i): return {"input_ids":train_enc['input_ids'][i],"attention_mask":train_enc['attention_mask'][i],"target":train_y[i]}
    def collate(batch):
        encoded=tok.pad([{"input_ids":x['input_ids'],"attention_mask":x['attention_mask']} for x in batch],padding=True,return_tensors='pt')
        return encoded['input_ids'],encoded['attention_mask'],torch.stack([x['target'] for x in batch])
    dl=DataLoader(PairDataset(),batch_size=16,shuffle=True,generator=torch.Generator().manual_seed(seed),collate_fn=collate)
    t0=time.perf_counter(); net.train()
    for _epoch in range(3):
        for ids,mask,target in dl:
            opt.zero_grad(set_to_none=True); loss=loss_fn(net(ids,mask),target); loss.backward(); opt.step()
    train_s=time.perf_counter()-t0; net.eval(); preds=[]; probs=[]; t1=time.perf_counter()
    with torch.inference_mode():
        for i in range(0,len(dev_pairs),16):
            encoded=tok.pad([{k:dev_enc[k][j] for k in ('input_ids','attention_mask')} for j in range(i,min(i+16,len(dev_pairs)))],padding=True,return_tensors='pt')
            logits=net(encoded['input_ids'],encoded['attention_mask']); prob=logits.sigmoid(); probs.extend(prob.tolist()); preds.extend((prob>=.5).tolist())
    inference_s=time.perf_counter()-t1
    pred_labels=[]
    for bits in preds: pred_labels.append(sorted(classes[i] for i,v in enumerate(bits) if v and classes[i]!='NONE'))
    state={k:(v.detach().cpu().half() if v.is_floating_point() else v.detach().cpu()) for k,v in net.state_dict().items()}
    net.load_state_dict(state,strict=True);net.eval();replay=[];replay_t=time.perf_counter()
    with torch.inference_mode():
        for i in range(0,len(dev_pairs),16):
            encoded=tok.pad([{"input_ids":dev_enc['input_ids'][j],"attention_mask":dev_enc['attention_mask'][j]} for j in range(i,min(i+16,len(dev_pairs)))],padding=True,return_tensors='pt')
            replay.extend((net(encoded['input_ids'],encoded['attention_mask']).sigmoid()>=.5).tolist())
    checkpoint_replay_s=time.perf_counter()-replay_t
    if replay!=preds: raise RuntimeError(f"fp16 checkpoint does not exactly replay fp32 labels for seed {seed}")
    shard_limit=80*1024*1024;shards=[];current={};current_bytes=0
    for name,tensor in sorted(state.items()):
        size=tensor.numel()*tensor.element_size()
        if size>shard_limit: raise RuntimeError(f"checkpoint tensor exceeds shard size limit: {name} ({size} bytes)")
        if current and current_bytes+size>shard_limit:shards.append(current);current={};current_bytes=0
        current[name]=tensor;current_bytes+=size
    if current:shards.append(current)
    shard_files=[]
    for i,part in enumerate(shards):
        ck=run/f"distilbert_seed{seed}_shard{i:02d}.pt";torch.save({"state_dict":part,"serialization":"fp16"},ck);shard_files.append({"path":ck.name,"bytes":ck.stat().st_size})
    json_write(run/f"distilbert_seed{seed}_checkpoint.json",{"seed":seed,"serialization":"fp16","model_id":MODEL_ID,"revision":MODEL_REV,"classes":classes,"shards":shard_files,"exact_dev_label_replay":True})
    checkpoint_bytes=sum(x['bytes'] for x in shard_files)
    return pred_labels,{"seed":seed,"train_seconds":train_s,"tokenization_seconds":tokenization_s,"dev_inference_seconds":inference_s,"checkpoint_replay_seconds":checkpoint_replay_s,"dev_pair_count":len(dev_pairs),"dev_mean_inference_us_per_pair":1e6*inference_s/max(1,len(dev_pairs)),"checkpoint_bytes":checkpoint_bytes,"checkpoint_serialization":"fp16 sharded (fp32 evaluation; exact label replay)","checkpoint_shards":[x['path'] for x in shard_files],"parameter_count":sum(p.numel() for p in net.parameters()),"float32_parameter_bytes":sum(p.numel()*p.element_size() for p in net.parameters()),"padding":"dynamic batch padding; truncate at 192","peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
def metric_from_records(rows,model_edges,known_properties):
    """Compute pair, graph and fixed marker-query metrics from saved label sets."""
    known=set(known_properties); result={}; raw=[]; by_entry=defaultdict(lambda:defaultdict(list))
    for method,perrow in model_edges.items():
        tp=fp=fn=exact_pairs=0; npairs=0; prop_stats=defaultdict(lambda:{"tp":0,"fp":0,"fn":0,"support":0}); graph_tp=graph_fp=graph_fn=graph_exact=0; q_correct=q_total=0; bylen=defaultdict(lambda:[0,0]); pred_hash=[]; total_graph_build_s=0.; total_exec_s=0.
        for row in rows:
            gold=set(tuple(x) for x in row['triples']); predicted={tuple(x) for x in perrow[row['entry_key']+':'+row['lid']] if x[1] in known}; rel_gold={x for x in gold if x[1] in known}; graph_tp+=len(rel_gold&predicted); graph_fp+=len(predicted-rel_gold); graph_fn+=len(rel_gold-predicted); graph_exact+=int(rel_gold==predicted)
            rawrow={"method":method,"split":"dev","entry_key":row['entry_key'],"category":row['category'],"size":row['size'],"eid":row['eid'],"lid":row['lid'],"text":row['text'],"gold_triples":sorted([list(x) for x in rel_gold]),"predicted_triples":sorted([list(x) for x in predicted]),"pair_predictions":[],"path_queries":[]}
            for p in row['pairs']:
                truth=set(x for x in p['gold_relations'] if x in known); guess=set(r for s,r,o in predicted if s==p['subject'] and o==p['object']); tp+=len(truth&guess); fp+=len(guess-truth); fn+=len(truth-guess); npairs+=1; exact_pairs+=int(truth==guess)
                for prop in known:
                    hit=prop in truth; proposed=prop in guess; stat=prop_stats[prop]; stat['support']+=int(hit); stat['tp']+=int(hit and proposed); stat['fp']+=int(not hit and proposed); stat['fn']+=int(hit and not proposed)
                rawrow['pair_predictions'].append({"subject":p['subject'],"object":p['object'],"gold_seen_relations":sorted(truth),"predicted_relations":sorted(guess)})
            t0=time.perf_counter(); pred_g=build_graph(sorted(predicted)); graph_build_s=time.perf_counter()-t0; total_graph_build_s+=graph_build_s
            queries=graph_queries(sorted(rel_gold),known)
            for q in queries:
                t0=time.perf_counter(); got,expansions,capped=marker_path(pred_g,q['source'],q['target']); exec_s=time.perf_counter()-t0; total_exec_s+=exec_s
                goldpath=tuple((x[0],bool(x[1])) for x in q['gold_path']); q_total+=1; bylen[len(goldpath)][1]+=1; ok=(not capped and got==goldpath); q_correct+=int(ok); bylen[len(goldpath)][0]+=int(ok); by_entry[row['entry_key']][method].append(int(ok))
                rawrow['path_queries'].append({"source":q['source'],"target":q['target'],"gold_path":[list(x) for x in goldpath],"predicted_path":None if got is None else [list(x) for x in got],"correct":ok,"expansions":expansions,"cap_hit":capped,"graph_build_seconds_amortized":graph_build_s/max(1,len(queries)),"execution_seconds":exec_s})
            raw.append(rawrow)
        precision=tp/(tp+fp) if tp+fp else 0.; recall=tp/(tp+fn) if tp+fn else 0.; f1=2*precision*recall/(precision+recall) if precision+recall else 0.
        per_property={p:{**v,"precision":v['tp']/(v['tp']+v['fp']) if v['tp']+v['fp'] else 0.,"recall":v['tp']/(v['tp']+v['fn']) if v['tp']+v['fn'] else 0.,"f1":2*v['tp']/(2*v['tp']+v['fp']+v['fn']) if 2*v['tp']+v['fp']+v['fn'] else 0.} for p,v in sorted(prop_stats.items())}
        result[method]={"pair_positive_micro_precision":precision,"pair_positive_micro_recall":recall,"pair_positive_micro_f1":f1,"pair_positive_macro_precision":sum(x['precision'] for x in per_property.values())/len(per_property) if per_property else 0.,"pair_positive_macro_recall":sum(x['recall'] for x in per_property.values())/len(per_property) if per_property else 0.,"pair_positive_macro_f1":sum(x['f1'] for x in per_property.values())/len(per_property) if per_property else 0.,"per_property":per_property,"pair_exact_accuracy":exact_pairs/npairs if npairs else 0.,"graph_triple_precision":graph_tp/(graph_tp+graph_fp) if graph_tp+graph_fp else 0.,"graph_triple_recall":graph_tp/(graph_tp+graph_fn) if graph_tp+graph_fn else 0.,"graph_exact_accuracy":graph_exact/len(rows) if rows else 0.,"marker_query_accuracy":q_correct/q_total if q_total else None,"eligible_path_queries":q_total,"path_accuracy_by_length":{str(k):v[0]/v[1] for k,v in sorted(bylen.items())},"graph_rows":len(rows),"graph_build_total_seconds":total_graph_build_s,"marker_execution_total_seconds":total_exec_s,"mean_marker_execution_us_per_query":1e6*total_exec_s/max(1,q_total)}
    return result,raw,by_entry
def cluster_delta_ci(by_entry,method,reps=10000,seed=20261204):
    keys=sorted(by_entry); rng=random.Random(seed); deltas=[]
    if not keys: return [None,None]
    for _ in range(reps):
        sampled=[rng.choice(keys) for _ in keys]; a=[]; b=[]
        for key in sampled:
            a.extend(by_entry[key].get('A',[])); b.extend(by_entry[key].get(method,[]))
        if len(a)!=len(b): raise ValueError("paired query bootstrap alignment mismatch")
        deltas.append(sum(y-x for x,y in zip(a,b))/len(a) if a else 0.)
    deltas.sort(); return [deltas[int(.025*(reps-1))],deltas[int(.975*(reps-1))]]
def run(args):
    out=Path(args.run).resolve()
    import subprocess
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
    if args.registered_commit!=head or dirty: raise RuntimeError(f"clean registered commit required: expected={args.registered_commit}, actual={head}, dirty={bool(dirty)}")
    if out.exists() and any(out.iterdir()): raise FileExistsError(f"refusing nonempty run archive: {out}")
    out.mkdir(parents=True,exist_ok=True); cache=out/'source_cache'; t0=time.perf_counter()
    if args.reuse_source_cache:
        source=Path(args.reuse_source_cache).resolve(); manifest=json.loads((source/'SOURCE_MANIFEST.json').read_text())
        if manifest.get('revision')!=REV or manifest.get('license')!='CC BY-NC-SA 4.0': raise RuntimeError('reused source cache revision/license mismatch')
        covered={(x['path'].split('/')[2],int(x['path'].split('/')[3].removesuffix('triples'))) for x in manifest.get('files',[])}
        if covered!={(split,size) for split in SPLITS for size in SIZES}: raise RuntimeError(f"reused source cache has incomplete split/size coverage: {sorted(covered)}")
        counts={(split,size):sum(1 for x in manifest['files'] if x['path'].split('/')[2]==split and int(x['path'].split('/')[3].removesuffix('triples'))==size) for split in SPLITS for size in SIZES}
        if any(counts[(split,size)]!=XML_FILES_PER_SPLIT_SIZE[size] for split in SPLITS for size in SIZES): raise RuntimeError(f"reused source cache has incomplete file coverage: {counts}")
        for f in manifest.get('files',[]):
            p=source/f['path']
            if not p.exists() or p.stat().st_size!=f['bytes'] or sha_file(p)!=f['sha256']: raise RuntimeError(f"reused source cache integrity failure: {f['path']}")
        shutil.copytree(source,cache); source_manifest=manifest['files']; source_s=time.perf_counter()-t0
    else:
        source_manifest=acquire_sources(cache); source_s=time.perf_counter()-t0
    source_acquisition=json.loads((cache/'SOURCE_MANIFEST.json').read_text()).get('acquisition','UNKNOWN')
    prep_t=time.perf_counter()
    train_entries,train_inv=select_entries(cache,'train', [x['path'] for x in source_manifest]); dev_entries,dev_inv=select_entries(cache,'dev', [x['path'] for x in source_manifest])
    json_write(out/'selected_entries.json',{"train":[{"entry_key":e['entry_key'],"category":e['category'],"size":e['size'],"eid":e['eid']} for e in train_entries],"dev":[{"entry_key":e['entry_key'],"category":e['category'],"size":e['size'],"eid":e['eid']} for e in dev_entries]})
    train_rows,train_ex=make_examples(train_entries); dev_rows,dev_ex=make_examples(dev_entries)
    json_write(out/'inputs/train_records.json',train_rows); json_write(out/'inputs/dev_records.json',dev_rows)
    train_pairs=flatten_pairs(train_rows); dev_pairs=flatten_pairs(dev_rows)
    preprocessing_s=time.perf_counter()-prep_t
    classes=classify_labels(train_rows,classes=None)
    t0=time.perf_counter(); sparse_preds,sparse_info=predict_sparse(train_pairs,dev_pairs,classes,out); sparse_s=time.perf_counter()-t0
    train_props={p for r in train_rows for _,p,_ in r['triples']}
    perrow={"A":defaultdict(list)}
    for pair,labs in zip(dev_pairs,sparse_preds):
        for lab in labs: perrow['A'][pair['row_key']].append((pair['subject'],lab,pair['object']))
    for row in dev_rows: perrow['A'].setdefault(f"{row['entry_key']}:{row['lid']}",[])
    # O is the direct gold graph through the same query operator.
    perrow['O']={f"{r['entry_key']}:{r['lid']}":[tuple(x) for x in r['triples']] for r in dev_rows}
    seed_info=[]; model_preds={"A":sparse_preds}
    for seed in SEEDS:
        print(f"starting DistilBERT seed {seed}; train_pairs={len(train_pairs)} dev_pairs={len(dev_pairs)}",flush=True)
        t0=time.perf_counter(); pred,info=train_transformer(train_pairs,dev_pairs,classes,seed,out); info['total_model_wall_seconds']=time.perf_counter()-t0; seed_info.append(info); model_preds[f"B_seed{seed}"]=pred
        perrow[f"B_seed{seed}"]=defaultdict(list)
        for pair,labs in zip(dev_pairs,pred):
            for lab in labs: perrow[f"B_seed{seed}"][pair['row_key']].append((pair['subject'],lab,pair['object']))
        for row in dev_rows: perrow[f"B_seed{seed}"].setdefault(f"{row['entry_key']}:{row['lid']}",[])
    metrics,raw_predictions,by_entry=metric_from_records(dev_rows,perrow,train_props)
    (out/'dev_predictions.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in raw_predictions))
    paired_ci={k:cluster_delta_ci(by_entry,k) for k in by_entry and sorted({m for v in by_entry.values() for m in v if m!='A'})}
    # Report dev unseen-property support and extraction coverage separately.
    dev_props=defaultdict(int)
    for r in dev_rows:
        for _,p,_ in r['triples']: dev_props[p]+=1
    unseen={p:n for p,n in dev_props.items() if p not in train_props}
    bkeys=[k for k in metrics if k.startswith('B_')]
    b_f1=min((metrics[k]['pair_positive_micro_f1'] for k in bkeys),default=0.)
    b_query=min((metrics[k]['marker_query_accuracy'] for k in bkeys if metrics[k]['marker_query_accuracy'] is not None),default=0.)
    a_query=metrics['A']['marker_query_accuracy']; o_query=metrics['O']['marker_query_accuracy']
    status='FEASIBILITY_ADVANCE' if b_f1>=.80 and o_query is not None and o_query>=.95 and b_query>=a_query else 'FEASIBILITY_FAIL_CANDIDATE_ONLY'
    analysis={"status":status,"H1":"NOT_CONFIRMED","H2":"NOT_RUN","H3":"NOT_RUN","test_split":"NOT_ACCESSED","criteria":{"B_seen_property_positive_micro_f1_min":.80,"O_marker_path_accuracy_min":.95,"B_marker_path_accuracy_at_least_A":True,"B_each_seed_must_pass":True},"metrics":metrics,"paired_marker_query_accuracy_B_minus_A_entry_cluster_95ci":paired_ci,"bootstrap_replicates":10000,"bootstrap_seed":20261204,"train_properties":len(train_props),"dev_properties":len(dev_props),"dev_unseen_property_triples":sum(unseen.values()),"dev_total_triples":sum(dev_props.values()),"dev_unseen_property_support":unseen,"train_entry_inventory":train_inv,"dev_entry_inventory":dev_inv,"train_selected_entries":len(train_entries),"dev_selected_entries":len(dev_entries),"train_retained_lexicalizations":len(train_rows),"dev_retained_lexicalizations":len(dev_rows),"train_excluded_lexicalizations":len(train_ex),"dev_excluded_lexicalizations":len(dev_ex),"train_pair_count":len(train_pairs),"dev_pair_count":len(dev_pairs),"sparse_model":sparse_info,"sparse_fit_wall_seconds":sparse_s,"transformer_seeds":seed_info,"source_download_seconds":source_s,"data_preprocessing_and_pair_enumeration_seconds":preprocessing_s}
    analysis['source_acquisition']=source_acquisition
    json_write(out/'analysis.json',analysis); json_write(out/'source_manifest.json',{"upstream_revision":REV,"license":"CC BY-NC-SA 4.0","source_acquisition":source_acquisition,"test_payloads":"NOT_FETCHED","source_download_seconds":source_s,"files":source_manifest})
    json_write(out/'exclusions.json',{"train":train_ex,"dev":dev_ex})
    json_write(out/'environment.json',{"python":platform.python_version(),"platform":platform.platform(),"cpu":platform.processor(),"visible_cpu_count":os.cpu_count(),"torch":sys.modules.get('torch').__version__ if 'torch' in sys.modules else None,"cuda_available":sys.modules['torch'].cuda.is_available() if 'torch' in sys.modules else False,"transformers":sys.modules.get('transformers').__version__ if 'transformers' in sys.modules else None,"scikit_learn":__import__('sklearn').__version__,"model_id":MODEL_ID,"model_revision":MODEL_REV,"source_revision":REV,"source_hashes_recorded":True,"energy":"NOT_MEASURED"})
    (out/'DATA_NOTICE.md').write_text("# Data notice\n\nSelected WebNLG v3.0 English lexicalizations and modified RDF triples in this archive are adapted from the official `shimorina/webnlg-dataset` release at commit `"+REV+"`. Upstream license: CC BY-NC-SA 4.0. Attribution: Claire Gardent, Anastasia Shimorina, Shashi Narayan, Laura Perez-Beltrachini et al., WebNLG; cite Gardent et al. (2017), DOI 10.18653/v1/P17-1017, and Castro Ferreira et al. (2020), WebNLG+ 2020. These files are modified research inputs; noncommercial/share-alike terms apply. No endorsement is implied.\n")
    files=[]
    for p in sorted(out.rglob('*')):
        if p.is_file() and p.name!='SHA256SUMS': files.append(f"{sha_file(p)}  {p.relative_to(out).as_posix()}")
    (out/'SHA256SUMS').write_text('\n'.join(files)+'\n')
    print(json.dumps({"run":str(out),"status":status,"H1":"NOT_CONFIRMED","metrics":metrics},indent=2))
def self_check():
    assert is_xml_source_path('Airport_allSolutions.xml') and is_xml_source_path('Airport.xml')
    assert not is_xml_source_path('Airport')
    text="Arden likes painting near New Town."
    sp,bad=spans_for_entities(text,["Arden","painting","New_Town"])
    assert not bad and len(sp)==3
    triples=[("Arden","likes","painting"),("painting","near","New_Town")]
    path,_,cap=marker_path(build_graph(triples),"Arden","New_Town")
    assert not cap and path==(("likes",True),("near",True))
    assert mark_pair(text,sp['Arden'],sp['painting']).count('[SUBJ]')==1
    ambiguous=[("a","r1","b"),("b","r2","d"),("a","r3","c"),("c","r4","d")]
    assert unique_gold_path(build_graph(ambiguous),"a","d") is None
    row={"entry_key":"fixture","lid":"1","category":"fixture","size":2,"eid":"1","text":"Arden painting New_Town","triples":[list(x) for x in triples],"pairs":[{"subject":s,"object":o,"gold_relations":[p for ss,p,oo in triples if ss==s and oo==o]} for s in ("Arden","painting","New_Town") for o in ("Arden","painting","New_Town") if s!=o]}
    exact={"fixture:1":[tuple(x) for x in triples]}; partial={"fixture:1":[("Arden","likes","painting")]}
    met,raw,_=metric_from_records([row],{"O":exact,"A":partial},set(("likes","near")))
    assert met['O']['marker_query_accuracy']==1. and met['O']['graph_exact_accuracy']==1. and met['O']['pair_positive_micro_f1']==1.
    assert met['A']['marker_query_accuracy']<1. and len(raw)==2
    return {"span_match":"PASS","marker_path":"PASS","ambiguous_gold_path_exclusion":"PASS","oracle_and_degraded_route_metrics":"PASS","source_xml_filename_forms":"PASS","registered_splits":list(SPLITS),"test_path_present":False}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--run',type=Path); ap.add_argument('--registered-commit'); ap.add_argument('--reuse-source-cache',type=Path); ap.add_argument('--self-check',action='store_true'); a=ap.parse_args()
    if a.self_check: print(json.dumps(self_check(),indent=2)); return
    if not a.run or not a.registered_commit: ap.error('--run and --registered-commit required')
    run(a)
if __name__=='__main__': main()
