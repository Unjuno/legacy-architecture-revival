#!/usr/bin/env python3
"""Independently verify R7b REBEL outputs and registered H1 metrics."""
from __future__ import annotations
import argparse,hashlib,json,random
from pathlib import Path
REL_MAP={'child':('parent_of',False),'father':('parent_of',True),'mother':('parent_of',True),'capital of':('capital_of',False),'capital':('capital_of',True),'employer':('works_for',False),'located in the administrative territorial entity':('located_in',False)}
TEST_SHA='adbb13eecc1888d6b6d87a7313ef70494da4da5be543a6d2798b8be82e33e5cf'

def independent_parse(raw):
    triples=[];head=[];tail=[];rel=[];mode=None;valid=True
    def flush():
        nonlocal head,tail,rel,mode,triples,valid
        if head or tail or rel:
            if head and tail and rel:triples.append((' '.join(head).strip(),' '.join(rel).strip(),' '.join(tail).strip()))
            else:valid=False
        head=[];tail=[];rel=[];mode=None
    for tok in raw.replace('<s>',' <s> ').replace('</s>',' </s> ').replace('<pad>',' <pad> ').split():
        if tok in ('<s>','</s>','<pad>'):continue
        if tok=='<triplet>':flush();mode='h'
        elif tok=='<subj>':
            if mode!='h' or not head:valid=False
            mode='t'
        elif tok=='<obj>':
            if mode!='t' or not tail:valid=False
            mode='r'
        elif mode=='h':head.append(tok)
        elif mode=='t':tail.append(tok)
        elif mode=='r':rel.append(tok)
        else:valid=False
    flush();return triples,valid

def independent_map(raw_triples):
    result=set();unmapped=[]
    for h,r,t in raw_triples:
        key=' '.join(r.casefold().split())
        if key not in REL_MAP:unmapped.append(key);continue
        rel,rev=REL_MAP[key];result.add((t,rel,h) if rev else (h,rel,t))
    return result,unmapped

def execute(graph,q):
    active={q['start']}
    for relation in q['relations']:
        following=set()
        for s,r,o in graph:
            if s in active and r==relation:following.add(o)
        active=following
    return sorted(active)

