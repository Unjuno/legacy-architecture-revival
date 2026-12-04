#!/usr/bin/env python3
"""R9 bAbI Task 17 frozen-encoder relation representation screen."""
import argparse, hashlib, json, os, platform, random, re, subprocess, sys, tarfile, time, resource
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz'
MEMBER='tasks_1-20_v1-2/en/qa17_positional-reasoning_train.txt'
MODEL='distilbert/distilbert-base-uncased'
REVISION='12040accade4e8a0f71eabdb258fecc2e7e948be'
SEEDS=(17,23,41)
RELATIONS=('above','below','to the left of','to the right of')
PARAPHRASES={'above':'higher than','below':'lower than','to the left of':'on the left side of','to the right of':'on the right side of'}
LABELS=('above','below','left','right')

# Candidate parsing is intentionally limited to bAbI Task 17's controlled fact/query grammar.
def load_stories():
    with tarfile.open(DATA,'r:gz') as archive:
        payload=archive.extractfile(MEMBER).read().decode('utf-8')
    stories=[]; current=None
    for line in payload.splitlines():
        if not line: continue
        num, rest=line.split(' ',1)
        if num=='1':
            current={'facts':[],'queries':[]}; stories.append(current)
        if current is None: raise ValueError('line before story start')
        parts=rest.split('\t')
        if len(parts)==1: current['facts'].append(parts[0])
        else: current['queries'].append({'text':parts[0],'answer':parts[1].strip().lower()})
    return stories,hashlib.sha256(DATA.read_bytes()).hexdigest()

def canonical_parse(text, query=False):
    body=text.strip()
    if query:
        if not (body.startswith('Is ') and body.endswith('?')): return None
        body=body[3:-1]
    else:
        if not body.endswith('.'): return None
        body=body[:-1]
    for rel in RELATIONS:
        needle=(' is '+rel+' ') if not query else (' '+rel+' ')
        if needle in body:
            left,right=body.split(needle,1)
            if query and left.startswith('Is '): left=left[3:]
            return left.strip().lower(),right.strip().lower(),rel
    return None

def fact_parts(text):
    body=text[:-1] if text.endswith('.') else text
    if ' is ' not in body: return None
    subject,rest=body.split(' is ',1)
    entities=sorted({x.lower() for x in re.findall(r'\b(?:the )?[a-z]+ (?:triangle|rectangle|square|sphere|circle|cube)\b',body,re.I)},key=len,reverse=True)
    obj=next((e for e in entities if rest.lower().endswith(e)),None)
    if obj is None: return None
    cue=rest[:-len(obj)].strip().lower()
    if not cue: return None
    return subject.strip().lower(),obj,cue

def query_parts(text):
    return canonical_parse(text,query=True)

def split_ids(n):
    ids=list(range(n))
    ids.sort(key=lambda i:hashlib.sha256(f'R9-task17-story-v1:{i+1:04d}'.encode()).hexdigest())
    return ids[:100],ids[100:]

def paraphrase(text):
    for a,b in PARAPHRASES.items():
        if ' is '+a+' ' in text: return text.replace(' is '+a+' ',' is '+b+' ',1)
    raise ValueError('unrecognized canonical fact: '+text)

def label_for_cue(cue):
    if cue in ('above','higher than'): return 'above'
    if cue in ('below','lower than'): return 'below'
    if cue in ('to the left of','on the left side of'): return 'left'
    if cue in ('to the right of','on the right side of'): return 'right'
    return None

def answer_graph(facts, queries):
    # Normalize each inverse pair to one directed axis relation and compute closure.
    edges={'vertical':set(),'horizontal':set()}
    for a,b,rel in facts:
        if rel=='above': edges['vertical'].add((a,b))
        elif rel=='below': edges['vertical'].add((b,a))
        elif rel=='left': edges['horizontal'].add((a,b))
        elif rel=='right': edges['horizontal'].add((b,a))
    for axis,edge in edges.items():
        changed=True
        while changed:
            changed=False
            new={(a,d) for a,b in edge for c,d in edge if b==c}
            if not new.issubset(edge): edge.update(new); changed=True
    out=[]
    for a,b,rel in queries:
        if rel=='above': yes=(a,b) in edges['vertical']
        elif rel=='below': yes=(b,a) in edges['vertical']
        elif rel=='left': yes=(a,b) in edges['horizontal']
        else: yes=(b,a) in edges['horizontal']
        out.append('yes' if yes else 'no')
    return out

