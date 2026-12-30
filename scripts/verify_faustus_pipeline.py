#!/usr/bin/env python3
"""Integration fixtures from partial marker recognition through agenda policy."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.marker_states import propagate,propose_collisions
from experiments.faustus_minimal.agenda import evaluate_agenda

def graph_for_elaboration_ref():
    # A reaches the join by I-S-C (Elaboration); B reaches it by I (Ref).
    return {"A":[("I",False,"a_i")],"a_i":[("S",False,"a_s")],
            "a_s":[("C",False,"join")],"B":[("I",False,"join")]}

def main():
    accepted=propagate(graph_for_elaboration_ref(),{"m_elab":"A","m_ref":"B"})
    suggestions=propose_collisions(accepted)
    elabs=[s for s in suggestions if s['suggestion_class']=='Elaboration' and s['concept']=='join']
    assert len(elabs)==1, suggestions
    agenda=[{'id':'e1','class':'Elaboration','decision_key':'slot:event:precondition','candidate':'state:existing','valid':True}]
    out=evaluate_agenda(agenda)
    assert len(out)==1 and out[0]['status']=='ACCEPTED',out

    # Two elaboration path halves create Double Elaboration. It waits until the
    # next segment, then an explicit filler prevents an invented mediator.
    g={"L":[("I",False,"li")],"li":[("S",False,"ls")],"ls":[("C",False,"join")],
       "R":[("I",False,"ri")],"ri":[("S",False,"rs")],"rs":[("C",False,"join")]}
    ac=propagate(g,{"left":"L","right":"R"});props=propose_collisions(ac)
    double=[s for s in props if s['suggestion_class']=='Double Elaboration' and s['concept']=='join']
    assert len(double)==1,props
    item={'id':'d1','class':'Double Elaboration','decision_key':'slot:mediator','candidate':'invented:mediator','valid':True}
    deferred=evaluate_agenda([item])
    assert deferred[0]['status']=='DEFERRED',deferred
    rejected=evaluate_agenda([item],sentence_advanced=True,explicit_fillers={'slot:mediator'})
    assert rejected[0]['status']=='REJECTED',rejected
    print('PASS: marker states -> Table 3 suggestion -> agenda outcome for Elaboration and Double Elaboration')
    print('LIMIT: hand-authored graph semantics; class validity supplied; partial prototype, not FAUSTUS text-understanding reproduction')
if __name__=='__main__':main()
