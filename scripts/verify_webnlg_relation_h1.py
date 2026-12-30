#!/usr/bin/env python3
"""Independent audit for an R8 WebNLG train/dev feasibility archive.

This verifier never opens an official test path. It verifies source hashes,
sample selection, reconstructed inputs, candidate labels, saved predictions,
shortest paths, metrics, cluster intervals and archive checksums. It does not
refit either model.
"""
from __future__ import annotations
import argparse, hashlib, json, random, re, sys, datetime, xml.etree.ElementTree as ET
from collections import defaultdict, deque
from pathlib import Path

REV="587fa698bec705efbefe72a235a6019c2b9b8b6c"; SPLITS=("train","dev"); SIZES=range(1,8)
LIMITS={"train":100,"dev":50}; XML_FILES_PER_SPLIT_SIZE={1:16,2:16,3:16,4:16,5:16,6:4,7:4}; MARKERS=("[SUBJ]","[/SUBJ]","[OBJ]","[/OBJ]")
TOKEN=re.compile(r"\w+(?:['’]\w+)*",re.UNICODE)
def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p): return sha(Path(p).read_bytes())
def loadj(p): return json.loads(Path(p).read_text())
def check(cond,msg,errors):
    if not cond: errors.append(msg)
def parse_triple(raw):
    v=tuple(x.strip() for x in (raw or '').split('|'))
    if len(v)!=3 or not all(v): raise ValueError(f"bad triple {raw!r}")
    return v
def category_name(path):
    name=Path(path).name
    return name.removesuffix('_allSolutions.xml').removesuffix('.xml')
def parse_xml_source(path,split,size,category):
    root=ET.parse(path).getroot(); out=[]
    for e in root.iter('entry'):
        eid=e.get('eid'); actual=int(e.get('size',size))
        if actual!=size: raise ValueError(f"source size/file directory mismatch: {path} {eid}")
        if not eid: raise ValueError(f"source entry lacks eid: {path}")
        triples=[parse_triple(x.text) for x in e.findall('./modifiedtripleset/mtriple')]
        lexs=[{"lid":x.get('lid') or '',"comment":x.get('comment') or '',"text":''.join(x.itertext()).strip()} for x in e.findall('./lex') if ''.join(x.itertext()).strip()]
        out.append({"split":split,"category":category,"size":actual,"eid":eid,"entry_key":f"{category}:{actual}:{eid}","triples":triples,"lexicalizations":lexs})
    return out
def words(s): return [(m.group(0).casefold(),m.start(),m.end()) for m in TOKEN.finditer(s)]
def entity_words(s): return [x[0] for x in words(s.replace('_',' '))]
def independent_spans(text,entities):
    ts=words(text); spans={}; problems=[]
    for ent in sorted(set(entities)):
        needle=entity_words(ent); hits=[]
        for i in range(max(0,len(ts)-len(needle)+1)):
            if needle and [x[0] for x in ts[i:i+len(needle)]]==needle: hits.append((ts[i][1],ts[i+len(needle)-1][2]))
        if len(hits)!=1: problems.append(ent)
        else: spans[ent]=hits[0]
    ordered=sorted((a,b,e) for e,(a,b) in spans.items())
    if any(right[0]<left[1] for left,right in zip(ordered,ordered[1:])): problems.append("OVERLAP")
    return spans,problems
def independent_mark(text,s_span,o_span):
    for a,b,op,cl in sorted(((s_span[0],s_span[1],MARKERS[0],MARKERS[1]),(o_span[0],o_span[1],MARKERS[2],MARKERS[3])),reverse=True):
        text=text[:b]+cl+text[b:]; text=text[:a]+op+text[a:]
    return text
