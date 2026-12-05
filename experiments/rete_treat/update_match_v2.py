"""R6b: stronger adaptive join-order baseline and controlled update generators."""
from __future__ import annotations
from collections import defaultdict
import random
from update_match import Condition, Fact, Rule, Workload, ReTeStyle, TreatStyle


class AdaptiveJoinRecompute:
    """Recompute complete matches; dynamically choose the most selective next join."""
    def __init__(self, rules: tuple[Rule,...], initial: tuple[Fact,...]):
        self.rules=rules
        self.facts={f.fid:f for f in initial}
        self.index: dict[str,set[int]]=defaultdict(set)
        self.arg_index: dict[tuple[str,int,int],set[int]]=defaultdict(set)
        for f in initial: self._add(f)
        self.work=0
        self.plan_counter=0

    def _add(self,f):
        self.facts[f.fid]=f; self.index[f.pred].add(f.fid)
        for i,v in enumerate(f.args): self.arg_index[(f.pred,i,v)].add(f.fid)

    def _remove(self,f):
        del self.facts[f.fid]; self.index[f.pred].remove(f.fid)
        for i,v in enumerate(f.args): self.arg_index[(f.pred,i,v)].remove(f.fid)

    def update(self,op,fact):
        if op=="insert" and fact.fid not in self.facts: self._add(fact)
        elif op=="delete" and fact.fid in self.facts: self._remove(fact)
        else: raise ValueError("invalid update")

    def _candidate_ids(self,cond,env):
        sets=[self.index.get(cond.pred,set())]
        for pos,term in enumerate(cond.args):
            if isinstance(term,int): sets.append(self.arg_index.get((cond.pred,pos,term),set()))
            elif term in env: sets.append(self.arg_index.get((cond.pred,pos,env[term]),set()))
        if not sets: return set()
        self.plan_counter+=sum(len(x) for x in sets)
        sets.sort(key=len)
        ids=set(sets[0])
        for other in sets[1:]:
            ids.intersection_update(other)
            if not ids: break
        return ids

    def result(self):
        result={}
        for rule in self.rules:
            matches=set(); chosen=[None]*len(rule.conditions)
            def recurse(env,remaining):
                if not remaining:
                    matches.add(tuple(chosen)); return
                options=[]
                for pos in remaining:
                    ids=self._candidate_ids(rule.conditions[pos],env)
                    bound=sum(1 for x in rule.conditions[pos].args if isinstance(x,int) or x in env)
                    options.append((len(ids),-bound,pos,ids))
                _,_,pos,ids=min(options,key=lambda x:(x[0],x[1],x[2]))
                cond=rule.conditions[pos]
                for fid in ids:
                    self.work+=1
                    fact=self.facts[fid]; new=dict(env); valid=True
                    for term,value in zip(cond.args,fact.args):
                        if isinstance(term,int):
                            if term!=value: valid=False; break
                        elif term in new and new[term]!=value: valid=False; break
                        else: new[term]=value
                    if valid:
                        chosen[pos]=fid
                        recurse(new,tuple(x for x in remaining if x!=pos))
                        chosen[pos]=None
            recurse({},tuple(range(len(rule.conditions))))
            result[rule.rid]=matches
        return result

    def stored_tuples(self): return 0


def make_profile(seed:int,n_rules:int,n_facts:int,n_events:int,regime:str,n_preds:int=8,n_entities:int=32)->Workload:
    rng=random.Random(seed)
    rules=[]
    for rid in range(n_rules):
        start=rid%n_preds
        conds=tuple(Condition(f"p{(start+j)%n_preds}",(f"x{j}",f"x{j+1}")) for j in range(3))
        rules.append(Rule(rid,conds))
    rules=tuple(rules)
    if regime=="join_completing":
        n_pairs=n_events//2
        supports=[]
        for i in range(n_pairs):
            base=1000000+4*i
            supports.extend([Fact(len(supports),"p0",(base,base+1)),Fact(len(supports)+1,"p1",(base+1,base+2))])
        if len(supports)>n_facts: raise ValueError("fact budget too small")
        remaining=n_facts-len(supports)
        random_facts=[]
        for fid in range(len(supports),len(supports)+remaining):
            random_facts.append(Fact(fid,f"p{rng.randrange(n_preds)}",(rng.randrange(n_entities),rng.randrange(n_entities))))
        initial=tuple(supports+random_facts)
        events=[]; next_id=len(initial)
        for i in range(n_pairs):
            base=1000000+4*i; fact=Fact(next_id+i,"p2",(base+2,base+3))
            events.extend([("insert",fact),("delete",fact)])
    else:
        initial_list=[]
        for fid in range(n_facts):
            initial_list.append(Fact(fid,f"p{rng.randrange(n_preds)}",(rng.randrange(n_entities),rng.randrange(n_entities))))
        initial=tuple(initial_list); events=[]; next_id=n_facts
        if regime=="irrelevant":
            for i in range(n_events//2):
                f=Fact(next_id+i,"noise",(n_entities+2*i,n_entities+2*i+1)); events.extend([("insert",f),("delete",f)])
        elif regime=="isolated_alpha":
            for i in range(n_events//2):
                v=n_entities+10000+3*i; f=Fact(next_id+i,f"p{i%n_preds}",(v,v+1)); events.extend([("insert",f),("delete",f)])
        elif regime=="mixed_random":
            live=set(f.fid for f in initial)
            deletable=set(live)
            for i in range(n_events//2):
                f=Fact(next_id+i,f"p{rng.randrange(n_preds)}",(rng.randrange(n_entities),rng.randrange(n_entities)))
                events.append(("insert",f)); live.add(f.fid)
                old=rng.choice(sorted(deletable)); oldf=initial[old]
                events.append(("delete",oldf)); live.remove(old); deletable.remove(old)
        else: raise ValueError(regime)
    if len(events)!=n_events: raise AssertionError("event count")
    return Workload(rules,initial,tuple(events))