def build_examples(stories, ids):
    records=[]
    for sid in ids:
        story=stories[sid]
        facts=[]
        for text in story['facts']:
            parsed=canonical_parse(text)
            if parsed is None: raise ValueError('canonical training fact parse failed '+text)
            a,b,r=parsed; facts.append((a,b,label_for_cue(r),text))
        queries=[]
        for q in story['queries']:
            parsed=query_parts(q['text'])
            if parsed is None: raise ValueError('canonical query parse failed '+q['text'])
            a,b,r=parsed; queries.append((a,b,label_for_cue(r),q['answer']))
        records.append({'story_id':sid+1,'facts':facts,'queries':queries})
    return records

def transformer():
    import torch
    from transformers import AutoModel,AutoTokenizer
    torch.set_num_threads(1)
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION)
    enc=AutoModel.from_pretrained(MODEL,revision=REVISION)
    enc.eval()
    for p in enc.parameters(): p.requires_grad_(False)
    return torch,tok,enc

def embeddings(torch,tok,enc,texts):
    with torch.no_grad():
        toks=tok(list(texts),padding=True,truncation=True,max_length=64,return_tensors='pt')
        return enc(**toks).last_hidden_state[:,0,:].detach()

def predict_batch(torch,tok,enc,head,texts):
    import torch.nn.functional as F
    e=embeddings(torch,tok,enc,texts)
    return head(e).argmax(-1).tolist()

def fit_head(torch,tok,enc,records,seed):
    import torch.nn as nn
    import torch.optim as optim
    random.seed(seed); torch.manual_seed(seed)
    xs=[]; ys=[]
    for rec in records:
        for a,b,r,text in rec['facts']:
            xs.append(text); ys.append(LABELS.index(r))
    x=embeddings(torch,tok,enc,xs); y=torch.tensor(ys,dtype=torch.long)
    head=nn.Linear(x.shape[1],len(LABELS)); opt=optim.AdamW(head.parameters(),lr=1e-2)
    rng=torch.Generator().manual_seed(seed)
    history=[]
    for epoch in range(100):
        order=torch.randperm(len(y),generator=rng)
        loss_sum=0.0
        for start in range(0,len(y),32):
            ix=order[start:start+32]; opt.zero_grad(); logits=head(x[ix]); loss=nn.functional.cross_entropy(logits,y[ix]); loss.backward(); opt.step(); loss_sum+=float(loss.detach())
        history.append(loss_sum)
    return head,history

