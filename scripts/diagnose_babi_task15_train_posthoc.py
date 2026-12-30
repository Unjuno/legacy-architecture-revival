#!/usr/bin/env python3
"""Exploratory train-only diagnosis; does not alter the frozen preflight gate."""
from __future__ import annotations

import argparse, hashlib, json, re, tarfile
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/"data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz"
MEMBER="tasks_1-20_v1-2/en/qa15_basic-deduction_train.txt"
ARCHIVE_SHA256="0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
SINGULAR_TO_PLURAL={"mouse":"mice","sheep":"sheep","wolf":"wolves","cat":"cats"}
PLURAL_TO_SINGULAR={v:k for k,v in SINGULAR_TO_PLURAL.items()}
MEMBERSHIP=re.compile(r"^([A-Za-z]+) is a ([A-Za-z]+)\.$")
FEAR=re.compile(r"^([A-Za-z]+) are afraid of ([A-Za-z]+)\.$")
QUERY=re.compile(r"^What is ([A-Za-z]+) afraid of\?$")
PREFIX=re.compile(r"^(\d+)\s+(.+)$")

def load_train() -> tuple[bytes,str]:
    if ARCHIVE.stat().st_size != 15719851:
        raise ValueError("source archive size does not match the preregistered bAbI source")
    with tarfile.open(ARCHIVE,"r:gz") as tf:
        for m in tf:
            if m.name==MEMBER:
                f=tf.extractfile(m)
                if f is None: raise ValueError("train member unavailable")
                return f.read(),ARCHIVE_SHA256
    raise ValueError("registered train member missing")

def canonical_animal(label:str)->str|None:
    x=label.strip().lower().rstrip(".")
    if x in SINGULAR_TO_PLURAL:return x
    return PLURAL_TO_SINGULAR.get(x)

def main()->None:
    p=argparse.ArgumentParser();p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    if a.report.exists():raise FileExistsError(a.report)
    payload,archive_sha=load_train();digest=hashlib.sha256(payload).hexdigest()
    worlds=[];world=None
    for raw in payload.decode("utf-8").splitlines():
        if not raw:continue
        cols=raw.split("\t");m=PREFIX.fullmatch(cols[0])
        if not m:continue
        n=int(m.group(1))
        if n==1:
            if world is not None:worlds.append(world)
            world=[]
        if world is None:continue
        if len(cols)==1:world.append((n,"fact",m.group(2),""))
        elif len(cols)==3:world.append((n,"query",m.group(2),cols[1]+"\t"+cols[2]))
    if world is not None:worlds.append(world)

    result=Counter(); answer_forms=Counter(); story_class_bijection=0; story_actor_unique=0; query_total=0
    for world in worlds:
        members={};fears={};member_line={};fear_line={}
        for n,kind,text,_ in world:
            if kind!="fact":continue
            m=MEMBERSHIP.fullmatch(text)
            f=FEAR.fullmatch(text)
            if m:
                actor,animal=m.group(1).lower(),m.group(2).lower()
                members[actor]=animal;member_line[actor]=n
            elif f:
                cls,target=f.group(1).lower(),f.group(2).lower()
                singular=canonical_animal(cls);target_s=canonical_animal(target)
                if singular and target_s:fears[singular]=target_s;fear_line[singular]=n
        if len(members)==4:story_actor_unique+=1
        if len(members)==4 and len(set(members.values()))==4:story_class_bijection+=1
        for n,kind,text,fields in world:
            if kind!="query":continue
            query_total+=1
            q=QUERY.fullmatch(text)
            if not q:result["query_shape_unparsed"]+=1;continue
            actor=q.group(1).lower();answer,supports=fields.split("\t",1)
            support_ids={int(x) for x in supports.split() if x.isdigit()}
            if actor not in members:result["actor_missing_membership"]+=1;continue
            cls_s=canonical_animal(members[actor])
            if not cls_s or cls_s not in fears:result["actor_class_missing_fear"]+=1;continue
            target_s=fears[cls_s]
            expected_support={member_line[actor],fear_line[cls_s]}
            if support_ids==expected_support:result["support_ids_match_semantic_chain"]+=1
            else:result["support_ids_differ_from_semantic_chain"]+=1
            normalized_answer=canonical_animal(answer)
            answer_forms[answer.strip().lower()]+=1
            if normalized_answer==target_s:result["answer_matches_chain_after_singular_plural_normalization"]+=1
            else:result["answer_differs_from_chain_after_singular_plural_normalization"]+=1
    out={"status":"POSTHOC_TRAIN_ONLY_DIAGNOSTIC_NOT_A_GATE_RESULT","archive_sha256":archive_sha,
        "member_sha256":digest,"story_count":len(worlds),"stories_with_four_actor_mappings":story_actor_unique,
        "stories_with_bijective_four_class_mapping":story_class_bijection,"query_count":query_total,
        "answer_label_counts":dict(sorted(answer_forms.items())),"diagnostic_counts":dict(sorted(result.items())),
        "test_or_nontrain_members_read":False,"model_or_checkpoint_loaded":False,"raw_example_content_written":False,
        "interpretation":"Exploratory analysis on the already opened train member only. It does not change the preregistered FAIL_SOURCE_ALIGNMENT, repair the frozen parser, or authorize test access."}
    a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in out.items() if k not in {"archive_sha256","member_sha256"}},indent=2,sort_keys=True))

if __name__=="__main__":main()
