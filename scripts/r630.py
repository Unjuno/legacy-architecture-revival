"""New six-form inventories. Gold labels are stripped before teacher scoring."""
import sys
from pathlib import Path
import r628
from r621 import gen

blocks = """H is the father of child T|T is a son of H|H gave birth to baby T
H is a detachable part of T
H is in the heart of T
H is paid by employer T

H is a parent named on T's birth certificate
H forms a division of T|T contains H as a subassembly|H is a slice of T
T is the province where H is located
T retains H as a staff employee

T is H's biological son
H makes up one segment of T
H is located near the middle of T|H is set within T|T is the place in which H stands
H has employment at T

H is the mother of child T
T has H as a component unit
H is based in the city of T
H holds a paid position with T|T employs H on its staff|H is a worker at T

T is a child of parent H|H is T's biological father
H is a constituent section of T|T has a portion called H
H lies entirely within T
H earns a wage working at T

H is the parent of the boy T|T is a daughter born to H
H is one of the pieces making up T
H is situated on the territory of T|T is home to the building H
T hired H to work on staff

H is T's adoptive mother|T has H as a biological parent
T has a subsection called H
H is in the vicinity of the center inside T
H receives a salary as an employee of T|T is the firm where H works

T is the daughter of parent H
H belongs to T as a component|H is a structural part within T
H is positioned in T|T is the municipality containing H
H has taken a job at T

H raised T as their daughter
T contains a section named H|H serves as a component of T
T is where H is physically located
H is on the payroll at T|T has H working as an employee

H is the birth mother of T
H is a part that goes into T
H occupies land within T|T is the locality where H is based
H has a job working for T|H is a salaried worker for T

T is H's firstborn child|H is the biological mother of T|T has a father called H
H is a subcomponent of T
H stands on land in T
T is the business employing H

T is the child whom H adopted
H is one element making up T|T incorporates H as a constituent|H is a subpart within T
H is found within the borders of T
H works as an employee at T"""


def inventories():
    seen = set(r628.r624.keys+r628.r626.keys)
    seen.update(r628.r624.base)
    seen.update(p for ps in r628.novel.values() for p in ps)
    seen.update(k for _,_,g in r628.inventories() for k in g)
    for seed,block in enumerate(blocks.split('\n\n'),63001):
        groups = [[p.replace('H','{head}').replace('T','{tail}')+'.' for p in line.split('|')]
                  for line in block.splitlines()]
        gold = {k:i for i,g in enumerate(groups) for k in g}
        assert len(gold)==6 and seen.isdisjoint(gold)
        seen.update(gold)
        yield seed,dict(zip(gen.REL,groups,strict=True)),gold


if __name__=='__main__':
    r628.collect(Path(sys.argv[1]),Path(sys.argv[2]),inventories)