def run_seed(seed,torch,tok,enc,train_records,dev_records):
    fit_start=time.perf_counter(); head,history=fit_head(torch,tok,enc,train_records,seed); fit_seconds=time.perf_counter()-fit_start
    import torch.nn.functional as F
    pred_rows=[]; query_rows=[]; compile_map={}
    cue_surfaces=list(RELATIONS)+list(PARAPHRASES.values())
    cue_sentences=[f'The red triangle is {cue} the blue square.' for cue in cue_surfaces]
    compile_start=time.perf_counter(); cue_idx=predict_batch(torch,tok,enc,head,cue_sentences)
    compile_seconds=time.perf_counter()-compile_start
    compile_map={cue_surfaces[i]:LABELS[cue_idx[i]] for i in range(len(cue_surfaces))}
    for rec in dev_records:
        for condition in ('canonical','paraphrase'):
            sent=[f[3] if condition=='canonical' else paraphrase(f[3]) for f in rec['facts']]
            pred=predict_batch(torch,tok,enc,head,sent)
            goldfacts=[(f[0],f[1],f[2]) for f in rec['facts']]
            a_facts=[]; b_facts=[]; c_facts=[]
            for j,text in enumerate(sent):
                fp=fact_parts(text)
                if fp is None:
                    pred_label=None; sub=obj=None; cue=''
                else:
                    sub,obj,cue=fp; pred_label=LABELS[pred[j]]
                pred_rows.append({'seed':seed,'story_id':rec['story_id'],'condition':condition,'fact_index':j,'text':text,'parsed_subject':sub,'parsed_object':obj,'cue':cue,'B_relation':pred_label,'gold_relation':goldfacts[j][2]})
                cp=canonical_parse(text)
                if cp: a_facts.append((cp[0],cp[1],label_for_cue(cp[2])))
                if fp and pred_label: b_facts.append((sub,obj,pred_label))
                if fp and cue in compile_map: c_facts.append((sub,obj,compile_map[cue]))
            qs=[]
            for qidx,q in enumerate(rec['queries']): qs.append((q[0],q[1],q[2]))
            outputs={'A':answer_graph(a_facts,qs),'B':answer_graph(b_facts,qs),'C':answer_graph(c_facts,qs),'O':answer_graph(goldfacts,qs)}
            for qi,q in enumerate(rec['queries']):
                for method,answers in outputs.items():
                    query_rows.append({'seed':seed,'story_id':rec['story_id'],'condition':condition,'query_index':qi,'method':method,'prediction':answers[qi],'gold':q[3]})
    return head,history,compile_map,pred_rows,query_rows,{'fit_seconds':fit_seconds,'cue_compilation_seconds':compile_seconds}

def metrics(rows):
    out={}
    for cond in ('canonical','paraphrase'):
        out[cond]={}
        for method in ('A','B','C','O'):
            rr=[r for r in rows if r['condition']==cond and r['method']==method]
            out[cond][method]={'correct':sum(r['prediction']==r['gold'] for r in rr),'total':len(rr),'accuracy':sum(r['prediction']==r['gold'] for r in rr)/len(rr) if rr else None}
    return out

