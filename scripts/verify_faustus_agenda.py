#!/usr/bin/env python3
"""Focused fixtures for explicitly modeled Norvig 1989 agenda rules."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.agenda import evaluate_agenda

def byid(rows):return {r['id']:r for r in rows}

def main():
    double={'id':'d','class':'Double Elaboration','decision_key':'slot-x','candidate':'invented-x'}
    r=byid(evaluate_agenda([double]))
    assert r['d']['status']=='DEFERRED'
    r=byid(evaluate_agenda([double],sentence_advanced=True,explicit_fillers={'slot-x'}))
    assert r['d']['status']=='REJECTED'
    r=byid(evaluate_agenda([double],sentence_advanced=True))
    assert r['d']['status']=='ACCEPTED'
    competing=[dict(double,id='d1',candidate='invented-1'),dict(double,id='d2',candidate='invented-2')]
    r=byid(evaluate_agenda(competing,sentence_advanced=True))
    assert all(r[k]['status']=='DEFERRED' for k in ('d1','d2'))
    refs=[{'id':'r1','class':'Reference Resolution','decision_key':'pronoun','candidate':'boy','feature_matches':2,'recency':2,'focus':0},
          {'id':'r2','class':'Reference Resolution','decision_key':'pronoun','candidate':'friend','feature_matches':1,'recency':0,'focus':1}]
    r=byid(evaluate_agenda(refs));assert r['r1']['status']=='ACCEPTED' and r['r2']['status']=='REJECTED'
    tie=[dict(refs[0],id='a',feature_matches=2,recency=1,focus=1),dict(refs[1],id='b',feature_matches=2,recency=1,focus=1)]
    r=byid(evaluate_agenda(tie));assert r['a']['status']=='DEFERRED' and r['b']['status']=='DEFERRED'
    views=[{'id':'v1','class':'View Application','decision_key':'violation','candidate':'general','specificity':1,'rectifies_violation':True}, {'id':'v2','class':'View Application','decision_key':'violation','candidate':'specific','specificity':2,'rectifies_violation':True}]
    r=byid(evaluate_agenda(views));assert r['v2']['status']=='ACCEPTED' and r['v1']['status']=='REJECTED'
    views[1]['specificity']=1;r=byid(evaluate_agenda(views));assert all(r[k]['status']=='DEFERRED' for k in ('v1','v2'))
    views[1]['rectifies_violation']=False
    r=byid(evaluate_agenda(views));assert r['v1']['status']=='ACCEPTED' and r['v2']['status']=='REJECTED'
    views[0]['rectifies_violation']=False
    r=byid(evaluate_agenda(views));assert all(r[k]['status']=='REJECTED' for k in ('v1','v2'))
    cs=[{'id':'c1','class':'Relation Concretion','decision_key':'with-role','candidate':'instrument','specificity':1}, {'id':'c2','class':'Relation Concretion','decision_key':'with-role','candidate':'accompanier','specificity':2}]
    r=byid(evaluate_agenda(cs));assert all(r[k]['status']=='DEFERRED' for k in ('c1','c2'))
    # Singles are emitted/evaluated before competing groups even when the
    # competitor pair was encountered first; unknown cross-class competition defers.
    mixed=[{'id':'m1','class':'Concretion','decision_key':'ambiguous','candidate':'a','specificity':2},
           {'id':'m2','class':'Relation Concretion','decision_key':'ambiguous','candidate':'b','specificity':1}]
    singles=[{'id':'s','class':'Elaboration','decision_key':'single','candidate':'ok'}]
    ordered=evaluate_agenda(mixed+singles)
    assert ordered[0]['id']=='s' and all(x['status']=='DEFERRED' for x in ordered[1:])
    mixed_with_bad=[{'id':'m1','class':'Concretion','decision_key':'ambiguous','candidate':'a','specificity':2},{'id':'m2','class':'Concretion','decision_key':'ambiguous','candidate':'b','specificity':1},{'id':'m3','class':'Relation Concretion','decision_key':'ambiguous','candidate':'invalid','specificity':3,'valid':False}]
    r=byid(evaluate_agenda(mixed_with_bad))
    assert r['m3']['status']=='REJECTED' and r['m1']['status']=='DEFERRED' and r['m2']['status']=='DEFERRED'
    bad={'id':'bad','class':'Elaboration','decision_key':'filler','candidate':'wrong','valid':False}
    r=byid(evaluate_agenda([bad]));assert r['bad']['status']=='REJECTED'
    print('PASS: double-elaboration delay/explicit filler/competition; reference ranking/tie; view specificity/tie; relation concretion specificity; contradiction rejection; singles-first ordering; mixed-class deferral after invalid filtering')
    print('LIMIT: caller-supplied predicates/heuristics; partial agenda, not KODIAK/FAUSTUS reproduction')
if __name__=='__main__':main()
