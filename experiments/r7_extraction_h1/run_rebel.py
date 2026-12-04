#!/usr/bin/env python3
"""Offline REBEL extraction into the fixed R7 marker-passing executor."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,resource,sys,time
from pathlib import Path
from generate import LABELS
from run import triples_from_a,answer as execute
MODEL='Babelscape/rebel-large';REV='44eb6cb4585df284ce6c4d6a7013f83fe473c052'
REL_MAP={'child':('parent_of',False),'father':('parent_of',True),'mother':('parent_of',True),'capital of':('capital_of',False),'capital':('capital_of',True),'employer':('works_for',False),'located in the administrative territorial entity':('located_in',False)}
def parse_markers(raw):
    tokens=raw.replace('<s>',' <s> ').replace('</s>',' </s> ').replace('<pad>',' <pad> ').split();items=[];mode=None;head=[];tail=[];rel=[];valid=True
    def flush():
        nonlocal head,tail,rel,items,mode
        if head or tail or rel:
            if head and tail and rel:items.append({'head':' '.join(head).strip(),'tail':' '.join(tail).strip(),'relation':' '.join(rel).strip()})
            else:valid=False
        head=[];tail=[];rel=[];mode=None
    for token in tokens:
        if token in {'<s>','</s>','<pad>'}:continue
        if token=='<triplet>':flush();mode='head'
        elif token=='<subj>':
            if mode!='head' or not head:valid=False
            mode='tail'
        elif token=='<obj>':
            if mode!='tail' or not tail:valid=False
            mode='relation'
        elif mode=='head':head.append(token)
        elif mode=='tail':tail.append(token)
        elif mode=='relation':rel.append(token)
        else:valid=False
    flush()
    if not items and not valid:return [],False
    return items,valid

def canonicalize(raw_items):
    triples=set();unmapped=[]
    for item in raw_items:
        label=' '.join(item['relation'].casefold().split());mapping=REL_MAP.get(label)
        if not mapping:unmapped.append(label);continue
        rel,reverse=mapping;s=item['tail'] if reverse else item['head'];o=item['head'] if reverse else item['tail']
        if s and o:triples.add((s,rel,o))
    return sorted(triples),unmapped

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--examples',required=True);ap.add_argument('--out',required=True);ap.add_argument('--model-cache',default=None);ap.add_argument('--validation-analysis');ap.add_argument('--validation-examples');args=ap.parse_args()
    inp=Path(args.examples);examples=[json.loads(x) for x in inp.read_text().splitlines() if x.strip()]
    validation_sha=None;validation_input_sha=None
    if len(examples)==1000:
        if not args.validation_analysis or not args.validation_examples:raise SystemExit('test inference requires validation analysis and inputs with a passing adequacy gate')
        validation_path=Path(args.validation_analysis);gate=json.loads(validation_path.read_text());validation_sha=sha(validation_path);validation_input_sha=sha(args.validation_examples)
        if gate.get('mode')!='validation' or gate.get('candidate_status')!='PASS_VALIDATION_GATE' or gate.get('audit')!='PASS' or gate.get('n')!=200 or gate.get('input_sha256')!=validation_input_sha or not gate.get('teacher_adequacy_gate'):raise SystemExit('fresh validation adequacy gate did not pass or does not match input; test inference stopped')
    out=Path(args.out);out.mkdir(parents=True,exist_ok=False)
    if args.model_cache:os.environ['HF_HOME']=str(Path(args.model_cache).resolve())
    import torch
    from transformers import AutoModelForSeq2SeqLM,AutoTokenizer
    torch.set_num_threads(1);t0=time.perf_counter();tok=AutoTokenizer.from_pretrained(MODEL,revision=REV);model=AutoModelForSeq2SeqLM.from_pretrained(MODEL,revision=REV);model.eval();load_s=time.perf_counter()-t0
    rows=[];raw_rel_counts={};n_valid=n_fact=unmapped_n=0;inference_start=time.perf_counter()
    with torch.inference_mode():
      for ex in examples:
        a=triples_from_a(ex['facts']);b=[];raw_records=[]
        for fact in ex['facts']:
          enc=tok(fact['text'],return_tensors='pt');gen=model.generate(**enc,max_new_tokens=128,do_sample=False,num_beams=1);raw=tok.decode(gen[0],skip_special_tokens=False)
          parsed,valid=parse_markers(raw);mapped,unmapped=canonicalize(parsed);n_fact+=1;n_valid+=int(valid);unmapped_n+=len(unmapped)
          for x in unmapped:raw_rel_counts[x]=raw_rel_counts.get(x,0)+1
          for x in parsed:raw_rel_counts[x['relation']]=raw_rel_counts.get(x['relation'],0)+1
          b.extend(mapped);raw_records.append({'text':fact['text'],'raw':raw,'parsed_relations':parsed,'mapped_triples':mapped,'unmapped_relations':unmapped,'valid':valid})
        a_ans=execute(a,ex['query']);b_graph=sorted(set(b));b_ans=execute(b_graph,ex['query']);o_ans=execute(ex['gold_triples'],ex['query'])
        rows.append({'example_id':ex['example_id'],'seed':ex['seed'],'path_length':len(ex['query']['relations']),'template_ids':sorted(set(f['template_id'] for f in ex['facts'])),'a_triples':sorted(a),'b_triples':b_graph,'raw_outputs':raw_records,'answer_a':a_ans,'answer_b':b_ans,'answer_o':o_ans,'gold_answer':ex['gold_answer'],'gold_triples':ex['gold_triples'],'a_exact':a_ans==[ex['gold_answer']],'b_exact':b_ans==[ex['gold_answer']],'o_exact':o_ans==[ex['gold_answer']]})
    inference_s=time.perf_counter()-inference_start;(out/'predictions.jsonl').write_text(''.join(json.dumps(x,sort_keys=True,ensure_ascii=False)+'\n' for x in rows))
    env={'model':MODEL,'revision':REV,'python':sys.version,'platform':platform.platform(),'cpu_model_name':next((l.split(':',1)[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')),'unknown'),'visible_cpus':os.cpu_count(),'torch':torch.__version__,'transformers':__import__('transformers').__version__,'threads':torch.get_num_threads(),'dtype':'model default','backend':'PyTorch CPU','batch_size':1,'input_sha256':sha(inp),'validation_analysis_sha256':validation_sha,'validation_input_sha256':validation_input_sha,'runner_sha256':sha(__file__),'extraction_spec_sha256':hashlib.sha256(json.dumps(REL_MAP,sort_keys=True).encode()).hexdigest(),'model_load_seconds':load_s,'inference_seconds':inference_s,'total_process_seconds':time.perf_counter()-t0,'fact_sentences':n_fact,'valid_structured_outputs':n_valid,'parse_validity':n_valid/n_fact if n_fact else 0,'sentences_per_second':n_fact/inference_s if inference_s else 0,'unmapped_relation_count':unmapped_n,'raw_relation_counts':raw_rel_counts,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,'checkpoint_license':'CC-BY-NC-SA-4.0'}
    (out/'environment.json').write_text(json.dumps(env,indent=2,sort_keys=True)+'\n');print(json.dumps(env,indent=2,sort_keys=True))
if __name__=='__main__':main()
