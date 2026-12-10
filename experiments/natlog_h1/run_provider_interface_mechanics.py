"""Authored, data-free shared-engine interface fixtures for NatLog lexical providers."""
from __future__ import annotations
import json
from pathlib import Path
import platform, resource, time
import en_core_web_sm
import spacy
from experiments.natlog_h1.provider_interface_mechanics import (
    Evidence, execute_pair, from_bidirectional_predictions, from_static_sense_evidence,
)

ROOT = Path(__file__).resolve().parents[2]
TABLE = json.loads((ROOT/'results/natlog_five_relation_mechanics_20261210_attempt001/audit.json').read_text())['conservative_composition_table']
UP = ('Some dog barks.', 'Some animal barks.', 'dog', 'animal')
DOWN = ('Every dog barks.', 'Every animal barks.', 'dog', 'animal')
REVERSE_UP = ('Some animal barks.', 'Some dog barks.', 'animal', 'dog')


class StaticFixture:
    name='A_static'
    def __init__(self, mapping): self.mapping=mapping; self.calls=0
    def __call__(self, q):
        self.calls += 1
        return from_static_sense_evidence(self.mapping.get((q.left_word,q.right_word), ()))


class DirectionalFixture:
    def __init__(self, name, positives): self.name=name; self.positives=set(positives); self.calls=[]
    def predict_direction(self, left_word, right_word):
        self.calls.append((left_word,right_word))
        return (left_word,right_word) in self.positives
    def __call__(self,q):
        forward=self.predict_direction(q.left_word,q.right_word)
        reverse=self.predict_direction(q.right_word,q.left_word)
        return from_bidirectional_predictions(forward,reverse)


def triplet(nlp, case, static_map, learned_positives, fallback=True):
    p,h,pt,ht=case
    a=StaticFixture(static_map)
    b=DirectionalFixture('B_dense_context',learned_positives)
    c=DirectionalFixture('C_sparse_context',learned_positives)
    fallback_fn=StaticFixture(static_map) if fallback else None
    start=time.perf_counter()
    out_a=execute_pair(nlp,TABLE,p,h,pt,ht,a)
    out_b=execute_pair(nlp,TABLE,p,h,pt,ht,b,fallback_fn)
    fallback_fn_c=StaticFixture(static_map) if fallback else None
    out_c=execute_pair(nlp,TABLE,p,h,pt,ht,c,fallback_fn_c)
    return {'case':case,'seconds':time.perf_counter()-start,'A':out_a,'B':out_b,'C':out_c,
            'A_provider_calls':a.calls,'B_directional_calls':len(b.calls),
            'C_directional_calls':len(c.calls),
            'B_fallback_calls':fallback_fn.calls if fallback_fn else 0,
            'C_fallback_calls':fallback_fn_c.calls if fallback_fn_c else 0}


def main():
    start=time.perf_counter()
    nlp=spacy.load('en_core_web_sm')
    load_s=time.perf_counter()-start
    cases=[]
    # Direct positive: same relation under different monotonicity projects differently.
    cases.append(triplet(nlp,UP,{('dog','animal'):(Evidence.LEFT_ENTAILS_RIGHT,)},{('dog','animal')}))
    cases.append(triplet(nlp,DOWN,{('dog','animal'):(Evidence.LEFT_ENTAILS_RIGHT,)},{('dog','animal')}))
    cases.append(triplet(nlp,REVERSE_UP,{('animal','dog'):(Evidence.RIGHT_ENTAILS_LEFT,)},{('dog','animal')}))
    # B/C negatives invoke the exact same static fallback; A runs that provider directly.
    cases.append(triplet(nlp,UP,{('dog','animal'):(Evidence.LEFT_ENTAILS_RIGHT,)},set()))
    # Contradictory/all-senses evidence must abstain, including a model positive both ways.
    cases.append(triplet(nlp,UP,{('dog','animal'):(Evidence.LEFT_ENTAILS_RIGHT,Evidence.RIGHT_ENTAILS_LEFT)},
                         {('dog','animal'),('animal','dog')}))
    # An extra inserted word is rejected before any provider call.
    cases.append(triplet(nlp,('Some dog barks.','Some old animal barks.','dog','animal'),
                         {('dog','animal'):(Evidence.LEFT_ENTAILS_RIGHT,)},{('dog','animal')}))
    expected=[('YES','YES','YES'),('NO','NO','NO'),('NO','NO','NO'),('YES','YES','YES'),
              ('UNSUPPORTED_AMBIGUOUS','UNSUPPORTED_AMBIGUOUS','UNSUPPORTED_AMBIGUOUS'),
              ('UNSUPPORTED_ALIGNMENT_SHAPE','UNSUPPORTED_ALIGNMENT_SHAPE','UNSUPPORTED_ALIGNMENT_SHAPE')]
    expected_directional_calls=(2,2,2,2,2,0)
    checks=[]
    for i,(row,want) in enumerate(zip(cases,expected)):
        vals=(row['A'].get('answer') or row['A']['status'],row['B'].get('answer') or row['B']['status'],row['C'].get('answer') or row['C']['status'])
        observed_calls=(row['B_directional_calls'],row['C_directional_calls'])
        expected_calls=(expected_directional_calls[i],expected_directional_calls[i])
        checks.append({'case_index':i,'observed':vals,'expected':want,'pass':vals==want,
                       'same_engine_trace':row['A']['engine_trace']==row['B']['engine_trace']==row['C']['engine_trace'],
                       'observed_directional_calls_B_C':observed_calls,
                       'expected_directional_calls_B_C':expected_calls,
                       'provider_call_contract_pass':observed_calls==expected_calls})
    checks.append({'case_index':'ambiguity_contract','observed':from_bidirectional_predictions(True,True).value,
                   'expected':Evidence.AMBIGUOUS.value,'pass':from_bidirectional_predictions(True,True)==Evidence.AMBIGUOUS})
    checks.append({'case_index':'zero_direction_contract','observed':from_bidirectional_predictions(False,False).value,
                   'expected':Evidence.FALLBACK_REQUIRED.value,'pass':from_bidirectional_predictions(False,False)==Evidence.FALLBACK_REQUIRED})
    status='PASS_SHARED_ENGINE_MECHANICS_ONLY' if all(c['pass'] and c.get('same_engine_trace',True) and c.get('provider_call_contract_pass',True) for c in checks) else 'FAIL'
    print(json.dumps({'status':status,'protocol':'research/NATLOG_PROVIDER_INTERFACE_AMENDMENT_001_20261210.md',
      'data_accessed':False,'wordnet_queries':0,'model_fit':False,'parser':{'spacy':spacy.__version__,'model':en_core_web_sm.__version__},
      'model_load_seconds':load_s,'thread_oracle':{'A':'static sense provider','B':'context directional stub','C':'sparse directional stub'},
      'cases':cases,'checks':checks,'total_seconds':time.perf_counter()-start,
      'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
      'limitations':['authored fixtures only','B/C are deterministic stubs, not learned models',
                     'no WordNet queries, corpus rows, labels, data coverage or accuracy',
                     'five-relation unreported table cells and phrase-answer map remain project conventions']},indent=2,sort_keys=True))
    if status!='PASS_SHARED_ENGINE_MECHANICS_ONLY': raise SystemExit(1)

if __name__=='__main__': main()
