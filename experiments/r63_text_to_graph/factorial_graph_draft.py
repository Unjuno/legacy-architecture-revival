"""R63 draft graph construction. In-memory only: no corpus writer or CLI."""
from __future__ import annotations
import itertools

RELATIONS=("contains","precedes","assigned_to","derived_from")
SCHEMAS=tuple(itertools.permutations(RELATIONS,3))

def graph_case(schema_id:int,reverse:bool):
    """Return two disconnected proofs plus one tagged background fact per relation."""
    if not 0<=schema_id<len(SCHEMAS): raise ValueError("schema_id out of range")
    body1,body2,head=SCHEMAS[schema_id]
    if reverse:
        a,m,c="c","b","a"; d,e,f="f","e","d"; orient="reverse"
    else:
        a,m,c="a","b","c"; d,e,f="d","e","f"; orient="forward"
    facts=[
      {"relation":body1,"source":a,"target":m,"role":"path1","orientation":orient},
      {"relation":body2,"source":m,"target":c,"role":"path2","orientation":orient},
      {"relation":body1,"source":d,"target":e,"role":"alternative_path1","orientation":orient},
      {"relation":body2,"source":e,"target":f,"role":"alternative_path2","orientation":orient},
    ]
    for i,rel in enumerate(RELATIONS):
        forward=(i%2==0) != reverse
        u,v=(f"u{i}",f"v{i}") if forward else (f"v{i}",f"u{i}")
        facts.append({"relation":rel,"source":u,"target":v,"role":"background","orientation":"forward" if forward else "reverse"})
    queries=[
      {"predicate":head,"source":a,"target":c,"answer":"TRUE"},
      {"predicate":head,"source":a,"target":f,"answer":"UNKNOWN"},
    ]
    return {"schema_id":schema_id,"body1":body1,"body2":body2,"head":head,
      "path_orientation":orient,"facts":facts,"queries":queries}

def one_step(case):
    b1,b2,h=case["body1"],case["body2"],case["head"]
    facts={(x["relation"],x["source"],x["target"]) for x in case["facts"]}
    return {(h,x,y) for r1,x,m in facts if r1==b1 for r2,m2,y in facts if r2==b2 and m==m2}

def fixture_report():
    from collections import Counter
    roles=Counter();orient=Counter();pairs=0;bad=[]
    for sid in range(len(SCHEMAS)):
      for rev in (False,True):
        case=graph_case(sid,rev); closure=one_step(case)
        for q in case["queries"]:
            actual=(q["predicate"],q["source"],q["target"]) in closure
            if actual != (q["answer"]=="TRUE"):bad.append((sid,rev,q,sorted(closure)))
        if case["queries"][0]["predicate"]!=case["queries"][1]["predicate"] or case["queries"][0]["source"]!=case["queries"][1]["source"]:bad.append((sid,rev,"unmatched_query_pair"))
        pairs+=1
        for fact in case["facts"]:
            roles[(fact["relation"],fact["role"])]+=1
            orient[(fact["relation"],fact["orientation"])]+=1
    return {"status":"PASS_IN_MEMORY_DRAFT" if not bad else "FAIL_IN_MEMORY_DRAFT",
      "graphs":len(SCHEMAS)*2,"matched_query_pairs":pairs,"errors":len(bad),"first_errors":bad[:5],
      "role_counts":{r:{role:roles[(r,role)] for role in ("path1","path2","alternative_path1","alternative_path2","background")} for r in RELATIONS},
      "orientation_counts":{r:{o:orient[(r,o)] for o in ("forward","reverse")} for r in RELATIONS},
      "bulk_generation":"NOT_IMPLEMENTED","dataset_written":False}