def rebuild_examples(entries):
    rows=[]; exclusions=[]
    for e in entries:
        entities=sorted({v for s,_,o in e['triples'] for v in (s,o)}); gold=defaultdict(set)
        for s,p,o in e['triples']: gold[(s,o)].add(p)
        for lx in e['lexicalizations']:
            spans,bad=independent_spans(lx['text'],entities)
            if bad: exclusions.append({"entry_key":e['entry_key'],"lid":lx['lid']}); continue
            pairs=[]
            for s in entities:
                for o in entities:
                    if s!=o: pairs.append({"subject":s,"object":o,"text":independent_mark(lx['text'],spans[s],spans[o]),"gold_relations":sorted(gold.get((s,o),set()))})
            rows.append({"split":e['split'],"category":e['category'],"size":e['size'],"eid":e['eid'],"entry_key":e['entry_key'],"lid":lx['lid'],"comment":lx['comment'],"text":lx['text'],"triples":[list(x) for x in e['triples']],"entities":entities,"pairs":pairs})
    return rows,exclusions
def adjacency(triples):
    g=defaultdict(list)
    for s,p,o in triples:
        g[s].append((o,p,True)); g[o].append((s,p,False))
    for n in g:g[n].sort(key=lambda x:(x[0],x[1],not x[2]))
    return g
def shortest_paths(g,src,dst):
    q=deque([(src,(),frozenset((src,)))]); best=None; paths=set()
    while q:
        node,path,seen=q.popleft()
        if best is not None and len(path)>best: break
        if node==dst and path:
            best=len(path); paths.add(path); continue
        for nxt,p,forward in g.get(node,()):
            if nxt not in seen:q.append((nxt,path+((p,forward),),seen|{nxt}))
    return paths
def unique_oracle_queries(triples,known):
    g=adjacency(triples); out=[]
    for s in sorted(g):
        for o in sorted(g):
            if s==o:continue
            paths=shortest_paths(g,s,o)
            if len(paths)!=1:continue
            path=next(iter(paths))
            if len(path)>=2 and all(p in known for p,_ in path):out.append((s,o,path))
    return out
def exhaustive_pred_path(g,src,dst):
    # Mirror the registered marker executor's deterministic BFS contract:
    # sorted adjacency plus first shortest path wins. Keep this implementation
    # separate from marker_path in the runner so expansion counts and saved
    # routes are independently replayed.
    q=deque([(src,(),frozenset((src,)))]); expanded=0
    while q:
        node,path,seen=q.popleft(); expanded+=1
        if expanded>100000:return None,expanded,True
        if node==dst and path:return path,expanded,False
        for nxt,p,forward in g.get(node,()):
            if nxt not in seen:q.append((nxt,path+((p,forward),),seen|{nxt}))
    return None,expanded,False
def bootstrap_ci(by_entry,method):
    keys=sorted(by_entry); rng=random.Random(20261204); draws=[]
    for _ in range(10000):
        chosen=[rng.choice(keys) for _ in keys]; a=[]; b=[]
        for key in chosen:a.extend(by_entry[key].get('A',[]));b.extend(by_entry[key].get(method,[]))
        if len(a)!=len(b):raise ValueError("unpaired path outcomes")
        draws.append(sum(y-x for x,y in zip(a,b))/len(a) if a else 0.)
    draws.sort(); return [draws[249],draws[9749]]