def ci_seed_cluster(rows,seed=20261207,nboot=10000):
    groups={}
    for row in rows:groups.setdefault(row['seed'],[]).append(int(row['b_exact'])-int(row['a_exact']))
    keys=sorted(groups);means={k:sum(groups[k])/len(groups[k]) for k in keys};rng=random.Random(seed);n=len(keys);vals=[]
    for _ in range(nboot):vals.append(sum(means[keys[rng.randrange(n)]] for _ in range(n))/n)
    vals.sort();return [vals[int(.025*nboot)],vals[int(.975*nboot)-1]]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['validation','test'],required=True);ap.add_argument('--examples',required=True);ap.add_argument('--predictions',required=True);ap.add_argument('--environment',required=True);ap.add_argument('--validation-analysis');ap.add_argument('--out',required=True);a=ap.parse_args()
    ep=Path(a.examples);examples=[json.loads(x) for x in ep.read_text().splitlines() if x.strip()];rows=[json.loads(x) for x in Path(a.predictions).read_text().splitlines() if x.strip()];env=json.loads(Path(a.environment).read_text());errs=[]
    if a.mode=='validation' and (len(examples)!=200 or {x['seed'] for x in examples}!={20261208}):errs.append('validation split must be 200 examples with fresh seed 20261208')
    if a.mode=='test' and (len(examples)!=1000 or hashlib.sha256(ep.read_bytes()).hexdigest()!=TEST_SHA):errs.append('test count/hash mismatch')
    byid={x['example_id']:x for x in examples};rm={x['example_id']:x for x in rows}
    if len(byid)!=len(examples) or len(rm)!=len(rows) or set(byid)!=set(rm):errs.append('example/prediction ID mismatch or duplicate')
    if env.get('input_sha256')!=hashlib.sha256(ep.read_bytes()).hexdigest():errs.append('input hash mismatch')
    for eid,ex in byid.items():
        allowed={0,1} if a.mode=='validation' else {2,3,4,5}
        if any(f['template_id'] not in allowed for f in ex['facts']):errs.append(f'template split violation {eid}');break
        row=rm.get(eid)
        if not row:continue
        b=set();n_valid=0
        if len(row['raw_outputs'])!=len(ex['facts']):errs.append(f'fact output count mismatch {eid}')
        for rec in row['raw_outputs']:
            parsed,valid=independent_parse(rec['raw']);mapped,_=independent_map(parsed);b|=mapped;n_valid+=int(valid)
            if rec['valid']!=valid or set(map(tuple,rec['mapped_triples']))!=mapped:errs.append(f'REBEL parse/map mismatch {eid}')
        a_graph={tuple(t) for t in row['a_triples']};gold={tuple(t) for t in ex['gold_triples']}
        if row['answer_a']!=execute(a_graph,ex['query']) or row['answer_b']!=execute(b,ex['query']) or row['answer_o']!=execute(gold,ex['query']):errs.append(f'answer recomputation mismatch {eid}')
        if set(map(tuple,row['b_triples']))!=b or row['gold_triples']!=ex['gold_triples']:errs.append(f'graph/gold mismatch {eid}')
    n=min(len(examples),len(rows));rows=[rm[e['example_id']] for e in examples[:n] if e['example_id'] in rm]
    gold_total=pred_total=tp=valid=out_total=unmapped=0;a_ok=b_ok=o_ok=0;deltas=[];path_stats={}
    for ex,row in zip(examples,rows):
        gold={tuple(t) for t in ex['gold_triples']};pred={tuple(t) for t in row['b_triples']};gold_total+=len(gold);pred_total+=len(pred);tp+=len(gold&pred)
        valid+=sum(bool(z['valid']) for z in row['raw_outputs']);out_total+=len(row['raw_outputs']);unmapped+=sum(len(z['unmapped_relations']) for z in row['raw_outputs'])
        aok=row['answer_a']==[ex['gold_answer']];bok=row['answer_b']==[ex['gold_answer']];ook=row['answer_o']==[ex['gold_answer']];a_ok+=aok;b_ok+=bok;o_ok+=ook;deltas.append(int(bok)-int(aok))
        key=str(len(ex['query']['relations']));q=path_stats.setdefault(key,{'n':0,'a_correct':0,'b_correct':0});q['n']+=1;q['a_correct']+=int(aok);q['b_correct']+=int(bok)
    precision=tp/pred_total if pred_total else 0;recall=tp/gold_total if gold_total else 0;valid_rate=valid/out_total if out_total else 0;adequate=precision>=.9 and recall>=.9 and valid_rate>=.98
    out={'mode':a.mode,'audit':'PASS' if not errs else 'FAIL','errors':errs,'input_sha256':hashlib.sha256(ep.read_bytes()).hexdigest(),'n':n,'triple_micro_precision':precision,'triple_micro_recall':recall,'valid_output_rate':valid_rate,'unmapped_relation_count':unmapped,'teacher_adequacy_gate':adequate,'exact_graph_accuracy':sum(set(map(tuple,r['b_triples']))==set(map(tuple,r['gold_triples'])) for r in rows)/n if n else 0,'accuracy_A':a_ok/n if n else 0,'accuracy_B':b_ok/n if n else 0,'oracle_accuracy':o_ok/n if n else 0,'path_length_strata':path_stats}
    if a.mode=='validation':out['candidate_status']='PASS_VALIDATION_GATE' if adequate and not errs else 'FAIL_TEACHER_ADEQUACY' if not errs else 'AUDIT_FAIL'
    else:
        va=json.loads(Path(a.validation_analysis).read_text()) if a.validation_analysis else {};out['validation_analysis_sha256']=hashlib.sha256(Path(a.validation_analysis).read_bytes()).hexdigest() if a.validation_analysis else None
        if va.get('mode')!='validation' or va.get('audit')!='PASS' or va.get('n')!=200 or va.get('candidate_status')!='PASS_VALIDATION_GATE' or not va.get('teacher_adequacy_gate') or env.get('validation_analysis_sha256')!=out['validation_analysis_sha256'] or env.get('validation_input_sha256')!=va.get('input_sha256'):errs.append('fresh validation adequacy gate not passed or does not match the recorded inputs');out['audit']='FAIL';out['errors']=errs;out['H1_status']='NOT_RUN / VALIDATION_GATE_FAILED'
        else:
            interval=ci_seed_cluster(rows);diff=out['accuracy_B']-out['accuracy_A'];out.update({'paired_difference_B_minus_A':diff,'paired_seed_cluster_bootstrap_95_ci':interval,'bootstrap_replicates':10000,'bootstrap_rng_seed':20261207,'bootstrap_unit':'seed cluster; average examples within seed'})
            out['H1_status']='PASS' if diff>=.05 and interval[0]>0 else 'FAIL' if interval[1]<.05 else 'UNCERTAIN'
            if errs:out['audit']='FAIL';out['errors']=errs;out['H1_status']='AUDIT_FAIL'
    Path(a.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2,sort_keys=True));raise SystemExit(0 if not errs else 1)
if __name__=='__main__':main()
