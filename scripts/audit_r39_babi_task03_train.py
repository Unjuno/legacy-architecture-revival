#!/usr/bin/env python3
"""Train-only feasibility audit for archived bAbI Task 3 (English)."""
from __future__ import annotations
import argparse, collections, hashlib, json, re, tarfile
from pathlib import Path

ARCHIVE=Path('data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz')
ARCHIVE_SHA256='0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898'
MEMBER='tasks_1-20_v1-2/en-valid/qa3_train.txt'
OUT=Path('results/babi_task03_candidate_20261205_r1')
QUESTION=re.compile(r'^Where was (?:the )?(.+?) before (?:the )?(.+?)\?$',re.I)

class AuditError(ValueError): pass

def parse_lines(text:str):
    stories=[]; current=None; current_facts={}; story_index=0; errors=[]; qrows=[]
    for line_no,raw in enumerate(text.splitlines(),1):
        if not raw.strip(): continue
        m=re.match(r'^(\d+) (.*)$',raw)
        if not m:
            errors.append({'line':line_no,'error':'missing line index'}); continue
        idx=int(m.group(1)); rest=m.group(2)
        if idx==1:
            if current is not None: stories.append(current)
            story_index+=1; current={'story_index':story_index,'facts':[],'questions':[]}; current_facts={}
        if current is None:
            errors.append({'line':line_no,'error':'content before story index 1'}); continue
        fields=rest.split('\t')
        if len(fields)==1:
            fact=fields[0]
            if idx in current_facts: errors.append({'line':line_no,'error':'duplicate fact index'})
            current_facts[idx]=fact; current['facts'].append({'index':idx,'text':fact})
        elif len(fields)==3:
            question,answer,support_text=(part.strip() for part in fields)
            try: supports=[int(x) for x in support_text.split()]
            except ValueError: supports=[]; errors.append({'line':line_no,'error':'invalid support index'})
            ref_ok=bool(supports) and len(set(supports))==len(supports) and all(k in current_facts and k<idx for k in supports)
            q={'line':line_no,'story_index':story_index,'index':idx,'question':question,'answer':answer,'supports':supports,'support_refs_valid':ref_ok,'support_count':len(supports)}
            current['questions'].append(q); qrows.append(q)
            if not ref_ok: errors.append({'line':line_no,'error':'support IDs do not point to distinct preceding facts in this story'})
        else:
            errors.append({'line':line_no,'error':f'unexpected tab-field count {len(fields)}'})
    if current is not None: stories.append(current)
    return stories,qrows,errors

def fixture_check():
    fixture='''1 Mary picked up the apple.\n2 Mary went to the office.\n3 Mary went to the kitchen.\n4 Mary dropped the apple.\n5 Where was the apple before the kitchen? \toffice\t1 2 3 \n1 John picked up the pear.\n2 John went to the hall.\n3 Where was the pear before the hall?\tpark\t1 2 9'''
    stories,qs,errors=parse_lines(fixture)
    assert len(stories)==2 and len(qs)==2
    assert qs[0]['support_refs_valid'] and qs[0]['answer']=='office'
    assert not qs[1]['support_refs_valid'] and len(errors)==1
    assert QUESTION.match(qs[0]['question'])
    return {'status':'PASS','stories':2,'questions':2,'invalid_support_detected':True}

def audit():
    fixture=fixture_check()
    raw_archive=ARCHIVE.read_bytes(); archive_sha=hashlib.sha256(raw_archive).hexdigest()
    if archive_sha!=ARCHIVE_SHA256: raise AuditError(f'archive hash mismatch: {archive_sha}')
    with tarfile.open(ARCHIVE,'r:gz') as tf:
        member=tf.getmember(MEMBER); stream=tf.extractfile(member)
        if stream is None: raise AuditError('train member not readable')
        payload=stream.read()
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'source').mkdir(exist_ok=True)
    train_path=OUT/'source/qa3_train.txt'; train_path.write_bytes(payload)
    text=payload.decode('utf-8'); stories,questions,errors=parse_lines(text)
    support=collections.Counter(str(q['support_count']) for q in questions)
    template=collections.Counter('before_location' if QUESTION.match(q['question']) else 'other' for q in questions)
    answers=collections.Counter(q['answer'] for q in questions)
    query_hashes=[hashlib.sha256((q['question']+'\0'+q['answer']+'\0'+','.join(map(str,q['supports']))).encode()).hexdigest() for q in questions]
    unique_queries=len(set(query_hashes))
    rows=sum(1 for line in text.splitlines() if line.strip())
    all_single=all(bool(q['answer'].strip()) and len(q['answer'].split())==1 for q in questions)
    story_count=len(stories); n=len(questions)
    conditions={
      'at_least_200_questions':n>=200,
      'at_least_50_stories':story_count>=50,
      'at_least_80pct_exactly_three_supports':bool(n) and support.get('3',0)/n>=0.80,
      'at_least_95pct_support_refs_valid':bool(n) and sum(q['support_refs_valid'] for q in questions)/n>=0.95,
      'at_least_90pct_documented_question_template':bool(n) and template['before_location']/n>=0.90,
      'all_answers_one_nonempty_token':all_single,
      'zero_source_format_errors':not errors,
    }
    status='ADVANCE_CANDIDATE' if all(conditions.values()) else 'PARK_OR_NARROW'
    result={
      'status':status,'source_archive':str(ARCHIVE),'source_archive_sha256':archive_sha,'source_member':MEMBER,
      'train_member_sha256':hashlib.sha256(payload).hexdigest(),'license':'CC BY 3.0; attribution: Facebook, Inc.; Weston et al. (2015); identify modifications',
      'nonblank_source_rows':rows,'story_count':story_count,'question_count':n,'support_count_distribution':dict(support),
      'question_template_distribution':dict(template),'support_reference_valid_count':sum(q['support_refs_valid'] for q in questions),
      'support_reference_invalid_count':sum(not q['support_refs_valid'] for q in questions),'single_token_answers':all_single,
      'answer_vocabulary_size':len(answers),'unique_query_answer_support_tuples':unique_queries,
      'duplicate_query_answer_support_tuples':n-unique_queries,'conditions':conditions,'error_count':len(errors),'errors':errors,
      'fixture':fixture,'scope':'English train member only; no model; no validation/test access'
    }
    (OUT/'profile.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    (OUT/'SHA256SUMS').write_text(f"{hashlib.sha256(payload).hexdigest()}  source/qa3_train.txt\n{hashlib.sha256((OUT/'profile.json').read_bytes()).hexdigest()}  profile.json\n")
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--fixture-only',action='store_true'); args=ap.parse_args()
    if args.fixture_only: print(json.dumps(fixture_check(),indent=2)); raise SystemExit(0)
    res=audit()
    if res['status']!='ADVANCE_CANDIDATE': raise SystemExit(2)
