#!/usr/bin/env python3
"""Independent R9 verifier: reparses source and recomputes labels/closures/statistics."""
import argparse, hashlib, json, random, re, tarfile
from pathlib import Path
from collections import defaultdict

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz'
MEMBER='tasks_1-20_v1-2/en/qa17_positional-reasoning_train.txt'
TEST_MEMBER='tasks_1-20_v1-2/en/qa17_positional-reasoning_test.txt'
MODEL='distilbert/distilbert-base-uncased'; REV='12040accade4e8a0f71eabdb258fecc2e7e948be'
REL=('above','below','to the left of','to the right of')
PAR={'above':'higher than','below':'lower than','to the left of':'on the left side of','to the right of':'on the right side of'}
LAB=('above','below','left','right')

def source(member):
    with tarfile.open(DATA,'r:gz') as t: raw=t.extractfile(member).read()
    stories=[]
    for line in raw.decode().splitlines():
        if not line: continue
        ix,body=line.split(' ',1)
        if ix=='1': stories.append({'facts':[],'questions':[]})
        bits=body.split('\t')
        if len(bits)==1: stories[-1]['facts'].append(bits[0])
        else: stories[-1]['questions'].append((bits[0],bits[1].lower().strip()))
    return stories,hashlib.sha256(DATA.read_bytes()).hexdigest()


def parse(text,isq=False):
    s=text.strip()
    if isq:
        if not (s.startswith('Is ') and s.endswith('?')): return None
        s=s[3:-1]
    else:
        if not s.endswith('.'): return None
        s=s[:-1]
    for r in REL:
        sep=(' '+r+' ') if isq else (' is '+r+' ')
        if sep in s:
            a,b=s.split(sep,1); return a.strip().lower(),b.strip().lower(),r
    return None

def parts(text):
    s=text[:-1] if text.endswith('.') else text
    if ' is ' not in s: return None
    sub,tail=s.split(' is ',1)
    matches=re.findall(r'\b(?:the )?[a-z]+ (?:triangle|rectangle|square|sphere|circle|cube)\b',s.lower())
    objs=sorted(set(matches),key=len,reverse=True)
    obj=next((o for o in objs if tail.lower().endswith(o)),None)
    if not obj:return None
    return sub.strip().lower(),obj,tail[:-len(obj)].strip().lower()

def rel_label(r):
    return {'above':'above','higher than':'above','below':'below','lower than':'below','to the left of':'left','on the left side of':'left','to the right of':'right','on the right side of':'right'}.get(r)

def close(facts,queries):
    # Independent vector-potential propagation, not the runner's repeated closure.
    off={'above':(0,1),'below':(0,-1),'left':(-1,0),'right':(1,0)}
    adj=defaultdict(list)
    for a,b,r in facts:
        dx,dy=off[r];adj[b].append((a,dx,dy));adj[a].append((b,-dx,-dy))
    pos={};comp={};component_id=0; conflict=False
    for root in adj:
        if root in pos:continue
        component_id+=1;pos[root]=(0,0);comp[root]=component_id;queue=[root]
        while queue:
            u=queue.pop(0);x,y=pos[u]
            for v,dx,dy in adj[u]:
                new=(x+dx,y+dy)
                if v in pos:
                    if pos[v]!=new: conflict=True
                else:pos[v]=new;comp[v]=component_id;queue.append(v)
    if conflict:return [None for _ in queries],True
    ans=[]
    for a,b,r in queries:
        if a not in pos or b not in pos or comp[a]!=comp[b]:yes=False
        else:
            dx=pos[a][0]-pos[b][0];dy=pos[a][1]-pos[b][1]
            yes={'above':dy>0,'below':dy<0,'left':dx<0,'right':dx>0}[r]
        ans.append('yes' if yes else 'no')
    return ans,False

def b_logits():
    import torch
    from transformers import AutoModel,AutoTokenizer
    torch.set_num_threads(1)
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REV); enc=AutoModel.from_pretrained(MODEL,revision=REV).eval()
    for p in enc.parameters(): p.requires_grad_(False)
    def predict(texts,weight,bias):
        with torch.no_grad():
            x=tok(list(texts),padding=True,truncation=True,max_length=64,return_tensors='pt')
            e=enc(**x).last_hidden_state[:,0,:]
            w=torch.tensor(weight); b=torch.tensor(bias)
            return (e@w.T+b).argmax(-1).tolist()
    return predict

