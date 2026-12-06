"""spaCy representation and attention-free character n-gram event students for R40."""
from __future__ import annotations
import re
from typing import Optional
from .core import Event, norm


def _span_text(token):
    return ' '.join(t.text for t in token.subtree)

def _remove_deictic(s):
    s=s.strip()
    if s.casefold().endswith(' there'): return s[:-6].rstrip(),True
    return s,False

class SpacyEventParser:
    """Deterministic role decoder over pinned en_core_web_sm dependency features."""
    def __init__(self, nlp=None):
        if nlp is None:
            import spacy
            # attribute_ruler supplies POS/morphology used by the lemmatizer.
            nlp=spacy.load('en_core_web_sm',disable=['ner','senter'])
        self.nlp=nlp

    def parse(self,sentence:str,line_id:int=-1)->Optional[Event]:
        doc=self.nlp(sentence)
        root=next((t for t in doc if t.dep_=='ROOT'),None)
        if root is None:return None
        lemma=root.lemma_.casefold(); children=list(root.children)
        subj=next((t for t in children if t.dep_ in {'nsubj','nsubjpass','csubj'}),None)
        if subj is None:return None
        actor=norm(_span_text(subj))
        by_dep={t.dep_:t for t in children}
        object_token=next((t for t in children if t.dep_ in {'dobj','obj','attr','oprd'}),None)
        def prep_object(prep_lemma):
            # spaCy attaches ``to`` under ``back`` in ``went back to X``.
            # Search the root's descendants while retaining a deterministic
            # grammatical-role decoder.
            for child in root.subtree:
                if child.dep_ in {'prep','agent','obl'} and child.lemma_.casefold()==prep_lemma:
                    got=next((t for t in child.children if t.dep_ in {'pobj','obj'}),None)
                    if got:return got
            return None
        if lemma in {'pick','grab','get','take'}:
            if object_token is None:return None
            item,there=_remove_deictic(_span_text(object_token))
            # Some parses attach the deictic adverb at the clause level.
            there=there or any(t.lemma_.casefold()=='there' for t in doc)
            return Event('pickup',actor,item=norm(item),location='there' if there else '',line_id=line_id)
        if lemma in {'go','travel','journey','move'}:
            dest=prep_object('to')
            if dest is None:return None
            location,_=_remove_deictic(_span_text(dest))
            return Event('move',actor,location=norm(location),line_id=line_id)
        if lemma in {'drop','leave','discard','put'}:
            if lemma=='put' and not any(t.lemma_.casefold()=='down' for t in doc):return None
            if object_token is None:return None
            item,there=_remove_deictic(_span_text(object_token))
            there=there or any(t.lemma_.casefold()=='there' for t in doc)
            return Event('drop',actor,item=norm(item),location='there' if there else '',line_id=line_id)
        return None


def token_spans(text:str):
    return [(m.group(0),m.start(),m.end()) for m in re.finditer(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*",text)]

def _find_span(tokens, value):
    want=norm(value).split()
    if not want:return None
    low=[norm(t[0]) for t in tokens]
    for i in range(len(low)-len(want)+1):
        if low[i:i+len(want)]==want:return (i,i+len(want))
    return None

def _tok_features(tokens,i):
    word=tokens[i][0].casefold(); out={'w':word,'pos':str(i),'len':str(min(len(word),12))}
    for n in range(2,5):
        out[f'pre{n}']=word[:n];out[f'suf{n}']=word[-n:]
    for off in (-2,-1,1,2):
        j=i+off
        out[f'ctx{off}']=tokens[j][0].casefold() if 0<=j<len(tokens) else '<BND>'
    return out

class EventStudent:
    """Hard-distilled event parser using sentence char n-grams and token-role features."""
    def __init__(self,seed=0):
        self.seed=seed;self._fitted=False
    def fit(self,sentences,teacher_events):
        import warnings
        import numpy as np
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.feature_extraction import DictVectorizer
        from sklearn.linear_model import LogisticRegression
        self.event_vectorizer=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=1,max_features=50000,dtype=np.float32)
        evlabels=[e.kind if e else 'none' for e in teacher_events]
        X=self.event_vectorizer.fit_transform(sentences)
        self.event_model=LogisticRegression(max_iter=500,C=3,solver='lbfgs',random_state=self.seed)
        with warnings.catch_warnings(record=True) as event_warnings:
            warnings.simplefilter('always')
            self.event_model.fit(X,evlabels)
        sample_features=[];role_labels=[]
        for sentence,e in zip(sentences,teacher_events):
            ts=token_spans(sentence)
            tags=['O']*len(ts)
            if e is not None:
                roles=[('ACTOR',e.actor)]
                if e.kind in {'pickup','drop'}:roles.append(('ITEM',e.item))
                if e.location:roles.append(('LOC',e.location))
                for role,value in roles:
                    span=_find_span(ts,value)
                    if span is None:continue
                    start,end=span
                    tags[start]='B-'+role
                    for j in range(start+1,end):tags[j]='I-'+role
            for i,t in enumerate(ts):sample_features.append(_tok_features(ts,i));role_labels.append(tags[i])
        self.role_vectorizer=DictVectorizer(sparse=True)
        RX=self.role_vectorizer.fit_transform(sample_features)
        self.role_model=LogisticRegression(max_iter=500,C=2,solver='lbfgs',random_state=self.seed)
        with warnings.catch_warnings(record=True) as role_warnings:
            warnings.simplefilter('always')
            self.role_model.fit(RX,role_labels)
        self.fit_diagnostics={'event_warnings':[str(w.message) for w in event_warnings],'role_warnings':[str(w.message) for w in role_warnings],'event_n_iter':self.event_model.n_iter_.tolist(),'role_n_iter':self.role_model.n_iter_.tolist()}
        self._fitted=True
        return self
    def parse(self,sentence:str,line_id:int=-1)->Optional[Event]:
        if not self._fitted:raise RuntimeError('student not fit')
        from .core import Event
        ts=token_spans(sentence)
        if not ts:return None
        kind=self.event_model.predict(self.event_vectorizer.transform([sentence]))[0]
        if kind=='none':return None
        tags=self.role_model.predict(self.role_vectorizer.transform([_tok_features(ts,i) for i in range(len(ts))]))
        roles={}
        for role in ('ACTOR','ITEM','LOC'):
            i=next((j for j,t in enumerate(tags) if t=='B-'+role),None)
            if i is None:continue
            end=i+1
            while end<len(tags) and tags[end]=='I-'+role:end+=1
            roles[role]=norm(' '.join(t[0] for t in ts[i:end]))
        actor=roles.get('ACTOR')
        if not actor:return None
        if kind=='move':
            if not roles.get('LOC'):return None
            return Event(kind,actor,location=roles['LOC'],line_id=line_id)
        if kind in {'pickup','drop'}:
            if not roles.get('ITEM'):return None
            return Event(kind,actor,item=roles['ITEM'],location=roles.get('LOC',''),line_id=line_id)
        return None
