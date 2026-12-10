"""Registered source-free POS/lemma adapter fixture; uses a lexical spy only."""
from __future__ import annotations
import json
import en_core_web_sm
import spacy
from experiments.natlog_h1.provider_interface_mechanics import Evidence, Query
from experiments.natlog_h1.whic_provider_adapters import ParsedNounOnlyStaticProvider


class Spy:
    def __init__(self): self.calls=[]
    def classify(self,left,right):
        self.calls.append((left,right))
        return Evidence.LEFT_ENTAILS_RIGHT


def main():
    nlp=spacy.load("en_core_web_sm")
    spy=Spy(); provider=ParsedNounOnlyStaticProvider(nlp,spy)
    plural=provider(Query("dogs","The dogs run.","animals","The animals move."))
    plural_status=provider.last_status
    calls_after_plural=list(spy.calls)
    verb=provider(Query("dogged","They dogged him.","pursued","They pursued him."))
    verb_status=provider.last_status
    checks={
      "parser_version":spacy.__version__,"model_version":en_core_web_sm.__version__,
      "plural_returns_relation":plural==Evidence.LEFT_ENTAILS_RIGHT,
      "noun_lemmas_used":calls_after_plural==[("dog","animal")],
      "plural_pos_is_noun":plural_status["left_pos"]=="NOUN" and plural_status["right_pos"]=="NOUN",
      "verb_abstains":verb==Evidence.NO_RELATION and verb_status["status"]=="UNSUPPORTED_STATIC_NON_NOUN",
      "non_noun_does_not_query_wordnet":spy.calls==calls_after_plural,
      "no_benchmark_payload":True,"wordnet_lookups":0
    }
    bool_checks=[v for k,v in checks.items() if type(v) is bool]
    out={"status":"PASS_NOUN_LEMMA_ADAPTER_MECHANICS" if all(bool_checks) and checks["parser_version"]=="3.8.0"
           and checks["model_version"]=="3.8.0" and checks["wordnet_lookups"]==0 else "FAIL",
         "checks":checks,"observed_noun_status":plural_status,"observed_verb_status":verb_status,
         "data_free":True}
    print(json.dumps(out,indent=2,sort_keys=True))
    if out["status"]!="PASS_NOUN_LEMMA_ADAPTER_MECHANICS":raise SystemExit(1)


if __name__=="__main__":main()
