#!/usr/bin/env python3
"""Design-only sampling mechanics: full closure before query class selection."""
from __future__ import annotations
import itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REL=json.loads((ROOT/'experiments/r63_text_to_graph/schema_factorial_v1.json').read_text())['relations']
SCHEMAS=list(itertools.permutations(REL,3))

def fire_once(facts, body1, body2, head):
    derived=set()
    for r1,x,y in facts:
        if r1!=body1: continue
        for r2,y2,z in facts:
            if r2==body2 and y==y2: derived.add((head,x,z))
    return derived

def candidate_queries(head,entities):
    return {(head,x,z) for x,z in itertools.permutations(entities,2)}

def sample_sets(facts,body1,body2,head,entities):
    closure=fire_once(facts,body1,body2,head)
    candidates=candidate_queries(head,entities)
    return closure & candidates, candidates - closure

def main():
    f=json.loads((ROOT/'experiments/r63_text_to_graph/semantic_fixture_v1.json').read_text())
    true,unknown=sample_sets([tuple(x) for x in f['facts']],f['rule']['body'][0][0],f['rule']['body'][1][0],f['rule']['head'][0],f['entities'])
    wrong_unknown=tuple(f['deliberately_wrong_unknown'])
    report={'status':'PASS_CLOSURE_SAMPLER_FIXTURE' if wrong_unknown in true and all(q not in true for q in unknown) else 'FAIL_CLOSURE_SAMPLER_FIXTURE',
      'true_candidates':sorted([list(x) for x in true]),'unknown_candidate_count':len(unknown),
      'wrong_unknown_excluded':wrong_unknown not in unknown,'schema_count':len(SCHEMAS),
      'bulk_generation':'NOT_IMPLEMENTED','dataset_generated':False}
    print(json.dumps(report,indent=2,sort_keys=True))
    if report['status']!='PASS_CLOSURE_SAMPLER_FIXTURE':raise SystemExit(1)
if __name__=='__main__':main()