def independently_recompute_models(run,train_rows,dev_rows,raw,errors):
    """Reload saved fitted weights and verify every dev pair prediction."""
    import numpy as np, joblib, torch
    from transformers import AutoConfig,AutoModel,AutoTokenizer
    torch.set_num_threads(1)
    train_props=sorted({p for row in train_rows for _,p,_ in row['triples']}); classes=train_props+['NONE']
    pairs=[p for row in dev_rows for p in row['pairs']]; texts=[p['text'] for p in pairs]
    raw_by_method=defaultdict(dict)
    for item in raw:
        key=f"{item['entry_key']}:{item['lid']}";raw_by_method[item['method']][key]=item
    # Recompute sparse vectorizer + classifier outputs from serialized artifacts.
    bundle=joblib.load(run/'sparse_baseline.joblib'); check(bundle['classes']==classes,'sparse model class ordering mismatch',errors)
    sparse_scores=bundle['model'].predict_proba(bundle['vectorizer'].transform(texts)); sparse_bits=(sparse_scores>=.5)
    pos=0
    for row in dev_rows:
        item=raw_by_method['A'].get(f"{row['entry_key']}:{row['lid']}")
        if item is None: errors.append(f"A prediction record missing: {row['entry_key']}:{row['lid']}"); continue
        by_pair={(x['subject'],x['object']):set(x['predicted_relations']) for x in item['pair_predictions']}
        for p in row['pairs']:
            expected={classes[i] for i,v in enumerate(sparse_bits[pos]) if v and classes[i]!='NONE'}; actual=by_pair.get((p['subject'],p['object']),set())
            check(actual==expected,f"sparse refit prediction mismatch at {row['entry_key']}:{row['lid']} {p['subject']}->{p['object']}",errors);pos+=1
    # Reconstruct DistilBERT from its pinned config and the archived fine-tuned state dict.
    tokenizer=AutoTokenizer.from_pretrained('distilbert/distilbert-base-uncased',revision='12040accade4e8a0f71eabdb258fecc2e7e948be')
    tokenizer.add_special_tokens({"additional_special_tokens":["[SUBJ]","[/SUBJ]","[OBJ]","[/OBJ]"]})
    encoded=tokenizer(texts,truncation=True,max_length=192,padding='max_length',return_tensors='pt')
    config=AutoConfig.from_pretrained('distilbert/distilbert-base-uncased',revision='12040accade4e8a0f71eabdb258fecc2e7e948be')
    class Net(torch.nn.Module):
        def __init__(self):
            super().__init__();self.encoder=AutoModel.from_config(config);self.encoder.resize_token_embeddings(len(tokenizer));self.drop=torch.nn.Dropout(.1);self.head=torch.nn.Linear(self.encoder.config.hidden_size,len(classes))
        def forward(self,ids,mask): return self.head(self.drop(self.encoder(input_ids=ids,attention_mask=mask).last_hidden_state[:,0]))
    for seed in (17,23,29):
        ck=loadj(run/f'distilbert_seed{seed}_checkpoint.json')
        check(ck.get('classes')==classes,f"B seed {seed} class ordering mismatch",errors)
        check(ck.get('serialization')=='fp16' and ck.get('exact_dev_label_replay') is True,f"B seed {seed} checkpoint manifest mismatch",errors)
        state={}
        for shard in ck.get('shards',[]):
            payload=torch.load(run/shard['path'],map_location='cpu',weights_only=True)
            check(payload.get('serialization')=='fp16',f"B seed {seed} shard format mismatch: {shard['path']}",errors)
            for name,value in payload.get('state_dict',{}).items():
                if name in state: errors.append(f"B seed {seed} duplicate state tensor: {name}")
                state[name]=value
        net=Net();net.load_state_dict(state,strict=True);net.eval();bits=[]
        with torch.inference_mode():
            for i in range(0,len(pairs),16):bits.extend((net(encoded['input_ids'][i:i+16],encoded['attention_mask'][i:i+16]).sigmoid()>=.5).tolist())
        method=f"B_seed{seed}";pos=0
        for row in dev_rows:
            item=raw_by_method[method].get(f"{row['entry_key']}:{row['lid']}")
            if item is None:errors.append(f"{method} prediction record missing: {row['entry_key']}:{row['lid']}");continue
            by_pair={(x['subject'],x['object']):set(x['predicted_relations']) for x in item['pair_predictions']}
            for p in row['pairs']:
                expected={classes[i] for i,v in enumerate(bits[pos]) if v and classes[i]!='NONE'};actual=by_pair.get((p['subject'],p['object']),set())
                check(actual==expected,f"{method} model replay mismatch at {row['entry_key']}:{row['lid']} {p['subject']}->{p['object']}",errors);pos+=1