def probe(route, runpath, seed=17):
    run_dir=ROOT/runpath; stories,_=load_stories(); split=json.loads((run_dir/'split.json').read_text()); dev=build_examples(stories,[i-1 for i in split['development_story_ids']]); training=json.loads((run_dir/'training.json').read_text()); models=json.loads((run_dir/'heads.json').read_text());
    torch=tok=enc=head=None; load_t=0.0
    if route=='B':
        t0=time.perf_counter(); torch,tok,enc=transformer(); import torch.nn as nn; head=nn.Linear(len(models[str(seed)]['weight'][0]),len(LABELS)); head.weight.data=torch.tensor(models[str(seed)]['weight']); head.bias.data=torch.tensor(models[str(seed)]['bias']); load_t=time.perf_counter()-t0
    cmap=training['compiled_cue_maps'][str(seed)]; durations=[]; checksum=0
    for rep in range(50):
        for rec in dev:
            texts=[paraphrase(x[3]) for x in rec['facts']]
            start=time.perf_counter_ns()
            if route=='A': facts=[(p[0],p[1],label_for_cue(p[2])) for text in texts if (p:=canonical_parse(text))]
            elif route=='C':
                facts=[]
                for text in texts:
                    p=fact_parts(text);
                    if p and p[2] in cmap: facts.append((p[0],p[1],cmap[p[2]]))
            else:
                pred=predict_batch(torch,tok,enc,head,texts); facts=[]
                for text,label in zip(texts,pred):
                    p=fact_parts(text)
                    if p: facts.append((p[0],p[1],LABELS[label]))
            queries=[(q[0],q[1],q[2]) for q in rec['queries']]; answers=answer_graph(facts,queries); checksum+=sum(x=='yes' for x in answers); durations.append((time.perf_counter_ns()-start)/1e6)
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    model_bytes=(sum(p.numel()*p.element_size() for p in enc.parameters())+sum(p.numel()*p.element_size() for p in head.parameters())) if route=='B' else len(json.dumps(cmap,sort_keys=True).encode()) if route=='C' else len(json.dumps(RELATIONS).encode())
    print(json.dumps({'route':route,'seed':seed,'story_path_ms':durations,'queries':len(durations)*8,'checksum':checksum,'process_peak_rss_kib':peak,'runtime_model_or_table_bytes':model_bytes,'model_load_seconds':load_t}))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--run'); ap.add_argument('--commit'); ap.add_argument('--probe',choices=['A','B','C']); ap.add_argument('--source-run'); ap.add_argument('--seed',type=int,default=17); args=ap.parse_args()
    if args.probe:
        probe(args.probe,args.source_run,args.seed); return
    if not args.run or not args.commit: raise SystemExit('--run and --commit are required for a research run')
    import torch
    actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    if actual!=args.commit: raise SystemExit(f'frozen source mismatch: expected {args.commit}, got {actual}')
    out=ROOT/args.run
    if out.exists(): raise SystemExit('refusing to overwrite existing run directory')
    stories,data_sha=load_stories(); train_ids,dev_ids=split_ids(len(stories))
    train_records=build_examples(stories,train_ids); dev_records=build_examples(stories,dev_ids)
    torch,tok,enc=transformer(); allpred=[]; allqueries=[]; models={}; histories={}; compiles={}; offline_times={}; t0=time.perf_counter()
    for seed in SEEDS:
        h,hist,cmap,pr,qr,offline=run_seed(seed,torch,tok,enc,train_records,dev_records)
        offline_times[str(seed)]=offline
        models[str(seed)]={'weight':h.weight.detach().tolist(),'bias':h.bias.detach().tolist()}; histories[str(seed)]=hist;compiles[str(seed)]=cmap;allpred+=pr;allqueries+=qr
    elapsed=time.perf_counter()-t0
    out.mkdir(parents=True)
    (out/'predictions.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in allpred))
    (out/'queries.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in allqueries))
    (out/'heads.json').write_text(json.dumps(models,sort_keys=True))
    (out/'training.json').write_text(json.dumps({'loss_sums':histories,'compiled_cue_maps':compiles,'offline_times':offline_times},sort_keys=True))
    split={'train_story_ids':[i+1 for i in train_ids],'development_story_ids':[i+1 for i in dev_ids],'source_member':MEMBER,'source_archive_sha256':data_sha}
    (out/'split.json').write_text(json.dumps(split,sort_keys=True,indent=2))
    summary={'status':'PREDICTIONS_GENERATED_PENDING_INDEPENDENT_VERIFICATION','seeds':list(SEEDS),'train_stories':len(train_ids),'development_stories':len(dev_ids),'query_rows':len(allqueries),'fact_rows':len(allpred),'metrics':metrics(allqueries),'fit_and_inference_wall_seconds':elapsed,'scope':'synthetic positional relation extraction and fixed graph closure; no H3 or historical-cause claim'}
    (out/'summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2))
    env={'python':platform.python_version(),'platform':platform.platform(),'torch':torch.__version__,'transformers':__import__('transformers').__version__,'model':MODEL,'revision':REVISION,'threads':torch.get_num_threads(),'device':'cpu','seed_values':list(SEEDS)}
    (out/'environment.json').write_text(json.dumps(env,sort_keys=True,indent=2))
    probes=[]
    for route in ('A','B','C'):
        cmd=[sys.executable,str(Path(__file__).resolve()),'--probe',route,'--source-run',args.run]
        r=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True,check=True); probes.append(json.loads(r.stdout.strip().splitlines()[-1]))
    (out/'runtime_probes.json').write_text(json.dumps(probes,sort_keys=True,indent=2))
    files=['predictions.jsonl','queries.jsonl','heads.json','training.json','split.json','summary.json','environment.json','runtime_probes.json']
    (out/'SHA256SUMS').write_text(''.join(f'{hashlib.sha256((out/f).read_bytes()).hexdigest()}  {f}\n' for f in files))
    print(summary['status'],summary['metrics'])
if __name__=='__main__': main()
