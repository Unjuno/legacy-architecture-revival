"""Disjoint inventory probe collection. Only text reaches the relation teacher."""
from pathlib import Path
import random
import sys
import json
import subprocess
from time import perf_counter_ns as now
from r621 import teacher, gen, frame, novel, bank
import r624
import r626

# Two lines per relation within each block, expressed as paired clauses.
blocks = """H fathered T|T is H's daughter
H is a building block of T|T includes H as a module
H is sited at T|T is the location of H
H is on staff at T|T has H under employment

H is T's mother|T is the eldest child of H
H is a section within T|T comprises H and other sections
H can be visited in T|T is where H resides
H makes a living working for T|T is H's workplace and employer

H adopted T as a daughter|T has H as an adoptive father
H belongs to the makeup of T|T has a subunit called H
H is housed in T|T hosts the headquarters of H
H serves as a clerk for T|T hired H for a salaried position

H gave birth to a son named T|T is a direct offspring of H
H is a fragment of T|T consists in part of H
H sits just inside T|T is the region in which H lies
H receives wages from T|T keeps H on the staff

H is the dad of T|T has a mom named H
H constitutes a portion of T|T has H as an internal division
H is geographically within T|T is the town that houses H
H has a salaried post at T|T employs a manager named H

H and another parent raised their son T|T is H's youngest daughter
H forms one chapter of T|T incorporates a unit called H
H is within walking distance of the center and inside T|T is the city where H stands
H works on the payroll of T|T has appointed H as a paid employee

H is a legal parent to T|T was adopted as a son by H
H is a member component of T|T has a branch named H
H is based on the premises of T|T is the country containing the town H
H earns wages as a member of T's staff|T provides employment to H

H is the mother who bore T|T was born as the child of H
H is a constituent unit in T|T features H as a structural element
H is nestled in T|T is the district in which H is found
H is employed full time at T|T pays a monthly salary to employee H"""


def inventories():
    seen = set(r624.keys+r626.keys)
    seen.update(p for d in (novel,bank) for group in d.values() for p in group)
    for seed,block in enumerate(blocks.split('\n\n'),62801):
        groups = [[p.replace('H','{head}').replace('T','{tail}')+'.' for p in line.split('|')]
                  for line in block.splitlines()]
        forms = dict(zip(gen.REL,groups,strict=True))
        gold = {k:i for i,g in enumerate(groups) for k in g}
        assert len(gold)==8 and seen.isdisjoint(gold)
        seen.update(gold)
        yield seed,forms,gold


def collect(root,model,source=inventories):
    root.mkdir()
    start = now()
    predict = teacher(model,probabilities=True)
    meta = dict(load_ns=now()-start,commit=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta)+'\n')
    with (root/'probes.jsonl').open('x') as out:
        for seed,_,gold in source():
            names = gen.Names(random.Random(seed+10000),set())
            for nonce in (False,True):
                start = now()
                facts = []
                for k in sorted(gold):
                    h,t = (names.make(),names.make()) if nonce else ('Alice','Bob')
                    facts.append(dict(head=h,tail=t,text=k.format(head=h,tail=t)))
                scores = predict(facts)
                elapsed = now()-start
                print(json.dumps(dict(seed=seed,nonce=nonce,ns=elapsed,
                                      scores=dict(zip(sorted(gold),scores,strict=True)))),file=out,flush=True)


if __name__=='__main__':
    collect(Path(sys.argv[1]),Path(sys.argv[2]))