def boot(deltas):
    # Resample seed clusters, then story clusters within each selected seed.
    seeds=sorted(deltas); stories=sorted(next(iter(deltas.values())))
    rng=random.Random(20261204); vals=[]
    for _ in range(10000):
        ss=[rng.choice(seeds) for _ in seeds]; sample=[]
        for s in ss:
            ids=[rng.choice(stories) for _ in stories]
            sample.extend(deltas[s][i] for i in ids)
        vals.append(sum(sample)/len(sample))
    vals.sort(); return [vals[249],vals[9749]]

def latency_boot(probe,nstories):
    import statistics
    b=probe['B']['story_path_ms']; c=probe['C']['story_path_ms']; bm=[]; cm=[]
    for i in range(nstories):
        bm.append(statistics.median([b[r*nstories+i] for r in range(50)]))
        cm.append(statistics.median([c[r*nstories+i] for r in range(50)]))
    point=statistics.median(bm)/statistics.median(cm); rng=random.Random(20261205); vals=[]
    for _ in range(10000):
        ids=[rng.randrange(nstories) for _ in range(nstories)]
        vals.append(statistics.median([bm[i] for i in ids])/statistics.median([cm[i] for i in ids]))
    vals.sort(); return point,[vals[249],vals[9749]]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--run',required=True); args=ap.parse_args(); d=ROOT/args.run
    errors=[]
    for line in (d/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ')
        if hashlib.sha256((d/name).read_bytes()).hexdigest()!=digest: errors.append('checksum:'+name)
    train_data,train_sha=source(MEMBER); stories,test_sha=source(TEST_MEMBER); manifest=json.loads((d/'split.json').read_text()); tr=list(range(1,len(train_data)+1)); dv=list(range(1,len(stories)+1))
    if train_sha!=test_sha or manifest['source_archive_sha256']!=train_sha or manifest['source_member']!=MEMBER or manifest['test_member']!=TEST_MEMBER: errors.append('source_manifest')
    if manifest['train_story_ids']!=tr or manifest['test_story_ids']!=dv: errors.append('split')
    if manifest.get('train_story_ids_sha256')!=hashlib.sha256(json.dumps(tr,separators=(',',':')).encode()).hexdigest() or manifest.get('test_story_ids_sha256')!=hashlib.sha256(json.dumps(dv,separators=(',',':')).encode()).hexdigest(): errors.append('split_hash')
    preds=[json.loads(x) for x in (d/'predictions.jsonl').read_text().splitlines()]
    qrows=[json.loads(x) for x in (d/'queries.jsonl').read_text().splitlines()]
    heads=json.loads((d/'heads.json').read_text()); training=json.loads((d/'training.json').read_text()); summary=json.loads((d/'summary.json').read_text())
    predict=b_logits(); pred_index={(x['seed'],x['story_id'],x['condition'],x['fact_index']):x for x in preds}
    expected_rel={}
    for seed in (17,23,41):
        w=heads[str(seed)]['weight'];b=heads[str(seed)]['bias']
        cue_list=list(REL)+list(PAR.values()); cue_texts=[f'The red triangle is {cue} the blue square.' for cue in cue_list]; cue_pred=predict(cue_texts,w,b); rebuilt={cue_list[i]:LAB[cue_pred[i]] for i in range(len(cue_list))}
        if rebuilt!=training['compiled_cue_maps'][str(seed)]: errors.append(f'compiled_map:{seed}')
        for sid in dv:
            story=stories[sid-1]
            for cond in ('canonical','paraphrase'):
                texts=[]
                for f in story['facts']:
                    if cond=='canonical': texts.append(f)
                    else:
                        z=f
                        for a,v in PAR.items(): z=z.replace(' is '+a+' ',' is '+v+' ',1)
                        texts.append(z)
                labels=predict(texts,w,b)
                for j,(text,label) in enumerate(zip(texts,labels)):
                    row=pred_index.get((seed,sid,cond,j))
                    if row is None: errors.append(f'missing_fact:{seed}:{sid}:{cond}:{j}');continue
                    expected=LAB[label]
                    cp0=parse(text); expected_a=rel_label(cp0[2]) if cp0 else None
                    pp0=parts(text); expected_c=training['compiled_cue_maps'][str(seed)].get(pp0[2]) if pp0 else None
                    gold0=parse(story['facts'][j]); expected_gold=rel_label(gold0[2]) if gold0 else None
                    if row['text']!=text or row['gold_relation']!=expected_gold or row['B_relation']!=expected or row['A_relation']!=expected_a or row['C_relation']!=expected_c: errors.append(f'model_label:{seed}:{sid}:{cond}:{j}')
                    pp=parts(text)
                    if pp is None or (row['parsed_subject'],row['parsed_object'],row['cue'])!=(pp[0],pp[1],pp[2]): errors.append(f'fact_parse:{seed}:{sid}:{cond}:{j}')
                    expected_rel[(seed,sid,cond,j)]=(text,pp,expected)
    qindex={(x['seed'],x['story_id'],x['condition'],x['query_index'],x['method']):x for x in qrows}
    if len(qindex)!=len(qrows) or len(qrows)!=len(dv)*2*8*4*3: errors.append('query_row_coverage')
    truth=[]; all_methods=[]; by_story=defaultdict(dict)
    cmaps=training['compiled_cue_maps']
    for seed in (17,23,41):
      cmap=cmaps[str(seed)]
      for sid in dv:
        st=stories[sid-1]
        qs=[]
        for txt,gold in st['questions']:
            p=parse(txt,True)
            if p is None: errors.append('question_parse:'+txt);continue
            qs.append((p[0],p[1],rel_label(p[2]),gold))
        for cond in ('canonical','paraphrase'):
          facts={'A':[],'B':[],'C':[],'O':[]}
          for j,f in enumerate(st['facts']):
            text=f if cond=='canonical' else expected_rel[(seed,sid,cond,j)][0]
            cp=parse(text,False)
            if cp: facts['A'].append((cp[0],cp[1],rel_label(cp[2])))
            item=expected_rel[(seed,sid,cond,j)];pp=item[1]
            if pp:
                facts['B'].append((pp[0],pp[1],item[2]))
                if pp[2] in cmap: facts['C'].append((pp[0],pp[1],cmap[pp[2]]))
            gp=parse(f,False)
            if gp: facts['O'].append((gp[0],gp[1],rel_label(gp[2])))
          for method in ('A','B','C','O'):
            ans,conflict=close(facts[method],[(x[0],x[1],x[2]) for x in qs])
            for qi,(a,b,r,gold) in enumerate(qs):
                row=qindex.get((seed,sid,cond,qi,method))
                if row is None: errors.append(f'missing_query:{seed}:{sid}:{cond}:{qi}:{method}');continue
                if (row['prediction'],row['gold'],row['inconsistent_constraints'])!=(ans[qi],gold,conflict): errors.append(f'answer:{seed}:{sid}:{cond}:{qi}:{method}')
                if method=='O' and (conflict or ans[qi]!=gold): errors.append(f'oracle:{seed}:{sid}:{cond}:{qi}')
                truth.append((seed,sid,cond,method,ans[qi],gold))
                if cond=='paraphrase': by_story[(seed,method)][sid]=(by_story[(seed,method)].get(sid,[])+[ans[qi]==gold])
    def acc(cond,method):
        z=[x for x in truth if x[2]==cond and x[3]==method]
        return sum(x[4]==x[5] for x in z)/len(z) if z else None
    deltas={}
    for m in ('A','C'):
        dd={}
        for seed in (17,23,41):
            for sid in dv:
                a=by_story[(seed,'B')][sid];b=by_story[(seed,m)][sid]
                dd.setdefault(seed,{})[sid]=sum(a)/len(a)-sum(b)/len(b)
        deltas[m]=boot(dd)
    h1delta=acc('paraphrase','B')-acc('paraphrase','A')
    h1ci=deltas['A']
    if errors: h1='INVALID_AUDIT'
    elif acc('paraphrase','O')<.99: h1='INVALID_ORACLE'
    elif h1delta>=.10 and h1ci[0]>0 and acc('paraphrase','B')>=.95: h1='PASS'
    elif h1ci[1]<=0 or acc('paraphrase','B')<.85: h1='FAIL'
    else:h1='UNCERTAIN'
    probes=json.loads((d/'runtime_probes.json').read_text()); probe={x['route']:x for x in probes}
    environment=json.loads((d/'environment.json').read_text())
    if [x['route'] for x in probes]!=environment.get('runtime_probe_order'): errors.append('runtime_probe_order')
    expected_probe_rows=50*len(dv)
    if set(probe)!={'A','B','C'}: errors.append('runtime_probe_routes')
    else:
        for route,x in probe.items():
            if len(x['story_path_ms'])!=expected_probe_rows or x['queries']!=expected_probe_rows*8 or x['seed']!=17 or any(v<=0 for v in x['story_path_ms']): errors.append('runtime_probe_rows:'+route)
            expected_conf=sum(any(r['inconsistent_constraints'] for r in qrows if r['seed']==17 and r['story_id']==sid and r['condition']=='paraphrase' and r['method']==route) for sid in dv)
            if x.get('inconsistent_story_count')!=expected_conf: errors.append('runtime_probe_conflicts:'+route)
    import statistics
    ratio,ratio_ci=latency_boot(probe,len(dv))
    h2delta=acc('paraphrase','B')-acc('paraphrase','C'); h2ci=deltas['C']
    h2='INVALID_AUDIT' if errors else 'INVALID_ORACLE' if acc('paraphrase','O')<.99 else 'PASS' if h2ci[0]>-.01 and h2ci[1]<.01 and abs(h2delta)<=.01 and ratio_ci[0]>=2 and probe['C']['process_peak_rss_kib']<probe['B']['process_peak_rss_kib'] and probe['C']['runtime_model_or_table_bytes']<probe['B']['runtime_model_or_table_bytes'] else 'FAIL' if abs(h2delta)>.01 or ratio_ci[1]<2 or probe['C']['process_peak_rss_kib']>=probe['B']['process_peak_rss_kib'] or probe['C']['runtime_model_or_table_bytes']>=probe['B']['runtime_model_or_table_bytes'] else 'UNCERTAIN'
    if summary.get('fact_rows')!=len(preds) or summary.get('query_rows')!=len(qrows) or summary.get('seeds')!=[17,23,41]: errors.append('runner_summary_counts')
    relation_metrics={}
    for cond in ('canonical','paraphrase'):
        relation_metrics[cond]={}
        for method,key in (('A','A_relation'),('B','B_relation'),('C','C_relation'),('O','gold_relation')):
            rr=[x for x in preds if x['condition']==cond]; fs=[]
            for label in LAB:
                tp=sum(x[key]==label and x['gold_relation']==label for x in rr);fp=sum(x[key]==label and x['gold_relation']!=label for x in rr);fn=sum(x[key]!=label and x['gold_relation']==label for x in rr);fs.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.0)
            relation_metrics[cond][method]=sum(fs)/len(fs)
    if 'relation_macro_f1' in summary:
        for cond in relation_metrics:
            for method in relation_metrics[cond]:
                if abs(summary['relation_macro_f1'][cond][method]-relation_metrics[cond][method])>1e-12: errors.append('summary_relation_metric')
    result={'status':'R9_INDEPENDENT_AUDIT_PASS' if not errors else 'R9_INDEPENDENT_AUDIT_FAIL','errors':errors[:100],'error_count':len(errors),'query_rows':len(qrows),'fact_rows':len(preds),'metrics':{c:{m:acc(c,m) for m in ('A','B','C','O')} for c in ('canonical','paraphrase')},'relation_macro_f1':relation_metrics,'H1':{'status':h1,'B_minus_A_pp':100*h1delta,'95_CI_pp':[100*x for x in h1ci]},'H2':{'status':h2,'B_minus_C_pp':100*h2delta,'95_CI_pp':[100*x for x in h2ci],'B_over_C_median_story_latency_ratio':ratio,'latency_ratio_story_bootstrap_95_CI':ratio_ci,'B_peak_rss_kib':probe['B']['process_peak_rss_kib'],'C_peak_rss_kib':probe['C']['process_peak_rss_kib']},'H3':'NOT_TESTED'}
    (d/'verification.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
