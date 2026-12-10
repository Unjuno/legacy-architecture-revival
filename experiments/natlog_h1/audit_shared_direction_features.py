"""Data-free test of batched forward/reverse provider feature reuse."""
from __future__ import annotations
import json
import numpy as np
import experiments.natlog_h1.whic_provider_adapters as adapters
from experiments.natlog_h1.provider_interface_mechanics import Evidence, Query
from experiments.natlog_h1.whic_provider_adapters import DirectionalHead


class SequenceModel:
    def __init__(self,predictions): self.predictions=predictions; self.calls=0; self.seen=None
    def predict(self,x): self.calls+=1; self.seen=np.array(x,copy=True); return np.asarray(self.predictions)


class Vectorizer:
    def __init__(self): self.calls=[]
    def transform(self,docs):
        self.calls.append(list(docs))
        return np.zeros((len(docs),1),dtype=np.float32)


def main():
    query=Query('dog','the dog ran','animal','the animal moved')
    patterns=[((1,0),Evidence.LEFT_ENTAILS_RIGHT),((0,1),Evidence.RIGHT_ENTAILS_LEFT),
              ((1,1),Evidence.AMBIGUOUS),((0,0),Evidence.FALLBACK_REQUIRED)]
    rows=[]
    for representation in ('minilm','tfidf'):
        for pair,expected in patterns:
            head=DirectionalHead(representation)
            model=SequenceModel(pair); head.model=model
            if representation=='minilm':
                feature_calls=[]
                def stub(tokenizer,encoder,items,**kwargs):
                    feature_calls.append(len(items))
                    return np.asarray([[1.,2.,3.,4.]+[5.,6.,7.,8.]*95],dtype=np.float32)
                adapters.miniLM_pair_features=stub
                head.tokenizer,head.encoder,head.parser=object(),object(),object()
                observed=head(query)
                call_count=len(feature_calls)
                reverse_expected=np.concatenate((model.seen[:1,384:],model.seen[:1,:384]),axis=1)
                feature_order_pass=np.array_equal(model.seen[1:],reverse_expected)
            else:
                vec=Vectorizer(); head.vectorizer=vec
                observed=head(query)
                call_count=len(vec.calls)
                feature_order_pass=(len(vec.calls)==1 and len(vec.calls[0])==2 and
                                    vec.calls[0][0].endswith('dog [TARGET] the dog ran [PAIR] animal [TARGET] the animal moved') and
                                    vec.calls[0][1].endswith('animal [TARGET] the animal moved [PAIR] dog [TARGET] the dog ran'))
            slow=_directional_evidence(*map(bool,pair))
            rows.append({'representation':representation,'direct_pair':list(pair),
                         'expected':expected.value,'observed':observed.value,
                         'slow_reference':slow.value,'parity':observed==expected==slow,
                         'shared_feature_call_count':call_count,
                         'one_call_contract':call_count==1,'order_check':feature_order_pass})
    ok=all(r['parity'] and r['one_call_contract'] and r['order_check'] for r in rows)
    out={'status':'PASS_SHARED_DIRECTION_FEATURE_MECHANICS' if ok else 'FAIL',
         'cases':rows,'count':len(rows),'benchmark_data_accessed':False,
         'real_model_weights_loaded':False,'wordnet_loaded':False}
    print(json.dumps(out,indent=2,sort_keys=True))
    if not ok:raise SystemExit(1)


def _directional_evidence(forward,reverse):
    if forward and reverse:return Evidence.AMBIGUOUS
    if forward:return Evidence.LEFT_ENTAILS_RIGHT
    if reverse:return Evidence.RIGHT_ENTAILS_LEFT
    return Evidence.FALLBACK_REQUIRED


if __name__=='__main__':main()
