#!/usr/bin/env python3
"""Independent row/content audit for R63-v3 train-only graph records."""
from __future__ import annotations
import hashlib,json
from collections import Counter
import itertools,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'experiments/r63_text_to_graph/template_manifest_v1.json'
REL=('contains','precedes','assigned_to','derived_from')
ROLE=('path1','path2','alternative_path1','alternative_path2','background')
SCHEMAS=tuple(itertools.permutations(REL,3))

def derive(facts,b1,b2,head):
    # Independent declarative relation join over observed source text annotations.
    first={(x['source'],x['target']) for x in facts if x['relation']==b1}
    second={(x['source'],x['target']) for x in facts if x['relation']==b2}
    return {(head,s,t) for s,m in first for m2,t in second if m==m2}

def audit_rows(rows,manifest):
    errors=[];schemas=Counter();orient_by_schema=Counter();roles=Counter();orient=Counter();labels=Counter();rel_counts=Counter();cluster_ids=set();query_n=0;template_counts=Counter();background_directions=Counter()
    for i,row in enumerate(rows):
        cid=row.get('cluster_id')
        if cid in cluster_ids:errors.append((i,'duplicate_cluster'))
        cluster_ids.add(cid)
        sid=row.get('schema_id',-1)
        if row.get('split')!='train' or not isinstance(sid,int) or not 0<=sid<len(SCHEMAS):errors.append((i,'split_or_schema'))
        if not isinstance(sid,int) or not 0<=sid<len(SCHEMAS):sid=-1
        schemas[row.get('schema_id')]+=1;orient_by_schema[(row.get('schema_id'),row.get('path_orientation'))]+=1
        if row.get('path_orientation') not in ('forward','reverse'):errors.append((i,'orientation_tag'))
        facts=row.get('facts',[]);queries=row.get('queries',[]);rule=row.get('rule',{})
        if len(facts)!=8 or len(queries)!=2:errors.append((i,'row_shape'))
        entities=row.get('entities',[])
        if len(entities)!=14 or len(set(entities))!=14 or any(not re.fullmatch(r'e[0-9a-f]{12}',x or '') for x in entities):errors.append((i,'entity_inventory'))
        if entities!=sorted(entities):errors.append((i,'entity_inventory_order'))
        facts_by_id=set()
        for f in facts:
            if f.get('fact_id') in facts_by_id:errors.append((i,'duplicate_fact_id'))
            facts_by_id.add(f.get('fact_id'))
            rel,src,tgt=f.get('relation'),f.get('source'),f.get('target');tid=f.get('template_id')
            if rel not in REL or not src or not tgt or src==tgt:errors.append((i,'fact_fields'));continue
            if src not in entities or tgt not in entities:errors.append((i,'fact_entity_membership'))
            if not isinstance(tid,int) or not 0<=tid<8:errors.append((i,'fact_template_split'))
            else:
                expected=manifest['fact_templates'][rel][tid].format(a=src,b=tgt)
                if f.get('text')!=expected:errors.append((i,'fact_render'))
            if src not in f.get('text','') or tgt not in f.get('text',''):errors.append((i,'fact_entity_surface'))
            role,ori=f.get('semantic_role'),f.get('orientation')
            if role not in ROLE or ori not in ('forward','reverse'):errors.append((i,'fact_role_tag'))
            if isinstance(tid,int):template_counts[('fact',rel,tid)]+=1
            if role in ROLE and role!='background' and ori!=row.get('path_orientation'):errors.append((i,'path_direction_tag'))
            if role=='background':background_directions[(rel,ori)]+=1
            roles[(rel,role)]+=1;orient[(rel,ori)]+=1;rel_counts[rel]+=1
        b1,b2,head=rule.get('body1'),rule.get('body2'),rule.get('head');rt=rule.get('template_id')
        if b1 not in REL or b2 not in REL or head not in REL or len({b1,b2,head})!=3:errors.append((i,'rule_schema'))
        if sid>=0 and (b1,b2,head)!=SCHEMAS[sid]:errors.append((i,'schema_id_rule_mismatch'))
        if not isinstance(rt,int) or not 0<=rt<8:errors.append((i,'rule_template_split'))
        elif rule.get('text')!=manifest['rule_templates'][rt].format(p1=b1,p2=b2,p3=head):errors.append((i,'rule_render'))
        if isinstance(rt,int):template_counts[('rule','all',rt)]+=1
        closure=derive(facts,b1,b2,head) if b1 in REL and b2 in REL and head in REL else set()
        observed_roles=Counter(f.get('semantic_role') for f in facts)
        expected_roles=Counter({'path1':1,'path2':1,'alternative_path1':1,'alternative_path2':1,'background':4})
        if observed_roles!=expected_roles:errors.append((i,'semantic_role_counts'))
        for f in facts:
            role=f.get('semantic_role');rel=f.get('relation')
            role_rel={'path1':b1,'alternative_path1':b1,'path2':b2,'alternative_path2':b2}
            if role in role_rel and rel!=role_rel[role]:errors.append((i,'semantic_role_relation_mismatch'))
        if len({f.get('fact_id') for f in facts})!=len(facts):errors.append((i,'fact_id_set_mismatch'))
        if len(queries)!=2:continue
        if {q.get('answer') for q in queries}!={'TRUE','UNKNOWN'}:errors.append((i,'query_labels'))
        if any(not isinstance(q.get('template_id'),int) or not 0<=q['template_id']<8 for q in queries):errors.append((i,'query_template_split'))
        for q in queries:
            query_n+=1;atom=(q.get('predicate'),q.get('source'),q.get('target'))
            if q.get('predicate')!=head:errors.append((i,'query_predicate'))
            tid=q.get('template_id')
            if not q.get('source') or not q.get('target') or q.get('source')==q.get('target'):errors.append((i,'query_fields'))
            if q.get('source') not in entities or q.get('target') not in entities:errors.append((i,'query_entity_membership'))
            if isinstance(tid,int):template_counts[('query','all',tid)]+=1
            if isinstance(tid,int) and 0<=tid<8 and q.get('predicate') in REL:
                if q.get('text')!=manifest['query_templates'][tid].format(p=q['predicate'],a=q['source'],b=q['target']):errors.append((i,'query_render'))
            actual=atom in closure
            if actual!=(q.get('answer')=='TRUE'):errors.append((i,'closure_label_mismatch'))
            if q.get('proof_depth')!=(1 if actual else 0):errors.append((i,'proof_depth_mismatch'))
        true=next((q for q in queries if q.get('answer')=='TRUE'),None);unknown=next((q for q in queries if q.get('answer')=='UNKNOWN'),None)
        if true and unknown:
            if true['predicate']!=unknown['predicate'] or true['source']!=unknown['source']:errors.append((i,'query_pair_not_matched'))
            if true['target']==unknown['target']:errors.append((i,'query_pair_duplicate_target'))
            in_deg=Counter(f['target'] for f in facts);out_deg=Counter(f['source'] for f in facts)
            if in_deg[true['target']]!=in_deg[unknown['target']] or out_deg[true['target']]!=out_deg[unknown['target']]:errors.append((i,'query_target_degree_mismatch'))
    report={'status':'PASS_TRAIN_V3_AUDIT' if not errors else 'FAIL_TRAIN_V3_AUDIT','rows':len(rows),'clusters':len(cluster_ids),'queries':query_n,
      'errors':len(errors),'first_errors':errors[:30],'schema_counts':{str(k):schemas[k] for k in sorted(schemas)},
      'orientation_per_schema':{f'{s}:{o}':orient_by_schema[(s,o)] for s in range(24) for o in ('forward','reverse')},
      'fact_relation_counts':{r:rel_counts[r] for r in REL},'role_counts':{r:{p:roles[(r,p)] for p in ROLE} for r in REL},
      'semantic_orientation_counts':{r:{o:orient[(r,o)] for o in ('forward','reverse')} for r in REL},
      'background_orientation_counts':{r:{o:background_directions[(r,o)] for o in ('forward','reverse')} for r in REL},
      'template_counts':{'facts':{r:{str(t):template_counts[('fact',r,t)] for t in range(8)} for r in REL},'rules':{str(t):template_counts[('rule','all',t)] for t in range(8)},'queries':{str(t):template_counts[('query','all',t)] for t in range(8)}}}
    return report

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--report',required=True);a=p.parse_args()
    path=Path(a.input);rows=[json.loads(x) for x in path.read_text().splitlines() if x];m=json.loads(MANIFEST.read_text())
    result=audit_rows(rows,m);result['input_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();result['manifest_sha256']=hashlib.sha256(MANIFEST.read_bytes()).hexdigest()
    Path(a.report).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,sort_keys=True))
    if result['status']!='PASS_TRAIN_V3_AUDIT':raise SystemExit(1)
if __name__=='__main__':main()