def audit(run:Path):
    errors=[]; manifest=loadj(run/'source_manifest.json'); check(manifest.get('upstream_revision')==REV,'source revision mismatch',errors)
    check(manifest.get('license')=='CC BY-NC-SA 4.0','license notice mismatch',errors)
    files=manifest.get('files',[]); test_paths=[x.get('path','') for x in files if '/test/' in x.get('path','')]
    check(not test_paths,'test-source path found in manifest',errors)
    for f in files:
        p=run/'source_cache'/f['path']
        if not p.exists(): errors.append(f"source file missing: {f['path']}");continue
        if p.stat().st_size!=f['bytes'] or file_sha(p)!=f['sha256']:errors.append(f"source file hash/size mismatch: {f['path']}")
    selected=loadj(run/'selected_entries.json'); source_entries={s:[] for s in SPLITS}
    for f in files:
        rel=f['path']; parts=rel.split('/')
        if len(parts)!=5 or parts[2] not in SPLITS:errors.append(f"unexpected source path {rel}");continue
        split=parts[2]; size=int(parts[3].removesuffix('triples')); category=category_name(rel)
        source_entries[split].extend(parse_xml_source(run/'source_cache'/rel,split,size,category))
    observed={(p.split('/')[2],int(p.split('/')[3].removesuffix('triples'))) for p in (f.get('path','') for f in files) if len(p.split('/'))==5}
    expected_coverage={(split,size) for split in SPLITS for size in SIZES}
    check(observed==expected_coverage,f"source split/size coverage mismatch: observed={sorted(observed)} expected={sorted(expected_coverage)}",errors)
    file_counts={(split,size):sum(1 for f in files if len(f.get('path','').split('/'))==5 and f['path'].split('/')[2]==split and int(f['path'].split('/')[3].removesuffix('triples'))==size) for split in SPLITS for size in SIZES}
    check(all(file_counts[(split,size)]==XML_FILES_PER_SPLIT_SIZE[size] for split in SPLITS for size in SIZES),f"source file-count coverage mismatch: {file_counts}",errors)
    expected_selected={}
    for split,entries in source_entries.items():
        prefix=f"R8-WEBNLG-20261204:{split}:"
        chosen=[]
        for size in SIZES:
            bucket=[e for e in entries if e['size']==size]
            bucket.sort(key=lambda e:hashlib.sha256((prefix+e['category']+":"+str(size)+":"+e['eid']).encode()).hexdigest())
            chosen.extend(bucket[:LIMITS[split]])
        expected_selected[split]=[{"entry_key":e['entry_key'],"category":e['category'],"size":e['size'],"eid":e['eid']} for e in chosen]
        check(selected.get(split)==expected_selected[split],f"{split} deterministic selection mismatch",errors)
    rebuilt={}; exclusions={}
    for split in SPLITS:
        lookup={e['entry_key']:e for e in source_entries[split]}
        missing=[x['entry_key'] for x in expected_selected[split] if x['entry_key'] not in lookup]
        check(not missing,f"{split} selected source entry missing: {missing[:3]}",errors)
        ordered=[lookup[x['entry_key']] for x in expected_selected[split] if x['entry_key'] in lookup]
        rebuilt[split],exclusions[split]=rebuild_examples(ordered)
    for split in SPLITS:
        saved=loadj(run/f'inputs/{split}_records.json')
        check(saved==rebuilt[split],f"{split} input/mention/pair reconstruction mismatch",errors)
    train_props={p for r in rebuilt['train'] for _,p,_ in r['triples']}
    raw=[json.loads(x) for x in (run/'dev_predictions.jsonl').read_text().splitlines()]
    independently_recompute_models(run,rebuilt['train'],rebuilt['dev'],raw,errors)
    methods={'A','O','B_seed17','B_seed23','B_seed29'}
    check({x.get('method') for x in raw}==methods,'prediction method set mismatch',errors)
    dev=rebuilt['dev']; by_key={f"{r['entry_key']}:{r['lid']}":r for r in dev}; groups=defaultdict(lambda:defaultdict(list)); metric={}
    for method in sorted(methods):
        subset=[x for x in raw if x.get('method')==method]; check(len(subset)==len(dev),f"{method}: row count mismatch",errors)
        tp=fp=fn=exact_pair=pair_n=gtp=gfp=gfn=gexact=qcorrect=qn=0; pathlen=defaultdict(lambda:[0,0]); rows_by_key={}; prop_stats=defaultdict(lambda:{'tp':0,'fp':0,'fn':0,'support':0})
        for x in subset:
            key=f"{x['entry_key']}:{x['lid']}"; rows_by_key[key]=x; source=by_key.get(key)
            if source is None:errors.append(f"{method}: unknown source record {key}");continue
            gold={tuple(t) for t in source['triples'] if t[1] in train_props}; pred={tuple(t) for t in x['predicted_triples']}
            check(all(t[1] in train_props and (t[0],t[2]) in {(p['subject'],p['object']) for p in source['pairs']} for t in pred),f"{method}: prediction outside candidate or label set at {key}",errors)
            check({tuple(t) for t in x['gold_triples']}==gold,f"{method}: saved filtered gold mismatch at {key}",errors)
            gtp+=len(gold&pred);gfp+=len(pred-gold);gfn+=len(gold-pred);gexact+=int(gold==pred)
            expected_pairs=[]
            for p in source['pairs']:
                truth=sorted(r for r in p['gold_relations'] if r in train_props); guess=sorted(r for s,r,o in pred if (s,o)==(p['subject'],p['object']))
                expected_pairs.append({"subject":p['subject'],"object":p['object'],"gold_seen_relations":truth,"predicted_relations":guess})
                tset=set(truth);pset=set(guess);tp+=len(tset&pset);fp+=len(pset-tset);fn+=len(tset-pset);pair_n+=1;exact_pair+=int(tset==pset)
                for prop in train_props:
                    hit=prop in tset;proposed=prop in pset;stat=prop_stats[prop];stat['support']+=int(hit);stat['tp']+=int(hit and proposed);stat['fp']+=int(not hit and proposed);stat['fn']+=int(hit and not proposed)
            check(x['pair_predictions']==expected_pairs,f"{method}: pair audit mismatch at {key}",errors)
            eligible=unique_oracle_queries(sorted(gold),train_props); pred_g=adjacency(sorted(pred)); savedq=x['path_queries']; check(len(savedq)==len(eligible),f"{method}: eligible path count mismatch at {key}",errors)
            for (s,o,goldpath),qrow in zip(eligible,savedq):
                guess,exp,capped=exhaustive_pred_path(pred_g,s,o);ok=(not capped and guess==goldpath)
                gold_json=[list(v) for v in goldpath];guess_json=None if guess is None else [list(v) for v in guess]
                check(qrow['source']==s and qrow['target']==o and qrow['gold_path']==gold_json,f"{method}: query/gold order mismatch at {key}",errors)
                check(qrow['predicted_path']==guess_json and qrow['correct']==ok and qrow['cap_hit']==capped and qrow['expansions']==exp,f"{method}: independent path mismatch at {key} {s}->{o}",errors)
                qn+=1; qcorrect+=int(ok);pathlen[len(goldpath)][1]+=1;pathlen[len(goldpath)][0]+=int(ok);groups[x['entry_key']][method].append(int(ok))
        check(len(rows_by_key)==len(subset) and set(rows_by_key)==set(by_key),f"{method}: duplicate or missing lexicalization IDs",errors)
        per_property={p:{**v,"precision":v['tp']/(v['tp']+v['fp']) if v['tp']+v['fp'] else 0.,"recall":v['tp']/(v['tp']+v['fn']) if v['tp']+v['fn'] else 0.,"f1":2*v['tp']/(2*v['tp']+v['fp']+v['fn']) if 2*v['tp']+v['fp']+v['fn'] else 0.} for p,v in sorted(prop_stats.items())}
        metric[method]={"pair_positive_micro_precision":tp/(tp+fp) if tp+fp else 0.,"pair_positive_micro_recall":tp/(tp+fn) if tp+fn else 0.,"pair_positive_micro_f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.,"pair_positive_macro_precision":sum(x['precision'] for x in per_property.values())/len(per_property) if per_property else 0.,"pair_positive_macro_recall":sum(x['recall'] for x in per_property.values())/len(per_property) if per_property else 0.,"pair_positive_macro_f1":sum(x['f1'] for x in per_property.values())/len(per_property) if per_property else 0.,"per_property":per_property,"pair_exact_accuracy":exact_pair/pair_n if pair_n else 0.,"graph_triple_precision":gtp/(gtp+gfp) if gtp+gfp else 0.,"graph_triple_recall":gtp/(gtp+gfn) if gtp+gfn else 0.,"graph_exact_accuracy":gexact/len(dev) if dev else 0.,"marker_query_accuracy":qcorrect/qn if qn else None,"eligible_path_queries":qn,"path_accuracy_by_length":{str(k):v[0]/v[1] for k,v in sorted(pathlen.items())},"graph_rows":len(dev)}
    saved_analysis=loadj(run/'analysis.json')
    for method,val in metric.items():
        for key,got in val.items():
            saved=saved_analysis.get('metrics',{}).get(method,{}).get(key)
            if isinstance(got,float):check(saved is not None and abs(saved-got)<1e-10,f"analysis metric mismatch {method}.{key}: {saved} != {got}",errors)
            else:check(saved==got,f"analysis metric mismatch {method}.{key}: {saved} != {got}",errors)
    # The archive records paired deltas for every non-A method, including the
    # gold-graph O diagnostic. Keep the independent comparison set identical.
    ci={m:bootstrap_ci(groups,m) for m in sorted(methods-{'A'})}
    check(saved_analysis.get('paired_marker_query_accuracy_B_minus_A_entry_cluster_95ci')==ci,'paired entry-cluster bootstrap mismatch',errors)
    b=[metric[m] for m in sorted(methods) if m.startswith('B_')]
    status='FEASIBILITY_ADVANCE' if min(x['pair_positive_micro_f1'] for x in b)>=.80 and metric['O']['marker_query_accuracy'] is not None and metric['O']['marker_query_accuracy']>=.95 and min(x['marker_query_accuracy'] or 0 for x in b)>=metric['A']['marker_query_accuracy'] else 'FEASIBILITY_FAIL_CANDIDATE_ONLY'
    check(saved_analysis.get('status')==status,f"decision mismatch: {saved_analysis.get('status')} vs {status}",errors)
    # Verify every listed artifact digest. Exclude the checksum manifest itself.
    sums=(run/'SHA256SUMS').read_text().splitlines();listed=set()
    for line in sums:
        digest,rel=line.split('  ',1);p=run/rel;listed.add(rel)
        if not p.exists() or file_sha(p)!=digest:errors.append(f"archive checksum mismatch: {rel}")
    actual={p.relative_to(run).as_posix() for p in run.rglob('*') if p.is_file() and p.name!='SHA256SUMS'}
    for auditfile in ('verifier_output.json','verification_attempts.jsonl'):
        if (run/auditfile).exists() and auditfile not in listed: actual.discard(auditfile)
    check(listed==actual,'checksum manifest file coverage mismatch',errors)
    report={"status":"PASS" if not errors else "FAIL","errors":errors,"verified":{"source_files":len(files),"train_entries":len(expected_selected.get('train',[])),"dev_entries":len(expected_selected.get('dev',[])),"train_lexicalizations":len(rebuilt['train']),"dev_lexicalizations":len(dev),"dev_predictions":len(raw),"methods":sorted(methods),"test_access":"NOT_ACCESSED"}}
    attempts=run/'verification_attempts.jsonl'; history=attempts.read_text().splitlines() if attempts.exists() else []
    report['attempt']=len(history)+1; report['timestamp_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    attempts.write_text('\n'.join(history+[json.dumps(report,ensure_ascii=False,separators=(',',':'))])+'\n')
    (run/'verifier_output.json').write_text(json.dumps(report,indent=2)+'\n')
    sums_path=run/'SHA256SUMS'; existing=[x for x in sums_path.read_text().splitlines() if x.split('  ',1)[-1] not in ('verifier_output.json','verification_attempts.jsonl')]
    for rel in ('verifier_output.json','verification_attempts.jsonl'): existing.append(f"{file_sha(run/rel)}  {rel}")
    sums_path.write_text('\n'.join(existing)+'\n')
    print(json.dumps(report,indent=2));return 0 if not errors else 1
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--run',type=Path,required=True); args=ap.parse_args();sys.exit(audit(args.run.resolve()))
if __name__=='__main__':main()
