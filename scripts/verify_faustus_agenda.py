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
    refs=[{'id':'r1','class':'Reference Resolution','decision_key':'pronoun','candidate':'boy','feature_matches':2,'recency':2,'focus':0},
          {'id':'r2','class':'Reference Resolution','decision_key':'pronoun','candidate':'friend','feature_matches':1,'recency':0,'focus':1}]
    r=byid(evaluate_agenda(refs));assert r['r1']['status']=='ACCEPTED' and r['r2']['status']=='REJECTED'
    tie=[dict(refs[0],id='a',feature_matches=2,recency=1,focus=1),dict(refs[1],id='b',feature_matches=2,recency=1,focus=1)]
    r=byid(evaluate_agenda(tie));assert r['a']['status']=='DEFERRED' and r['b']['status']=='DEFERRED'
    views=[{'id':'v1','class':'View Application','decision_key':'violation','candidate':'general','specificity':1}, {'id':'v2','class':'View Application','decision_key':'violation','candidate':'specific','specificity':2}]
    r=byid(evaluate_agenda(views));assert r['v2']['status']=='ACCEPTED' and r['v1']['status']=='REJECTED'
    views[1]['specificity']=1;r=byid(evaluate_agenda(views));assert all(r[k]['status']=='DEFERRED' for k in ('v1','v2'))
    cs=[{'id':'c1','class':'Relation Concretion','decision_key':'with-role','candidate':'instrument','specificity':1}, {'id':'c2','class':'Relation Concretion','decision_key':'with-role','candidate':'accompanier','specificity':2}]
    r=byid(evaluate_agenda(cs));assert r['c2']['status']=='ACCEPTED' and r['c1']['status']=='REJECTED'
    bad={'id':'bad','class':'Elaboration','decision_key':'filler','candidate':'wrong','valid':False}
    r=byid(evaluate_agenda([bad]));assert r['bad']['status']=='REJECTED'
    print('PASS: double-elaboration delay/explicit filler; reference ranking/tie; view specificity/tie; relation concretion specificity; contradiction rejection')
    print('LIMIT: caller-supplied predicates/heuristics; partial agenda, not KODIAK/FAUSTUS reproduction')
if __name__=='__main__':main()
